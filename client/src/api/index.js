import api from "../services/api";

export const analyzeResume = (payload) => api.post("/analysis/analyze", payload);

export const getAnalysisById = (analysisId) => api.get(`/analysis/${analysisId}`);

export const fetchJobDescription = (url) =>
  api.post("/analysis/fetch-job-description", { url });

export const generateInterviewQuestions = (payload) =>
  api.post("/analysis/interview-questions", payload);

export const getResumeById = (resumeId) => api.get(`/resumes/${resumeId}`);

export const getSubscriptionStatus = () => api.get("/subscription/status");

export const createSubscription = (payload) => api.post("/subscription/create", payload);

export const createPaymentOrder = (payload) => api.post("/subscription/payment/order", payload);

export const verifyPayment = (payload) => api.post("/subscription/payment/verify", payload);

export const uploadUpiProof = ({ paymentId, file }) => {
  const formData = new FormData();
  formData.append("payment_id", paymentId);
  formData.append("screenshot", file);
  return api.post("/subscription/payment/upi/upload-proof", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};


