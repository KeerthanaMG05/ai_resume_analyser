import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { SparklesIcon, LockClosedIcon } from "@heroicons/react/24/outline";

import SubscriptionCard from "../components/SubscriptionCard.jsx";
import { createSubscription, getSubscriptionStatus } from "../api";

const SubscriptionPage = () => {
  const token = localStorage.getItem("accessToken");
  const navigate = useNavigate();
  const [status, setStatus] = useState(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [message, setMessage] = useState(null);

  const loadStatus = async () => {
    try {
      const { data } = await getSubscriptionStatus();
      setStatus(data);
    } catch (error) {
      setMessage({ type: "error", text: "Unable to fetch subscription status." });
    }
  };

  useEffect(() => {
    if (token) {
      loadStatus();
    }
  }, [token]);

  const handlePlanSelection = async (plan_type) => {
    if (plan_type === "premium") {
      navigate("/payment");
      return;
    }
    try {
      setIsProcessing(true);
      await createSubscription({ plan_type });
      await loadStatus();
      setMessage({
        type: "success",
        text: plan_type === "premium" ? "Premium plan activated!" : "Switched to the Free tier.",
      });
    } catch {
      setMessage({ type: "error", text: "Unable to update subscription. Please try again." });
    } finally {
      setIsProcessing(false);
    }
  };

  if (!token) {
    return (
      <div className="flex min-h-[calc(100vh-120px)] items-center justify-center">
        <div className="max-w-md rounded-2xl bg-white p-8 text-center shadow-xl">
          <LockClosedIcon className="mx-auto mb-4 h-10 w-10 text-slate-500" />
          <p className="mb-4 text-slate-700">Sign in to manage subscriptions.</p>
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

  return (
    <div className="space-y-6">
      <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
        <div className="mb-6 flex flex-wrap items-center gap-3">
          <div className="rounded-lg bg-indigo-100 p-2">
            <SparklesIcon className="h-6 w-6 text-indigo-600" />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-slate-900">Choose Your Plan</h1>
            {status && (
              <p className="text-sm text-slate-600">
                Current plan: <span className="font-semibold capitalize text-slate-900">{status.status}</span>
              </p>
            )}
          </div>
        </div>

        {message && (
          <div
            className={`mb-4 rounded-lg p-3 text-sm ${
              message.type === "success"
                ? "bg-emerald-50 text-emerald-700"
                : "bg-rose-50 text-rose-700"
            }`}
          >
            {message.text}
          </div>
        )}

        <div className="grid gap-6 md:grid-cols-2">
          <SubscriptionCard
            title="Free tier"
            description="Kickstart with essentials"
            price="$0"
            features={[
              "Upload and parse resumes",
              "Basic AI scoring",
              "Manual job description entry",
            ]}
            isActive={status?.plan_type === "free"}
            onSelect={() => {
              if (!isProcessing) {
                handlePlanSelection("free");
              }
            }}
          />
          <SubscriptionCard
            title="Premium"
            description="Full AI toolkit"
            price="$19"
            features={[
              "Auto-fetch job descriptions",
              "Interview question generator",
              "Live graphs & insights",
              "Priority support",
            ]}
            isHighlighted
            isActive={status?.plan_type === "premium" && status?.is_premium}
            onSelect={() => {
              if (!isProcessing) {
                handlePlanSelection("premium");
              }
            }}
            ctaLabel="Proceed to Payment"
          />
        </div>

        <div className="mt-6 rounded-2xl border border-indigo-100 bg-indigo-50/60 p-5 text-sm text-indigo-800">
          <p className="mb-3 font-semibold">Already picked your plan?</p>
          <Link
            className="inline-flex items-center gap-2 rounded-lg bg-indigo-600 px-4 py-2 text-white shadow hover:bg-indigo-700"
            to="/payment"
          >
            <SparklesIcon className="h-4 w-4" />
            Go to Payment
          </Link>
        </div>
      </section>
    </div>
  );
};

export default SubscriptionPage;


