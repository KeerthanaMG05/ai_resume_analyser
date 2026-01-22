"""Payment orchestration helpers for subscriptions."""

from __future__ import annotations

import base64
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Dict, Tuple
from uuid import uuid4

import json

import qrcode
import razorpay
import stripe
from fastapi import HTTPException, UploadFile, status
from razorpay.errors import (
    BadRequestError,
    ServerError,
    SignatureVerificationError,
    GatewayError,
)
from sqlalchemy.orm import Session

from core.config import settings
from models.payment_model import Payment, PaymentProvider, PaymentStatus
from models.subscription import Subscription, SubscriptionPlan, SubscriptionStatus
from models.user_model import User

PAYMENT_PROOFS_DIR = Path("uploads/payment_proofs")
PAYMENT_PROOFS_DIR.mkdir(parents=True, exist_ok=True)

PLAN_PRICING_MINOR = {
    SubscriptionPlan.PREMIUM: {
        "amount_minor": 199900,  # represents 1999.00 in smallest currency unit (paise or cents)
        "currency": settings.payment_currency or "INR",
        "duration_days": 30,
        "description": "Premium plan",
    }
}


def _get_plan_pricing(plan_type: SubscriptionPlan) -> Dict[str, int | str]:
    pricing = PLAN_PRICING_MINOR.get(plan_type)
    if not pricing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported plan selected.",
        )
    return pricing


def _generate_qr_base64(upi_uri: str) -> str:
    qr = qrcode.make(upi_uri)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def _extract_razorpay_error(exc: Exception) -> str:
    """Extract user-friendly error message from Razorpay exceptions."""
    try:
        if hasattr(exc, "error"):
            error_obj = exc.error
            if isinstance(error_obj, dict):
                description = error_obj.get("description") or error_obj.get("reason")
                if description:
                    return description
        if exc.args:
            payload = exc.args[0]
            if isinstance(payload, dict):
                error_info = payload.get("error", {})
                if isinstance(error_info, dict):
                    return error_info.get("description") or error_info.get("reason") or str(exc)
                return str(payload.get("error", exc))
    except Exception:  # pragma: no cover - best effort only
        pass
    
    error_str = str(exc)
    if "authentication" in error_str.lower() or "auth" in error_str.lower():
        return "Razorpay authentication failed. Please check your API keys (RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET) in the backend configuration."
    return error_str


def _activate_subscription(
    db: Session,
    user: User,
    plan_type: SubscriptionPlan,
    duration_days: int,
) -> None:
    subscription = user.subscription
    if subscription is None:
        subscription = Subscription(user_id=user.id)
        db.add(subscription)

    subscription.plan_type = plan_type
    subscription.status = SubscriptionStatus.PREMIUM
    subscription.started_at = subscription.started_at or datetime.utcnow()
    subscription.extend(duration_days)
    db.add(subscription)
    db.commit()
    db.refresh(subscription)


def _get_razorpay_client() -> razorpay.Client:
    """Initialize and return Razorpay client with validation."""
    key_id = settings.razorpay_key_id
    key_secret = settings.razorpay_key_secret
    
    if not key_id or not key_secret:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Razorpay API keys are not configured. Please set RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in your backend .env file.",
        )
    
    # Basic validation - keys should not be placeholder values
    if key_id.strip() in ("", "your_razorpay_key_id", "rzp_test_...", "rzp_live_...") or \
       key_secret.strip() in ("", "your_razorpay_key_secret"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Razorpay API keys appear to be placeholder values. Please set valid RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET in your backend .env file.",
        )
    
    try:
        return razorpay.Client(auth=(key_id.strip(), key_secret.strip()))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initialize Razorpay client: {str(exc)}. Please verify your API keys are correct.",
        ) from exc


def _ensure_stripe_api() -> None:
    """Validate and set Stripe API key."""
    secret_key = settings.stripe_secret_key
    if not secret_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stripe secret key is not configured. Please set STRIPE_SECRET_KEY in your backend .env file.",
        )
    
    # Basic validation - key should not be placeholder
    if secret_key.strip() in ("", "sk_test_...", "sk_live_...", "your_stripe_secret_key"):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Stripe secret key appears to be a placeholder value. Please set a valid STRIPE_SECRET_KEY in your backend .env file.",
        )
    
    stripe.api_key = secret_key.strip()


def _mark_payment_success(db: Session, payment: Payment, payment_reference: str) -> None:
    if payment.status == PaymentStatus.SUCCEEDED:
        return

    payment.status = PaymentStatus.SUCCEEDED
    payment.payment_id = payment_reference
    payment.updated_at = datetime.utcnow()
    db.add(payment)
    db.commit()
    db.refresh(payment)

    pricing = _get_plan_pricing(payment.plan_type)
    _activate_subscription(
        db=db,
        user=payment.user or db.query(User).filter(User.id == payment.user_id).first(),
        plan_type=payment.plan_type,
        duration_days=pricing["duration_days"],
    )


