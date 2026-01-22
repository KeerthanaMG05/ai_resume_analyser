"""Subscription management endpoints."""

from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.payment_model import PaymentProvider
from models.subscription import (
    Subscription,
    SubscriptionCreate,
    SubscriptionPlan,
    SubscriptionRead,
    SubscriptionStatus,
    SubscriptionStatusResponse,
)
from models.user_model import User
from services import payment_service


router = APIRouter()


def _get_or_create_subscription(db: Session, user_id: int) -> Subscription:
    subscription = db.query(Subscription).filter(Subscription.user_id == user_id).first()
    if subscription is None:
        subscription = Subscription(user_id=user_id)
        db.add(subscription)
        db.commit()
        db.refresh(subscription)
    return subscription


def _refresh_subscription(subscription: Subscription) -> None:
    if (
        subscription.status in {SubscriptionStatus.PREMIUM, SubscriptionStatus.TRIAL}
        and subscription.expires_at
        and subscription.expires_at < datetime.utcnow()
    ):
        subscription.status = SubscriptionStatus.EXPIRED


@router.post("/create", response_model=SubscriptionRead, status_code=status.HTTP_201_CREATED)
def create_or_update_subscription(
    payload: SubscriptionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionRead:
    subscription = _get_or_create_subscription(db, current_user.id)
    _refresh_subscription(subscription)

    if payload.plan_type == SubscriptionPlan.PREMIUM:
        duration = payload.duration_days or 30
        if subscription.status == SubscriptionStatus.PREMIUM and subscription.expires_at:
            subscription.extend(duration)
        else:
            subscription.status = SubscriptionStatus.PREMIUM
            subscription.started_at = datetime.utcnow()
            subscription.expires_at = datetime.utcnow() + timedelta(days=duration)
    else:
        subscription.plan_type = SubscriptionPlan.FREE
        subscription.status = SubscriptionStatus.FREE
        subscription.started_at = datetime.utcnow()
        subscription.expires_at = None

    subscription.plan_type = payload.plan_type

    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    return SubscriptionRead.model_validate(subscription)


@router.get("/status", response_model=SubscriptionStatusResponse)
def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionStatusResponse:
    subscription = _get_or_create_subscription(db, current_user.id)
    _refresh_subscription(subscription)
    db.add(subscription)
    db.commit()
    db.refresh(subscription)

    is_premium = subscription.status in {SubscriptionStatus.PREMIUM, SubscriptionStatus.TRIAL}
    if subscription.expires_at and subscription.expires_at < datetime.utcnow():
        is_premium = False

    return SubscriptionStatusResponse(
        plan_type=subscription.plan_type,
        status=subscription.status,
        expires_at=subscription.expires_at,
        is_premium=is_premium,
    )


class PaymentOrderRequest(BaseModel):
    provider: PaymentProvider
    plan_type: SubscriptionPlan


class PaymentVerifyRequest(BaseModel):
    provider: PaymentProvider
    order_id: str | None = None
    payment_id: str | None = None
    signature: str | None = None
    session_id: str | None = None


@router.post("/payment/order")
def create_payment_order(
    payload: PaymentOrderRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.plan_type == SubscriptionPlan.FREE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Free plan does not require payment.",
        )
    return payment_service.create_payment_order(
        db=db,
        user=current_user,
        plan_type=payload.plan_type,
        provider=payload.provider,
    )


@router.post("/payment/verify")
def verify_payment(
    payload: PaymentVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.provider == PaymentProvider.RAZORPAY:
        if not all([payload.order_id, payload.payment_id, payload.signature]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Razorpay verification data missing.",
            )
        return payment_service.verify_razorpay_payment(
            db=db,
            user=current_user,
            order_id=payload.order_id,
            payment_id=payload.payment_id,
            signature=payload.signature,
        )
    if payload.provider == PaymentProvider.STRIPE:
        if not payload.session_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stripe session_id is required.",
            )
        return payment_service.verify_stripe_session(
            db=db,
            user=current_user,
            session_id=payload.session_id,
        )
    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Provider not supported for verification.")


@router.post("/payment/upi/upload-proof")
async def upload_upi_proof(
    payment_id: int = Form(...),
    screenshot: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return payment_service.store_upi_payment_proof(
        db=db,
        user=current_user,
        payment_id=payment_id,
        upload_file=screenshot,
    )


@router.post("/payment/webhook/stripe", include_in_schema=False)
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    signature = request.headers.get("Stripe-Signature", "")
    payment_service.handle_stripe_webhook(db, payload, signature)
    return {"status": "received"}


@router.post("/payment/webhook/razorpay", include_in_schema=False)
async def razorpay_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    payment_service.handle_razorpay_webhook(db, payload, signature)
    return {"status": "received"}


