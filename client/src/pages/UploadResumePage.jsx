import React from "react";
import { Link } from "react-router-dom";
import { LockClosedIcon } from "@heroicons/react/24/outline";

import ResumeUploadForm from "../components/ResumeUploadForm.jsx";

const UploadResumePage = () => {
  const token = localStorage.getItem("accessToken");

  if (!token) {
    return (
      <div className="flex min-h-[calc(100vh-120px)] items-center justify-center">
        <div className="mx-auto max-w-md rounded-2xl bg-white p-8 text-center shadow-xl">
          <div className="mb-4 flex justify-center">
            <div className="rounded-full bg-slate-100 p-3">
              <LockClosedIcon className="h-8 w-8 text-slate-600" />
            </div>
          </div>
          <h2 className="mb-2 text-xl font-semibold text-slate-900">Authentication Required</h2>
          <p className="mb-6 text-slate-600">You must sign in before uploading resumes.</p>
          <Link 
            className="inline-block rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-2.5 font-semibold text-white shadow-lg transition-all hover:from-indigo-700 hover:to-purple-700 hover:shadow-xl" 
            to="/"
          >
            Go to Login
          </Link>
        </div>
      </div>
    );
  }

  return <ResumeUploadForm />;
};

export default UploadResumePage;