def create_payment_order(
    db: Session,
    user: User,
    plan_type: SubscriptionPlan,
    provider: PaymentProvider,
) -> Dict[str, str | int]:
    pricing = _get_plan_pricing(plan_type)
    payment = Payment(
        user_id=user.id,
        plan_type=plan_type,
        provider=provider,
        currency=pricing["currency"],
        amount_minor=pricing["amount_minor"],
        status=PaymentStatus.CREATED,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    if provider == PaymentProvider.RAZORPAY:
        client = _get_razorpay_client()
        try:
            order = client.order.create(
                {
                    "amount": pricing["amount_minor"],
                    "currency": pricing["currency"],
                    "receipt": f"rec_{payment.id}",
                    "payment_capture": 1,
                }
            )
        except (BadRequestError, ServerError, GatewayError) as exc:
            error_msg = _extract_razorpay_error(exc)
            error_lower = error_msg.lower()
            # Check if this is an authentication error
            if any(keyword in error_lower for keyword in ["authentication", "auth", "unauthorized", "invalid key", "api key"]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail=f"Razorpay authentication failed: {error_msg}. Please verify your RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET are correct in the backend .env file.",
                ) from exc
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Razorpay error: {error_msg}",
            ) from exc
        except Exception as exc:
            error_msg = _extract_razorpay_error(exc)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Razorpay payment initialization failed: {error_msg}",
            ) from exc
        payment.order_id = order["id"]
        payment.status = PaymentStatus.PENDING
        payment.receipt_id = order.get("receipt")
        db.add(payment)
        db.commit()
        return {
            "provider": provider.value,
            "order_id": order["id"],
            "amount_minor": pricing["amount_minor"],
            "currency": pricing["currency"],
            "key_id": settings.razorpay_key_id,
        }

    if provider == PaymentProvider.STRIPE:
        _ensure_stripe_api()
        success_url = (
            f"{settings.frontend_base_url}/payment"
            "?provider=stripe&status=success&session_id={{CHECKOUT_SESSION_ID}}"
        )
        cancel_url = f"{settings.frontend_base_url}/payment?provider=stripe&status=cancelled"
        try:
            session = stripe.checkout.Session.create(
                mode="payment",
                success_url=success_url,
                cancel_url=cancel_url,
                line_items=[
                    {
                        "price_data": {
                            "currency": pricing["currency"].lower(),
                            "unit_amount": pricing["amount_minor"],
                            "product_data": {"name": pricing["description"]},
                        },
                        "quantity": 1,
                    }
                ],
                metadata={"payment_id": payment.id, "user_id": user.id},
            )
        except stripe.error.AuthenticationError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Stripe authentication failed: {getattr(exc, 'user_message', None) or str(exc)}. Please verify your STRIPE_SECRET_KEY is correct in the backend .env file.",
            ) from exc
        except stripe.error.StripeError as exc:
            error_msg = getattr(exc, 'user_message', None) or str(exc)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stripe error: {error_msg}",
            ) from exc
        payment.order_id = session.id
        payment.status = PaymentStatus.PENDING
        db.add(payment)
        db.commit()
        return {
            "provider": provider.value,
            "checkout_url": session.url,
            "session_id": session.id,
            "publishable_key": settings.stripe_publishable_key,
        }

    if provider == PaymentProvider.UPI:
        amount_major = f"{pricing['amount_minor'] / 100:.2f}"
        upi_uri = (
            f"upi://pay?pa={settings.upi_merchant_vpa}"
            f"&pn={settings.upi_merchant_name}"
            f"&am={amount_major}&cu=INR&tn=AI%20Resume%20Analyzer%20Premium"
        )
        qr_base64 = _generate_qr_base64(upi_uri)
        payment.order_id = f"upi_{payment.id}_{uuid4().hex[:6]}"
        payment.status = PaymentStatus.PENDING_MANUAL
        payment.metadata_json = {"upi_uri": upi_uri}
        db.add(payment)
        db.commit()
        return {
            "provider": provider.value,
            "payment_id": payment.id,
            "upi_uri": upi_uri,
            "qr_image_base64": qr_base64,
        }

    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported provider.")


