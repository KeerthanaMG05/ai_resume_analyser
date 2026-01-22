import React, { useState } from "react";
import { EnvelopeIcon, LockClosedIcon, UserIcon } from "@heroicons/react/24/outline";
import { CheckCircleIcon, XCircleIcon, InformationCircleIcon } from "@heroicons/react/24/solid";

import api from "../services/api";

const AuthForm = ({ mode = "login", onSuccess }) => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [status, setStatus] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const isRegister = mode === "register";

  const handleSubmit = async (event) => {
    event.preventDefault();
    setIsLoading(true);
    try {
      setStatus({ message: "Processing...", type: "info" });
      if (isRegister) {
        const payload = { 
          email, 
          password, 
          full_name: fullName || null 
        };
        const { data } = await api.post("/auth/register", payload);
        setStatus({ message: "Registration successful. You can now log in.", type: "success" });
        setTimeout(() => onSuccess?.(), 1500);
      } else {
        const { data } = await api.post("/auth/login", { email, password });
        if (data?.access_token) {
          localStorage.setItem("accessToken", data.access_token);
          setStatus({ message: "Login successful. Redirecting...", type: "success" });
          setTimeout(() => onSuccess?.(), 1000);
        }
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || error.message || "Authentication failed. Check your credentials.";
      setStatus({ message: errorMessage, type: "error" });
      console.error("Authentication error:", error.response?.data || error);
    } finally {
      setIsLoading(false);
    }
  };

  const StatusIcon = () => {
    if (!status) return null;
    if (status.type === "success") return <CheckCircleIcon className="h-5 w-5 text-emerald-600" />;
    if (status.type === "error") return <XCircleIcon className="h-5 w-5 text-rose-600" />;
    return <InformationCircleIcon className="h-5 w-5 text-indigo-600" />;
  };

  return (
    <form className="space-y-5" onSubmit={handleSubmit}>
      {isRegister && (
        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700">Full Name</label>
          <div className="relative">
            <UserIcon className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
            <input
              className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 pl-10 pr-4 py-2.5 text-slate-900 placeholder-slate-400"
              onChange={(event) => setFullName(event.target.value)}
              placeholder="John Doe"
              type="text"
              value={fullName}
            />
          </div>
        </div>
      )}
      <div>
        <label className="mb-1.5 block text-sm font-medium text-slate-700">Email</label>
        <div className="relative">
          <EnvelopeIcon className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
          <input
            className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 pl-10 pr-4 py-2.5 text-slate-900 placeholder-slate-400"
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@example.com"
            type="email"
            value={email}
            required
          />
        </div>
      </div>
      <div>
        <label className="mb-1.5 block text-sm font-medium text-slate-700">Password</label>
        <div className="relative">
          <LockClosedIcon className="absolute left-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
          <input
            className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 pl-10 pr-4 py-2.5 text-slate-900 placeholder-slate-400"
            onChange={(event) => setPassword(event.target.value)}
            placeholder="••••••••"
            type="password"
            value={password}
            required
          />
        </div>
      </div>
      <button 
        className="w-full rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 px-4 py-3 font-semibold text-white shadow-lg transition-all hover:from-indigo-700 hover:to-purple-700 hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed" 
        type="submit"
        disabled={isLoading}
      >
        {isLoading ? (
          <span className="flex items-center justify-center gap-2">
            <svg className="h-5 w-5 animate-spin" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
            </svg>
            Processing...
          </span>
        ) : (
          isRegister ? "Create Account" : "Sign In"
        )}
      </button>
      {status && (
        <div className={`flex items-center gap-2 rounded-lg p-3 text-sm ${
          status.type === "success"
            ? "bg-emerald-50 text-emerald-700"
            : status.type === "error"
            ? "bg-rose-50 text-rose-700"
            : "bg-indigo-50 text-indigo-700"
        }`}>
          <StatusIcon />
          <span>{status.message}</span>
        </div>
      )}
    </form>
  );
};

export default AuthForm;

