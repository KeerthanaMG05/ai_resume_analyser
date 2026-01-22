import React from "react";
import { CheckCircleIcon, XCircleIcon, ChartBarIcon, SparklesIcon } from "@heroicons/react/24/solid";

const AnalysisResultCard = ({ analysis, isPremium = false }) => {
  if (!analysis) {
    return null;
  }

  const { job_title, overall_score, skill_score, gap_details, matched_skills = [], missing_skills = [], premium_upgrade_message } = analysis;

  const getScoreColor = (score) => {
    if (score >= 80) return "text-emerald-600";
    if (score >= 60) return "text-yellow-600";
    return "text-rose-600";
  };

  const getScoreBgColor = (score) => {
    if (score >= 80) return "bg-emerald-100";
    if (score >= 60) return "bg-yellow-100";
    return "bg-rose-100";
  };

  const getScoreRingColor = (score) => {
    if (score >= 80) return "ring-emerald-500";
    if (score >= 60) return "ring-yellow-500";
    return "ring-rose-500";
  };

  return (
    <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
      <div className="mb-6 flex items-center gap-3">
        <div className="rounded-lg bg-gradient-to-br from-indigo-500 to-purple-600 p-2">
          <ChartBarIcon className="h-6 w-6 text-white" />
        </div>
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Analysis Results</h2>
          <p className="text-sm text-slate-600">Job Title: <span className="font-semibold text-slate-900">{job_title}</span></p>
        </div>
      </div>

      <div className="mb-8 grid gap-6 md:grid-cols-2">
        <div className={`relative overflow-hidden rounded-xl border-2 ${getScoreRingColor(overall_score)} border-opacity-50 ${getScoreBgColor(overall_score)} p-6`}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-wide text-slate-600">Overall Score</p>
              <p className={`mt-2 text-5xl font-bold ${getScoreColor(overall_score)}`}>
                {overall_score}%
              </p>
            </div>
            <div className={`rounded-full ${getScoreBgColor(overall_score)} p-4`}>
              <ChartBarIcon className={`h-8 w-8 ${getScoreColor(overall_score)}`} />
            </div>
          </div>
          <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-white/50">
            <div
              className={`h-full transition-all duration-1000 ${
                overall_score >= 80
                  ? "bg-emerald-500"
                  : overall_score >= 60
                  ? "bg-yellow-500"
                  : "bg-rose-500"
              }`}
              style={{ width: `${overall_score}%` }}
            />
          </div>
        </div>

        <div className={`relative overflow-hidden rounded-xl border-2 ${getScoreRingColor(skill_score)} border-opacity-50 ${getScoreBgColor(skill_score)} p-6`}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold uppercase tracking-wide text-slate-600">Skill Score</p>
              <p className={`mt-2 text-5xl font-bold ${getScoreColor(skill_score)}`}>
                {skill_score}%
              </p>
            </div>
            <div className={`rounded-full ${getScoreBgColor(skill_score)} p-4`}>
              <CheckCircleIcon className={`h-8 w-8 ${getScoreColor(skill_score)}`} />
            </div>
          </div>
          <div className="mt-4 h-2 w-full overflow-hidden rounded-full bg-white/50">
            <div
              className={`h-full transition-all duration-1000 ${
                skill_score >= 80
                  ? "bg-emerald-500"
                  : skill_score >= 60
                  ? "bg-yellow-500"
                  : "bg-rose-500"
              }`}
              style={{ width: `${skill_score}%` }}
            />
          </div>
        </div>
      </div>

      {gap_details && Object.keys(gap_details).length > 0 && (
        <div>
          <h3 className="mb-4 text-xl font-bold text-slate-900">Skill Gap Analysis</h3>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {Object.entries(gap_details).map(([bucket, skills]) => (
              <div
                key={bucket}
                className="group rounded-xl border border-slate-200 bg-slate-50 p-5 transition-all hover:border-indigo-300 hover:bg-indigo-50 hover:shadow-md"
              >
                <div className="mb-3 flex items-center gap-2">
                  <div className="rounded-lg bg-indigo-100 p-1.5">
                    <XCircleIcon className="h-4 w-4 text-indigo-600" />
                  </div>
                  <p className="font-semibold capitalize text-slate-900">{bucket.replace(/_/g, " ")}</p>
                </div>
                <ul className="space-y-2">
                  {skills && skills.length > 0 ? (
                    skills.map((skill, index) => (
                      <li key={index} className="flex items-start gap-2 text-sm text-slate-700">
                        <span className="mt-1 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-rose-400"></span>
                        <span>{skill}</span>
                      </li>
                    ))
                  ) : (
                    <li className="flex items-center gap-2 text-sm text-emerald-700">
                      <CheckCircleIcon className="h-4 w-4" />
                      <span className="font-medium">No gaps detected</span>
                    </li>
                  )}
                </ul>
              </div>
            ))}
          </div>
        </div>
      )}

      {isPremium ? (
        <div className="mt-8 grid gap-6 md:grid-cols-2">
          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-6">
            <h4 className="mb-4 text-lg font-semibold text-slate-900">Matched Skills</h4>
            {matched_skills && matched_skills.length > 0 ? (
              <ul className="flex flex-wrap gap-2">
                {matched_skills.map((skill) => (
                  <li key={skill} className="rounded-full bg-emerald-100 px-3 py-1 text-sm font-medium text-emerald-700">
                    {skill}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-600">Run a fresh analysis to unlock matched skills.</p>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-6">
            <h4 className="mb-4 text-lg font-semibold text-slate-900">Missing Skills</h4>
            {missing_skills && missing_skills.length > 0 ? (
              <ul className="flex flex-wrap gap-2">
                {missing_skills.slice(0, 12).map((skill) => (
                  <li key={skill} className="rounded-full bg-rose-100 px-3 py-1 text-sm font-medium text-rose-700">
                    {skill}
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-sm text-slate-600">Great news! No missing skills detected.</p>
            )}
          </div>
        </div>
      ) : (
        <div className="mt-8 rounded-2xl border border-dashed border-indigo-200 bg-indigo-50/60 p-6 text-center text-sm text-indigo-700">
          <div className="mb-2 flex items-center justify-center gap-2 font-semibold">
            <SparklesIcon className="h-5 w-5" />
            Premium insights
          </div>
          <p>{premium_upgrade_message ?? "Upgrade to view matched skills, missing skills, and interactive analytics."}</p>
        </div>
      )}
    </section>
  );
};

export default AnalysisResultCard;






