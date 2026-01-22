import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { BoltIcon } from "@heroicons/react/24/solid";

import AuthForm from "../components/AuthForm.jsx";

const AuthPage = () => {
  const [mode, setMode] = useState("login");
  const navigate = useNavigate();

  const handleSuccess = () => {
    if (mode === "login") {
      navigate("/upload");
    } else {
      setMode("login");
    }
  };

  return (
    <div className="flex min-h-[calc(100vh-120px)] items-center justify-center">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <div className="mb-4 flex justify-center">
            <div className="rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 p-3 shadow-lg">
              <BoltIcon className="h-8 w-8 text-white" />
            </div>
          </div>
          <h1 className="text-3xl font-bold text-slate-900">Welcome Back</h1>
          <p className="mt-2 text-slate-600">Sign in to analyze your resume with AI</p>
        </div>
        
        <div className="rounded-2xl bg-white p-8 shadow-xl card-hover">
          <div className="mb-6 flex justify-center gap-2 rounded-lg bg-slate-100 p-1">
            <button
              className={`flex-1 rounded-md px-4 py-2.5 text-sm font-semibold transition-all ${
                mode === "login"
                  ? "bg-white text-indigo-600 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
              onClick={() => setMode("login")}
              type="button"
            >
              Log In
            </button>
            <button
              className={`flex-1 rounded-md px-4 py-2.5 text-sm font-semibold transition-all ${
                mode === "register"
                  ? "bg-white text-indigo-600 shadow-sm"
                  : "text-slate-600 hover:text-slate-900"
              }`}
              onClick={() => setMode("register")}
              type="button"
            >
              Register
            </button>
          </div>
          <AuthForm mode={mode} onSuccess={handleSuccess} />
        </div>
      </div>
    </div>
  );
};

export default AuthPage;

