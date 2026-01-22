import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { 
  ChartBarIcon, 
  DocumentTextIcon, 
  BriefcaseIcon,
  CheckCircleIcon,
  XCircleIcon,
  InformationCircleIcon,
  ArrowPathIcon,
  GlobeAltIcon,
  SparklesIcon
} from "@heroicons/react/24/outline";
import { LockClosedIcon } from "@heroicons/react/24/solid";

import AnalysisResultCard from "../components/AnalysisResultCard.jsx";
import AnalysisGraphs from "../components/AnalysisGraphs.jsx";
import {
  analyzeResume as analyzeResumeApi,
  fetchJobDescription as fetchJobDescriptionApi,
  generateInterviewQuestions,
  getAnalysisById,
  getResumeById,
  getSubscriptionStatus,
} from "../api";

const AnalyzeResumePage = () => {
  const token = localStorage.getItem("accessToken");
  const [resumeId, setResumeId] = useState(localStorage.getItem("lastResumeId") ?? "");
  const [jobTitle, setJobTitle] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [jobUrl, setJobUrl] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [status, setStatus] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isFetchingJob, setIsFetchingJob] = useState(false);
  const [subscription, setSubscription] = useState(null);
  const [isGeneratingQuestions, setIsGeneratingQuestions] = useState(false);
  const [interviewQuestions, setInterviewQuestions] = useState(null);

  const isPremium = Boolean(subscription?.is_premium);

  const loadSubscriptionStatus = useCallback(async () => {
    try {
      const { data } = await getSubscriptionStatus();
      setSubscription(data);
    } catch (error) {
      console.error("Unable to load subscription status", error);
    }
  }, []);

  useEffect(() => {
    if (token) {
      loadSubscriptionStatus();
    }
  }, [token, loadSubscriptionStatus]);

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
          <p className="mb-6 text-slate-600">Sign in to run AI analysis.</p>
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

  const handleAnalyze = async (event) => {
    event.preventDefault();
    if (!resumeId || !jobTitle || !jobDescription) {
      setStatus({ message: "Please fill in all fields.", type: "error" });
      return;
    }

    try {
      setIsAnalyzing(true);
      setStatus({ message: "Analyzing resume with AI... This may take a moment.", type: "info" });
      const { data } = await analyzeResumeApi({
        resume_id: Number(resumeId),
        job_title: jobTitle,
        job_description: jobDescription,
      });
      setAnalysis(data);
      localStorage.setItem("lastAnalysisId", data.id);
      setStatus({ message: "Analysis complete! View results below.", type: "success" });
    } catch (error) {
      setStatus({ message: "Failed to analyze resume. Please try again.", type: "error" });
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleFetchLast = async () => {
    const lastId = localStorage.getItem("lastAnalysisId");
    if (!lastId) {
      setStatus({ message: "No analysis found. Run a new analysis first.", type: "info" });
      return;
    }
    try {
      setIsLoading(true);
      setStatus({ message: "Fetching analysis...", type: "info" });
      const { data } = await getAnalysisById(lastId);
      setAnalysis(data);
      setStatus({ message: "Analysis loaded successfully.", type: "success" });
    } catch (error) {
      setStatus({ message: "Unable to fetch analysis result.", type: "error" });
    } finally {
      setIsLoading(false);
    }
  };

  const handleFetchJobDescription = async () => {
    if (!jobUrl) {
      setStatus({ message: "Paste a job description URL first.", type: "error" });
      return;
    }
    if (!isPremium) {
      setStatus({ message: "Job scraping is a premium feature. Upgrade to continue.", type: "error" });
      return;
    }
    try {
      setIsFetchingJob(true);
      const { data } = await fetchJobDescriptionApi(jobUrl);
      if (data.title) {
        setJobTitle((prev) => (prev ? prev : data.title));
      }
      setJobDescription(data.description);
      setStatus({ message: "Job description fetched and applied.", type: "success" });
    } catch (error) {
      setStatus({ message: "Unable to fetch job description. Please try another URL.", type: "error" });
    } finally {
      setIsFetchingJob(false);
    }
  };

  const handleGenerateQuestions = async () => {
    if (!isPremium) {
      setStatus({ message: "Interview questions are available on the premium plan.", type: "error" });
      return;
    }
    if (!resumeId || !jobDescription) {
      setStatus({ message: "Resume ID and job description are required.", type: "error" });
      return;
    }
    try {
      setIsGeneratingQuestions(true);
      const { data: resume } = await getResumeById(resumeId);
      if (!resume?.resume_text) {
        setStatus({ message: "Resume text not found. Please re-upload.", type: "error" });
        return;
      }
      const { data } = await generateInterviewQuestions({
        resume_text: resume.resume_text,
        job_description: jobDescription,
      });
      setInterviewQuestions(data);
      setStatus({ message: "Interview questions generated.", type: "success" });
    } catch (error) {
      setStatus({ message: "Unable to generate interview questions.", type: "error" });
    } finally {
      setIsGeneratingQuestions(false);
    }
  };

  const StatusIcon = () => {
    if (!status) return null;
    if (status.type === "success") return <CheckCircleIcon className="h-5 w-5 text-emerald-600" />;
    if (status.type === "error") return <XCircleIcon className="h-5 w-5 text-rose-600" />;
    return <InformationCircleIcon className="h-5 w-5 text-indigo-600" />;
  };

  return (
    <div className="space-y-6">
      <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
        <div className="mb-6 flex items-center gap-3">
          <div className="rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 p-2">
            <ChartBarIcon className="h-6 w-6 text-white" />
          </div>
          <div>
            <h2 className="text-2xl font-bold text-slate-900">AI Resume Analysis</h2>
            <p className="text-sm text-slate-600">Get detailed insights about your resume match</p>
          </div>
        </div>
        
        {subscription && (
          <div className="mb-4 flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm">
            <SparklesIcon className="h-5 w-5 text-indigo-500" />
            <span>
              Current plan:{" "}
              <span className="font-semibold text-slate-900 capitalize">{subscription.status}</span>{" "}
              {subscription.is_premium ? "(Premium access unlocked)" : "(Basic access)"}
            </span>
            <Link
              className="ml-auto rounded-lg border border-indigo-200 px-4 py-1.5 text-sm font-semibold text-indigo-600 transition hover:bg-indigo-50"
              to="/subscription"
            >
              Manage Plan
            </Link>
          </div>
        )}
        
        <form className="space-y-5" onSubmit={handleAnalyze}>
          <div>
            <label className="mb-1.5 flex items-center gap-2 text-sm font-medium text-slate-700">
              <DocumentTextIcon className="h-4 w-4" />
              Resume ID
            </label>
            <input
              className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-slate-900 placeholder-slate-400"
              onChange={(event) => setResumeId(event.target.value)}
              placeholder="Enter resume ID from upload"
              type="number"
              value={resumeId}
              required
            />
          </div>
          
          <div>
            <label className="mb-1.5 flex items-center gap-2 text-sm font-medium text-slate-700">
              <BriefcaseIcon className="h-4 w-4" />
              Job Title
            </label>
            <input
              className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-slate-900 placeholder-slate-400"
              onChange={(event) => setJobTitle(event.target.value)}
              placeholder="e.g., Software Engineer, Data Scientist"
              type="text"
              value={jobTitle}
              required
            />
          </div>

          <div>
            <label className="mb-1.5 flex items-center gap-2 text-sm font-medium text-slate-700">
              <GlobeAltIcon className="h-4 w-4" />
              Paste Job Description URL
            </label>
            <div className="flex flex-col gap-3 sm:flex-row">
              <input
                className="input-focus flex-1 rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-slate-900 placeholder-slate-400"
                onChange={(event) => setJobUrl(event.target.value)}
                placeholder="https://www.linkedin.com/jobs/..."
                type="url"
                value={jobUrl}
              />
              <button
                className="rounded-lg border border-indigo-200 bg-white px-4 py-2.5 text-sm font-semibold text-indigo-600 transition hover:bg-indigo-50 disabled:opacity-50 disabled:cursor-not-allowed"
                type="button"
                onClick={handleFetchJobDescription}
                disabled={isFetchingJob}
              >
                {isFetchingJob ? "Fetching..." : "Fetch JD"}
              </button>
            </div>
            {!isPremium && (
              <p className="mt-1 text-xs text-rose-500">Premium plan required for auto-fetch.</p>
            )}
          </div>
          
          <div>
            <label className="mb-1.5 block text-sm font-medium text-slate-700">Job Description</label>
            <textarea
              className="input-focus h-40 w-full rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-slate-900 placeholder-slate-400 resize-none"
              onChange={(event) => setJobDescription(event.target.value)}
              placeholder="Paste the complete job description here..."
              value={jobDescription}
              required
            />
          </div>
          
          <div className="flex flex-col gap-3 sm:flex-row">
            <button
              className="flex-1 rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition-all hover:from-indigo-700 hover:to-purple-700 hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              type="submit"
              disabled={isAnalyzing}
            >
              {isAnalyzing ? (
                <>
                  <svg className="h-5 w-5 animate-spin" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Analyzing...
                </>
              ) : (
                <>
                  <ChartBarIcon className="h-5 w-5" />
                  Analyze Resume
                </>
              )}
            </button>
            <button
              className="rounded-lg border-2 border-slate-300 bg-white px-6 py-3 font-semibold text-slate-700 transition-all hover:border-indigo-400 hover:bg-indigo-50 hover:text-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              onClick={handleFetchLast}
              type="button"
              disabled={isLoading}
            >
              <ArrowPathIcon className={`h-5 w-5 ${isLoading ? 'animate-spin' : ''}`} />
              Load Last Analysis
            </button>
          </div>
        </form>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <button
            className="flex-1 rounded-lg border border-indigo-200 bg-white px-4 py-3 text-sm font-semibold text-indigo-600 transition hover:bg-indigo-50 disabled:cursor-not-allowed disabled:opacity-60"
            type="button"
            onClick={handleGenerateQuestions}
            disabled={isGeneratingQuestions}
          >
            {isGeneratingQuestions ? "Preparing questions..." : "Generate Interview Questions"}
          </button>
          {!isPremium && (
            <Link
              className="rounded-lg bg-indigo-600 px-4 py-3 text-center text-sm font-semibold text-white shadow hover:bg-indigo-700"
              to="/subscription"
            >
              Upgrade for Premium Tools
            </Link>
          )}
        </div>
        
        {status && (
          <div className={`mt-4 flex items-center gap-2 rounded-lg p-3 text-sm ${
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
      </section>
      
      <AnalysisResultCard analysis={analysis} isPremium={isPremium} />
      <AnalysisGraphs analysis={analysis} isPremium={isPremium} />

      {interviewQuestions && (
        <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
          <div className="mb-4 flex items-center gap-3">
            <SparklesIcon className="h-6 w-6 text-indigo-500" />
            <div>
              <h3 className="text-xl font-semibold text-slate-900">AI Interview Questions</h3>
              <p className="text-sm text-slate-600">Personalized prompts generated for your profile</p>
            </div>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            {["technical", "hr", "role_specific"].map((section) => (
              <div key={section} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <h4 className="mb-3 text-base font-semibold capitalize text-slate-900">
                  {section.replace("_", " ")}
                </h4>
                <ul className="space-y-2 text-sm text-slate-700">
                  {interviewQuestions[section].map((question, index) => (
                    <li key={index} className="rounded-lg bg-white/70 p-2 shadow-sm">
                      {question}
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </section>
      )}
      {!interviewQuestions && analysis && !isPremium && (
        <section className="rounded-2xl border border-dashed border-indigo-200 bg-indigo-50/40 p-6 text-center">
          <p className="font-semibold text-indigo-700">Premium users can unlock AI-generated interview questions tailored to each role.</p>
        </section>
      )}
    </div>
  );
};

export default AnalyzeResumePage;

