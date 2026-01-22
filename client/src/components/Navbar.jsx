import React from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { 
  DocumentArrowUpIcon, 
  ChartBarIcon, 
  ArrowRightOnRectangleIcon,
  UserCircleIcon,
  BoltIcon,
  SparklesIcon,
  BanknotesIcon
} from "@heroicons/react/24/outline";

const Navbar = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const token = localStorage.getItem("accessToken");

  const handleLogout = () => {
    localStorage.removeItem("accessToken");
    localStorage.removeItem("lastResumeId");
    localStorage.removeItem("lastAnalysisId");
    navigate("/");
  };

  const isActive = (path) => location.pathname === path;

  return (
    <header className="border-b border-slate-200/60 bg-white/80 backdrop-blur-lg shadow-sm sticky top-0 z-50">
      <nav className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8">
        <Link 
          className="flex items-center gap-2 text-xl font-bold gradient-text transition-opacity hover:opacity-80" 
          to="/"
        >
          <BoltIcon className="h-6 w-6 text-indigo-600" />
          <span>AI Resume Analyzer</span>
        </Link>
        <div className="flex items-center gap-2 sm:gap-4">
          {token && (
            <>
              <Link 
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                  isActive("/upload")
                    ? "bg-indigo-100 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
                to="/upload"
              >
                <DocumentArrowUpIcon className="h-4 w-4" />
                <span className="hidden sm:inline">Upload Resume</span>
                <span className="sm:hidden">Upload</span>
              </Link>
              <Link 
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                  isActive("/analyze")
                    ? "bg-indigo-100 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
                to="/analyze"
              >
                <ChartBarIcon className="h-4 w-4" />
                <span>Analyze</span>
              </Link>
              <Link 
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                  isActive("/subscription")
                    ? "bg-indigo-100 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
                to="/subscription"
              >
                <SparklesIcon className="h-4 w-4" />
                <span>Plans</span>
              </Link>
              <Link 
                className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                  isActive("/payment")
                    ? "bg-indigo-100 text-indigo-700"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                }`}
                to="/payment"
              >
                <BanknotesIcon className="h-4 w-4" />
                <span>Pay</span>
              </Link>
            </>
          )}
          {token ? (
            <button 
              className="flex items-center gap-1.5 rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition-all hover:bg-slate-800 hover:shadow-md" 
              onClick={handleLogout} 
              type="button"
            >
              <ArrowRightOnRectangleIcon className="h-4 w-4" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          ) : (
            <Link 
              className={`flex items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium transition-all ${
                isActive("/")
                  ? "bg-indigo-100 text-indigo-700"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
              to="/"
            >
              <UserCircleIcon className="h-4 w-4" />
              <span>Sign In</span>
            </Link>
          )}
        </div>
      </nav>
    </header>
  );
};

export default Navbar;






