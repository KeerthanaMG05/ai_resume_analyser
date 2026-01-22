import React, { useEffect, useMemo, useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  BanknotesIcon,
  CreditCardIcon,
  QrCodeIcon,
  ShieldCheckIcon,
  SparklesIcon,
} from "@heroicons/react/24/outline";
import { CheckCircleIcon, XCircleIcon } from "@heroicons/react/24/solid";

import {
  createPaymentOrder,
  getSubscriptionStatus,
  uploadUpiProof,
  verifyPayment,
} from "../api";

const PROVIDERS = [
  {
    id: "razorpay",
    label: "Razorpay (Cards / Wallets / Netbanking)",
    icon: CreditCardIcon,
  },
  {
    id: "stripe",
    label: "Stripe (International Cards)",
    icon: ShieldCheckIcon,
  },
  {
    id: "upi",
    label: "UPI QR (Manual Verification)",
    icon: QrCodeIcon,
  },
];

const PaymentPage = () => {
  const token = localStorage.getItem("accessToken");
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  const [subscription, setSubscription] = useState(null);
  const [selectedProvider, setSelectedProvider] = useState(null);
  const [status, setStatus] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [upiDetails, setUpiDetails] = useState(null);
  const [upiProof, setUpiProof] = useState(null);

  const planSummary = useMemo(
    () => ({
      name: "Premium Plan",
      description: "Unlock job scraping, interview questions & analytics",
      priceDisplay: "₹1,999",
    }),
    []
  );

  const fetchSubscriptionStatus = async () => {
    if (!token) return;
    try {
      const { data } = await getSubscriptionStatus();
      setSubscription(data);
    } catch {
      setSubscription(null);
    }
  };

  useEffect(() => {
    fetchSubscriptionStatus();
  }, [token]);

  useEffect(() => {
    const providerParam = searchParams.get("provider");
    const paymentStatus = searchParams.get("status");
    const sessionId = searchParams.get("session_id");

    if (providerParam === "stripe" && paymentStatus === "success" && sessionId) {
      setStatus({ type: "info", message: "Validating Stripe payment..." });
      verifyPayment({ provider: "stripe", session_id: sessionId })
        .then(() => {
          setStatus({ type: "success", message: "Stripe payment verified. Premium unlocked!" });
          fetchSubscriptionStatus();
          navigate("/payment", { replace: true });
        })
        .catch(() => {
          setStatus({ type: "error", message: "Unable to verify Stripe session." });
        });
    }
    if (providerParam === "stripe" && paymentStatus === "cancelled") {
      setStatus({ type: "error", message: "Stripe checkout was cancelled." });
      navigate("/payment", { replace: true });
    }
  }, [navigate, searchParams]);

  useEffect(() => {
    const scriptId = "razorpay-checkout-script";
    if (document.getElementById(scriptId)) {
      return;
    }
    const script = document.createElement("script");
    script.id = scriptId;
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.async = true;
    document.body.appendChild(script);
  }, []);

  if (!token) {
    return (
      <div className="flex min-h-[calc(100vh-120px)] items-center justify-center">
        <div className="max-w-md rounded-2xl bg-white p-8 text-center shadow-xl">
          <ShieldCheckIcon className="mx-auto mb-4 h-10 w-10 text-slate-500" />
          <p className="mb-4 text-slate-700">Sign in to manage payments and subscriptions.</p>
          <Link
            className="rounded-lg bg-indigo-600 px-4 py-2 text-white shadow hover:bg-indigo-700"
            to="/"
          >
            Go to Login
          </Link>
        </div>
      </div>
    );
  }

  const handleStartPayment = async () => {
    if (!selectedProvider) {
      setStatus({ type: "error", message: "Select a payment method to continue." });
      return;
    }
    setStatus(null);
    setIsProcessing(true);
    setUpiDetails(null);
    try {
      const { data } = await createPaymentOrder({
        provider: selectedProvider,
        plan_type: "premium",
      });

      if (selectedProvider === "razorpay") {
        if (!window.Razorpay) {
          setStatus({ type: "error", message: "Razorpay SDK failed to load." });
          return;
        }
        const checkout = new window.Razorpay({
          key: data.key_id,
          order_id: data.order_id,
          currency: data.currency,
          amount: data.amount_minor,
          name: "AI Resume Analyzer",
          description: planSummary.name,
          handler: async (response) => {
            try {
              await verifyPayment({
                provider: "razorpay",
                order_id: response.razorpay_order_id,
                payment_id: response.razorpay_payment_id,
                signature: response.razorpay_signature,
              });
              setStatus({
                type: "success",
                message: "Payment captured successfully. Enjoy the premium plan!",
              });
              fetchSubscriptionStatus();
            } catch (error) {
              setStatus({
                type: "error",
                message: error?.response?.data?.detail || "Failed to verify Razorpay payment.",
              });
            }
          },
          theme: { color: "#4f46e5" },
        });
        checkout.open();
      } else if (selectedProvider === "stripe") {
        window.location.href = data.checkout_url;
      } else if (selectedProvider === "upi") {
        setUpiDetails(data);
        setStatus({
          type: "info",
          message: "Scan the QR code and upload the payment proof for manual verification.",
        });
      }
    } catch (error) {
      setStatus({
        type: "error",
        message: error?.response?.data?.detail || error?.message || "Unable to initiate payment.",
      });
    } finally {
      setIsProcessing(false);
    }
  };

  const handleUploadProof = async () => {
    if (!upiDetails?.payment_id || !upiProof) {
      setStatus({ type: "error", message: "Attach a screenshot before submitting." });
      return;
    }
    try {
      await uploadUpiProof({ paymentId: upiDetails.payment_id, file: upiProof });
      setStatus({
        type: "info",
        message: "Screenshot uploaded. Our team will verify and activate premium shortly.",
      });
      setUpiProof(null);
    } catch (error) {
      setStatus({
        type: "error",
        message: error?.response?.data?.detail || "Unable to upload payment proof.",
      });
    }
  };

  const StatusBanner = () => {
    if (!status) return null;
    const Icon = status.type === "success" ? CheckCircleIcon : status.type === "error" ? XCircleIcon : SparklesIcon;
    const classes =
      status.type === "success"
        ? "bg-emerald-50 text-emerald-700"
        : status.type === "error"
        ? "bg-rose-50 text-rose-700"
        : "bg-indigo-50 text-indigo-700";
    return (
      <div className={`mt-4 flex items-center gap-2 rounded-lg p-3 text-sm ${classes}`}>
        <Icon className="h-5 w-5" />
        <span>{status.message}</span>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
        <div className="mb-6 flex flex-wrap items-center gap-3">
          <div className="rounded-lg bg-indigo-100 p-2">
            <BanknotesIcon className="h-6 w-6 text-indigo-600" />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Checkout Options</h1>
            {subscription && (
              <p className="text-sm text-slate-600">
                Current plan:{" "}
                <span className="font-semibold capitalize text-slate-900">
                  {subscription.status}
                </span>
              </p>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
          <h3 className="text-lg font-semibold text-slate-900">{planSummary.name}</h3>
          <p className="text-sm text-slate-600">{planSummary.description}</p>
          <p className="mt-3 text-3xl font-bold text-slate-900">{planSummary.priceDisplay}</p>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-3">
          {PROVIDERS.map((method) => (
            <button
              key={method.id}
              className={`flex flex-col gap-2 rounded-2xl border p-4 text-left transition ${
                selectedProvider === method.id
                  ? "border-indigo-500 bg-indigo-50"
                  : "border-slate-200 hover:border-indigo-200"
              }`}
              type="button"
              onClick={() => {
                setSelectedProvider(method.id);
                setUpiDetails(null);
                setStatus(null);
              }}
            >
              <div className="flex items-center gap-3">
                <method.icon className="h-6 w-6 text-indigo-600" />
                <div>
                  <p className="font-semibold text-slate-900">{method.label}</p>
                  <p className="text-xs text-slate-500">
                    {method.id === "upi"
                      ? "Scan & upload screenshot"
                      : "Instant activation"}
                  </p>
                </div>
              </div>
            </button>
          ))}
        </div>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <button
            className="rounded-lg bg-indigo-600 px-6 py-3 text-sm font-semibold text-white shadow hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            type="button"
            onClick={handleStartPayment}
            disabled={isProcessing}
          >
            {isProcessing ? "Starting..." : "Proceed with Selected Method"}
          </button>
          <Link
            className="rounded-lg border border-slate-300 px-6 py-3 text-sm font-semibold text-slate-700 transition hover:border-indigo-300 hover:text-indigo-600"
            to="/subscription"
          >
            Back to Plans
          </Link>
        </div>

        <StatusBanner />

        {upiDetails && (
          <div className="mt-6 rounded-2xl border border-dashed border-indigo-200 bg-white p-4">
            <div className="flex flex-col gap-4 lg:flex-row">
              <div className="flex flex-1 flex-col items-center justify-center gap-2">
                <img
                  alt="UPI QR"
                  className="h-48 w-48 rounded-lg border border-slate-200 bg-white p-2"
                  src={`data:image/png;base64,${upiDetails.qr_image_base64}`}
                />
                <p className="text-sm text-slate-600">Scan using any UPI app</p>
              </div>
              <div className="flex-1">
                <p className="text-sm font-semibold text-slate-900">Payment details</p>
                <p className="text-sm text-slate-600 break-all">{upiDetails.upi_uri}</p>

                <div className="mt-4 space-y-2">
                  <input
                    className="w-full rounded-lg border border-slate-300 px-4 py-2 text-sm text-slate-900"
                    onChange={(event) => setUpiProof(event.target.files?.[0] ?? null)}
                    type="file"
                    accept="image/*"
                  />
                  <button
                    className="w-full rounded-lg bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60"
                    type="button"
                    onClick={handleUploadProof}
                    disabled={!upiProof}
                  >
                    Upload Payment Screenshot
                  </button>
                  <p className="text-xs text-slate-500">
                    Manual verification may take up to 24 hours. You will receive an email
                    once premium access is activated.
                  </p>
                </div>
              </div>
            </div>
          </div>
        )}
      </section>
    </div>
  );
};

export default PaymentPage;


