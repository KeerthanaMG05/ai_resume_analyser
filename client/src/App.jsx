import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";

import Navbar from "./components/Navbar.jsx";
import AnalyzeResumePage from "./pages/AnalyzeResumePage.jsx";
import AuthPage from "./pages/AuthPage.jsx";
import UploadResumePage from "./pages/UploadResumePage.jsx";
import SubscriptionPage from "./pages/Subscription.jsx";
import PaymentPage from "./pages/PaymentPage.jsx";

const App = () => {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50 text-slate-900">
        <Navbar />
        <main className="mx-auto mt-8 max-w-6xl px-4 pb-16 sm:px-6 lg:px-8">
          <Routes>
            <Route path="/" element={<AuthPage />} />
            <Route path="/upload" element={<UploadResumePage />} />
            <Route path="/analyze" element={<AnalyzeResumePage />} />
            <Route path="/subscription" element={<SubscriptionPage />} />
            <Route path="/payment" element={<PaymentPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
};

export default App;

