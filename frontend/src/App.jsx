import React from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ToastProvider } from './contexts/ToastContext';
import Navbar from './components/Navbar';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import ForgotPassword from './pages/ForgotPassword';
import Dashboard from './pages/Dashboard';
import EmployerDashboard from './pages/EmployerDashboard';
import ManageJobs from './pages/ManageJobs';
import JobSearch from './pages/JobSearch';
import JobDetail from './pages/JobDetail';
import ResumeAnalysis from './pages/ResumeAnalysis';
import Profile from './pages/Profile';
import CareerCounseling from './pages/CareerCounseling';
import ApplicationTracking from './pages/ApplicationTracking';
import AIAssistant from './pages/AIAssistant';
import ResumeScreening from './pages/ResumeScreening';
import { useAuth } from './contexts/AuthContext';
import { Navigate } from 'react-router-dom';
import { AnimatePresence } from 'framer-motion';
import useSmoothScroll from './hooks/useSmoothScroll';

const ProtectedRoute = ({ children }) => {
  const { isAuthenticated } = useAuth();
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

const AnimatedRoutes = () => {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<LandingPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
  <Route path="/forgot-password" element={<ForgotPassword />} />
        <Route path="/dashboard" element={
          <ProtectedRoute>
            <Dashboard />
          </ProtectedRoute>
        } />
        <Route path="/employer-dashboard" element={
          <ProtectedRoute>
            <EmployerDashboard />
          </ProtectedRoute>
        } />
        <Route path="/manage-jobs" element={
          <ProtectedRoute>
            <ManageJobs />
          </ProtectedRoute>
        } />
        <Route path="/jobs" element={<JobSearch />} />
  <Route path="/jobs/:id" element={<JobDetail />} />
        <Route path="/resume-analysis" element={
          <ProtectedRoute>
            <ResumeAnalysis />
          </ProtectedRoute>
        } />
        <Route path="/career-counseling" element={
          <ProtectedRoute>
            <CareerCounseling />
          </ProtectedRoute>
        } />
        <Route path="/applications" element={
          <ProtectedRoute>
            <ApplicationTracking />
          </ProtectedRoute>
        } />
        <Route path="/profile" element={
          <ProtectedRoute>
            <Profile />
          </ProtectedRoute>
        } />
        <Route path="/ai-assistant" element={
          <ProtectedRoute>
            <AIAssistant />
          </ProtectedRoute>
        } />
        <Route path="/resume-screening" element={
          <ProtectedRoute>
            <ResumeScreening />
          </ProtectedRoute>
        } />
      </Routes>
    </AnimatePresence>
  );
}

function App() {
  useSmoothScroll();

  return (
    <ThemeProvider>
      <AuthProvider>
        <ToastProvider>
          <Router>
            <div className="min-h-screen bg-gray-50 dark:bg-gray-900 text-gray-800 dark:text-gray-100 transition-colors">
              <Navbar />
              <div className="px-0">
                <AnimatedRoutes />
              </div>
            </div>
          </Router>
        </ToastProvider>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App;
