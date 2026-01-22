import React from "react";
import { CheckCircleIcon } from "@heroicons/react/24/outline";

const SubscriptionCard = ({
  title,
  description,
  price,
  features,
  isActive,
  isHighlighted = false,
  onSelect,
  ctaLabel = "Select",
}) => (
  <div
    className={`flex flex-col rounded-2xl border p-6 shadow-sm ${
      isHighlighted
        ? "border-indigo-400 bg-gradient-to-b from-white via-slate-50 to-indigo-50"
        : "border-slate-200 bg-white"
    }`}
  >
    <div className="mb-4 flex items-center justify-between">
      <div>
        <p className="text-sm font-semibold uppercase tracking-wide text-indigo-500">{title}</p>
        <h3 className="text-2xl font-bold text-slate-900">{description}</h3>
      </div>
      {isHighlighted && (
        <span className="rounded-full bg-indigo-100 px-3 py-1 text-xs font-semibold text-indigo-700">
          Best value
        </span>
      )}
    </div>
    <div className="mb-6 text-3xl font-bold text-slate-900">
      {price}
      <span className="text-base font-medium text-slate-500">/month</span>
    </div>
    <ul className="mb-6 flex flex-1 flex-col gap-3 text-sm text-slate-700">
      {features.map((feature) => (
        <li key={feature} className="flex items-start gap-2">
          <CheckCircleIcon className="h-5 w-5 text-emerald-500" />
          <span>{feature}</span>
        </li>
      ))}
    </ul>
    <button
      className={`rounded-lg px-4 py-2.5 text-sm font-semibold transition ${
        isActive
          ? "bg-emerald-100 text-emerald-700"
          : isHighlighted
          ? "bg-indigo-600 text-white hover:bg-indigo-700"
          : "bg-slate-900 text-white hover:bg-slate-800"
      }`}
      type="button"
      onClick={onSelect}
      disabled={isActive}
    >
      {isActive ? "Current Plan" : ctaLabel}
    </button>
  </div>
);

export default SubscriptionCard;



