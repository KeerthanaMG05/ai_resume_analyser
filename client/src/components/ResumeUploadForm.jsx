import React, { useState, useRef } from "react";
import { DocumentArrowUpIcon, CheckCircleIcon, XCircleIcon, InformationCircleIcon } from "@heroicons/react/24/solid";
import { DocumentTextIcon } from "@heroicons/react/24/outline";

import api from "../services/api";

const ResumeUploadForm = () => {
  const [file, setFile] = useState(null);
  const [version, setVersion] = useState("1.0");
  const [status, setStatus] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && (droppedFile.type === "application/pdf" || droppedFile.type.includes("wordprocessingml"))) {
      setFile(droppedFile);
    } else {
      setStatus({ message: "Please upload a PDF or DOCX file.", type: "error" });
    }
  };

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setStatus(null);
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!file) {
      setStatus({ message: "Please select a resume file.", type: "error" });
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("version", version);

    try {
      setIsUploading(true);
      setStatus({ message: "Uploading resume...", type: "info" });
      const { data } = await api.post("/resumes/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const resumeId = data?.resume?.id;
      if (resumeId) {
        localStorage.setItem("lastResumeId", resumeId);
      }
      setStatus({ message: `Resume uploaded successfully! Resume ID: ${resumeId}`, type: "success" });
      setFile(null);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    } catch (error) {
      setStatus({ message: "Failed to upload resume. Please try again.", type: "error" });
    } finally {
      setIsUploading(false);
    }
  };

  const StatusIcon = () => {
    if (!status) return null;
    if (status.type === "success") return <CheckCircleIcon className="h-5 w-5 text-emerald-600" />;
    if (status.type === "error") return <XCircleIcon className="h-5 w-5 text-rose-600" />;
    return <InformationCircleIcon className="h-5 w-5 text-indigo-600" />;
  };

  return (
    <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-900">Upload Resume</h2>
        <p className="mt-2 text-slate-600">Upload your resume in PDF or DOCX format for AI analysis</p>
      </div>
      
      <form className="space-y-6" onSubmit={handleSubmit}>
        <div
          className={`relative rounded-xl border-2 border-dashed transition-all ${
            isDragging
              ? "border-indigo-500 bg-indigo-50"
              : file
              ? "border-emerald-300 bg-emerald-50"
              : "border-slate-300 bg-slate-50 hover:border-indigo-400 hover:bg-indigo-50/50"
          }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <div className="flex flex-col items-center justify-center p-8 text-center">
            <div className={`mb-4 rounded-full p-4 ${
              file ? "bg-emerald-100" : "bg-indigo-100"
            }`}>
              {file ? (
                <CheckCircleIcon className="h-8 w-8 text-emerald-600" />
              ) : (
                <DocumentTextIcon className="h-8 w-8 text-indigo-600" />
              )}
            </div>
            {file ? (
              <div>
                <p className="text-sm font-semibold text-emerald-700">{file.name}</p>
                <p className="mt-1 text-xs text-slate-500">
                  {(file.size / 1024 / 1024).toFixed(2)} MB
                </p>
              </div>
            ) : (
              <div>
                <p className="text-sm font-medium text-slate-700">
                  Drag and drop your resume here, or{" "}
                  <button
                    type="button"
                    className="text-indigo-600 hover:text-indigo-700 font-semibold"
                    onClick={() => fileInputRef.current?.click()}
                  >
                    browse
                  </button>
                </p>
                <p className="mt-2 text-xs text-slate-500">PDF, DOCX up to 10MB</p>
              </div>
            )}
            <input
              ref={fileInputRef}
              accept=".pdf,.docx,.doc"
              className="hidden"
              onChange={handleFileChange}
              type="file"
            />
          </div>
        </div>

        <div>
          <label className="mb-1.5 block text-sm font-medium text-slate-700">Version</label>
          <input
            className="input-focus w-full rounded-lg border border-slate-300 bg-slate-50 px-4 py-2.5 text-slate-900 placeholder-slate-400"
            onChange={(event) => setVersion(event.target.value)}
            placeholder="e.g., 1.0, 2.0, latest"
            type="text"
            value={version}
          />
        </div>

        <button
          className="w-full rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 px-6 py-3 font-semibold text-white shadow-lg transition-all hover:from-indigo-700 hover:to-purple-700 hover:shadow-xl disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          type="submit"
          disabled={!file || isUploading}
        >
          {isUploading ? (
            <>
              <svg className="h-5 w-5 animate-spin" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
              Uploading...
            </>
          ) : (
            <>
              <DocumentArrowUpIcon className="h-5 w-5" />
              Upload Resume
            </>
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
    </section>
  );
};

export default ResumeUploadForm;