def verify_razorpay_payment(
    db: Session,
    user: User,
    order_id: str,
    payment_id: str,
    signature: str,
) -> Dict[str, str]:
    payment = (
        db.query(Payment)
        .filter(
            Payment.order_id == order_id,
            Payment.user_id == user.id,
            Payment.provider == PaymentProvider.RAZORPAY,
        )
        .first()
    )
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found.")

    client = _get_razorpay_client()
    try:
        client.utility.verify_payment_signature(
            {
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            }
        )
    except SignatureVerificationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment signature.") from exc

    payment.metadata_json = {**(payment.metadata_json or {}), "razorpay_signature": signature}
    db.add(payment)
    db.commit()
    db.refresh(payment)
    _mark_payment_success(db, payment, payment_id)
    return {"status": "success"}


def verify_stripe_session(db: Session, user: User, session_id: str) -> Dict[str, str]:
    payment = (
        db.query(Payment)
        .filter(
            Payment.order_id == session_id,
            Payment.user_id == user.id,
            Payment.provider == PaymentProvider.STRIPE,
        )
        .first()
    )
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment session not found.")

    _ensure_stripe_api()
    session = stripe.checkout.Session.retrieve(session_id)
    if session.payment_status != "paid":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stripe session is not paid yet.",
        )

    payment.metadata_json = {**(payment.metadata_json or {}), "stripe_customer": session.get("customer")}
    db.add(payment)
    db.commit()
    db.refresh(payment)
    _mark_payment_success(db, payment, session.get("payment_intent") or session.id)
    return {"status": "success"}


def handle_stripe_webhook(db: Session, payload: bytes, signature: str) -> None:
    _ensure_stripe_api()
    webhook_secret = settings.stripe_webhook_secret
    try:
        event = stripe.Webhook.construct_event(payload, signature, webhook_secret)
    except stripe.error.SignatureVerificationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Stripe webhook signature.") from exc

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        payment = (
            db.query(Payment)
            .filter(
                Payment.order_id == session.get("id"),
                Payment.provider == PaymentProvider.STRIPE,
            )
            .first()
        )
        if payment:
            _mark_payment_success(db, payment, session.get("payment_intent") or session.get("id"))


def handle_razorpay_webhook(db: Session, payload: bytes, signature: str) -> None:
    secret = settings.razorpay_key_secret
    if not secret:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Razorpay secret not configured.")
    body = payload.decode("utf-8")
    try:
        razorpay.Utility.verify_webhook_signature(body, signature, secret)
    except SignatureVerificationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Razorpay webhook signature.") from exc

    event = json.loads(body)
    payload_order_id = event.get("payload", {}).get("payment", {}).get("entity", {}).get("order_id")
    payment_id = event.get("payload", {}).get("payment", {}).get("entity", {}).get("id")

    if payload_order_id and payment_id:
        payment = (
            db.query(Payment)
            .filter(Payment.order_id == payload_order_id, Payment.provider == PaymentProvider.RAZORPAY)
            .first()
        )
        if payment:
            _mark_payment_success(db, payment, payment_id)


def store_upi_payment_proof(
    db: Session,
    user: User,
    payment_id: int,
    upload_file: UploadFile,
) -> Dict[str, str]:
    payment = (
        db.query(Payment)
        .filter(
            Payment.id == payment_id,
            Payment.user_id == user.id,
            Payment.provider == PaymentProvider.UPI,
        )
        .first()
    )
    if payment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="UPI payment not found.")

    extension = Path(upload_file.filename or "").suffix or ".png"
    file_name = f"{payment_id}_{uuid4().hex}{extension}"
    file_path = PAYMENT_PROOFS_DIR / file_name
    with file_path.open("wb") as buffer:
        buffer.write(upload_file.file.read())

    payment.screenshot_path = str(file_path)
    payment.status = PaymentStatus.PENDING_MANUAL
    db.add(payment)
    db.commit()
    return {"status": "pending_manual_review"}


def promote_user_to_premium(db: Session, identifier: str, duration_days: int | None = None) -> Dict[str, str]:
    """Promote a user to the PREMIUM subscription immediately.

    The `identifier` can be the user's email or `full_name`. This is a convenience
    helper intended for admin use or testing (bypasses payment flows).
    """
    # Try to locate the user by email or full_name
    user = (
        db.query(User)
        .filter((User.email == identifier) | (User.full_name == identifier))
        .first()
    )

    if user is None:
        # Try falling back to exact email match if identifier looks like an email
        user = db.query(User).filter(User.email == identifier).first()

    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    pricing = _get_plan_pricing(SubscriptionPlan.PREMIUM)
    days = duration_days or pricing.get("duration_days", 30)
    _activate_subscription(db=db, user=user, plan_type=SubscriptionPlan.PREMIUM, duration_days=days)

    return {
        "status": "success",
        "user_id": user.id,
        "plan": SubscriptionPlan.PREMIUM.value,
        "expires_at": user.subscription.expires_at.isoformat() if user.subscription and user.subscription.expires_at else None,
    }


