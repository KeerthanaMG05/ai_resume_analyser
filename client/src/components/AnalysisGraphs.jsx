import React from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

const PIE_COLORS = ["#34d399", "#f87171"];

const AnalysisGraphs = ({ analysis, isPremium }) => {
  if (!analysis) {
    return null;
  }

  if (!isPremium || !analysis.similarity_score) {
    return (
      <section className="rounded-2xl border border-dashed border-indigo-200 bg-white p-8 text-center shadow-sm">
        <h3 className="text-xl font-semibold text-slate-900">Analytics Dashboard</h3>
        <p className="mt-2 text-sm text-slate-600">
          Upgrade to the premium plan to unlock interactive charts, live similarity tracking, and skill category breakdowns.
        </p>
      </section>
    );
  }

  const matchedCount = analysis?.matched_skills?.length ?? 0;
  const missingCount = analysis?.missing_skills?.length ?? 0;
  const pieData = [
    { name: "Matched Skills", value: matchedCount },
    { name: "Missing Skills", value: missingCount },
  ];

  const barData = (analysis?.skill_categories ?? []).map((item) => ({
    name: item.category,
    matched: item.matched,
    missing: item.missing,
  }));

  const radarData = barData.map((item) => {
    const total = item.matched + item.missing || 1;
    return { category: item.name, score: Math.round((item.matched / total) * 100) };
  });

  const similaritySeries = [
    { metric: "Similarity", score: analysis.similarity_score ?? 0 },
    { metric: "Skill Score", score: analysis.skill_score ?? 0 },
  ];

  return (
    <section className="rounded-2xl bg-white p-8 shadow-xl card-hover">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h3 className="text-2xl font-bold text-slate-900">Visual Insights</h3>
          <p className="text-sm text-slate-600">Understand how your resume stacks up against the job requirements.</p>
        </div>
        <div className="rounded-full bg-emerald-50 px-4 py-1 text-sm font-semibold text-emerald-600">
          Live metrics enabled
        </div>
      </div>
      <div className="grid gap-8 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-100 p-4">
          <h4 className="mb-2 text-base font-semibold text-slate-900">Skill Match Ratio</h4>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={50} outerRadius={90} paddingAngle={5}>
                {pieData.map((entry, index) => (
                  <Cell key={`cell-${entry.name}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl border border-slate-100 p-4">
          <h4 className="mb-2 text-base font-semibold text-slate-900">Skill Categories</h4>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={barData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Legend />
              <Bar dataKey="matched" fill="#6366f1" />
              <Bar dataKey="missing" fill="#f97316" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl border border-slate-100 p-4">
          <h4 className="mb-2 text-base font-semibold text-slate-900">Strength Radar</h4>
          <ResponsiveContainer width="100%" height={300}>
            <RadarChart data={radarData}>
              <PolarGrid />
              <PolarAngleAxis dataKey="category" />
              <PolarRadiusAxis />
              <Radar dataKey="score" stroke="#8b5cf6" fill="#c4b5fd" fillOpacity={0.45} />
              <Tooltip />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        <div className="rounded-xl border border-slate-100 p-4">
          <h4 className="mb-2 text-base font-semibold text-slate-900">Similarity Progress</h4>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={similaritySeries}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="metric" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Line type="monotone" dataKey="score" stroke="#10b981" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </section>
  );
};

export default AnalysisGraphs;



