import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { Briefcase, LogOut, User, Menu, X, ChevronDown, Sun, Moon } from 'lucide-react';
import { useTheme } from '../contexts/ThemeContext';

const Navbar = () => {
  const { user, userType, logout, isAuthenticated } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <nav className="bg-white/80 backdrop-blur supports-[backdrop-filter]:bg-white/70 shadow-sm border-b sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center space-x-2 group" onClick={() => setMobileOpen(false)}>
              <Briefcase className="h-8 w-8 text-brand-600 group-hover:text-brand-700 transition-colors" />
              <span className="text-xl font-bold text-gray-900 tracking-tight group-hover:text-brand-700">TalentForge</span>
            </Link>
          </div>
          <div className="hidden md:flex items-center space-x-1">
            <button onClick={toggleTheme} className="p-2 rounded-md hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-600 dark:text-gray-300">
              {theme === 'light' ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
            </button>
            {isAuthenticated && (
              <>
                <NavLink to={userType === 'employer' ? '/employer-dashboard' : '/dashboard'} label="Dashboard" />
                <NavLink to="/jobs" label="Find Jobs" show={userType === 'jobseeker'} />
                <NavLink to="/resume-analysis" label="Resume Analysis" show={userType === 'jobseeker'} />
                <NavLink to="/ai-assistant" label="AI Assistant" />
                <NavLink to="/career-counseling" label="Career Counseling" show={userType === 'jobseeker'} />
                <NavLink to="/manage-jobs" label="Manage Jobs" show={userType === 'employer'} />
                <NavLink to="/resume-screening" label="AI Screening" show={userType === 'employer'} />
              </>
            )}
          </div>
          <div className="flex items-center md:space-x-4">
            {!isAuthenticated && (
              <div className="hidden md:flex items-center space-x-2">
                <Link to="/login" className="text-sm font-medium text-gray-700 hover:text-brand-600 px-3 py-2">Login</Link>
                <Link to="/signup" className="btn-primary text-sm">Sign Up</Link>
              </div>
            )}
            {isAuthenticated && (
              <div className="relative">
                <button onClick={() => setProfileOpen(o=>!o)} className="flex items-center space-x-2 px-3 py-2 rounded-md hover:bg-gray-100">
                  <User className="h-5 w-5 text-gray-500" />
                  <span className="text-sm font-medium text-gray-700 hidden sm:inline">{user.full_name || user.username}</span>
                  <ChevronDown className="h-4 w-4 text-gray-400" />
                </button>
                {profileOpen && (
                  <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg border py-2 text-sm z-50">
                    <Link to={userType === 'employer' ? '/employer-dashboard' : '/dashboard'} className="block px-4 py-2 hover:bg-gray-50" onClick={()=>setProfileOpen(false)}>Dashboard</Link>
                    <Link to="/profile" className="block px-4 py-2 hover:bg-gray-50" onClick={()=>setProfileOpen(false)}>Profile</Link>
                    <Link to="/ai-assistant" className="block px-4 py-2 hover:bg-gray-50" onClick={()=>setProfileOpen(false)}>AI Assistant</Link>
                    {userType === 'jobseeker' && <Link to="/applications" className="block px-4 py-2 hover:bg-gray-50" onClick={()=>setProfileOpen(false)}>My Applications</Link>}
                    {userType === 'employer' && <Link to="/resume-screening" className="block px-4 py-2 hover:bg-gray-50" onClick={()=>setProfileOpen(false)}>AI Screening</Link>}
                    <button onClick={handleLogout} className="flex items-center w-full text-left px-4 py-2 hover:bg-red-50 text-red-600"><LogOut className="h-4 w-4 mr-2" />Logout</button>
                  </div>
                )}
              </div>
            )}
            <button className="md:hidden p-2 text-gray-600" onClick={()=>setMobileOpen(o=>!o)}>
              {mobileOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>
      {mobileOpen && (
        <div className="md:hidden border-t bg-white px-4 py-4 space-y-2">
          {isAuthenticated ? (
            <>
              <MobileLink to={userType === 'employer' ? '/employer-dashboard' : '/dashboard'} onClick={()=>setMobileOpen(false)}>Dashboard</MobileLink>
              {userType === 'jobseeker' && <MobileLink to="/jobs" onClick={()=>setMobileOpen(false)}>Find Jobs</MobileLink>}
              {userType === 'jobseeker' && <MobileLink to="/resume-analysis" onClick={()=>setMobileOpen(false)}>Resume Analysis</MobileLink>}
              <MobileLink to="/ai-assistant" onClick={()=>setMobileOpen(false)}>AI Assistant</MobileLink>
              {userType === 'jobseeker' && <MobileLink to="/career-counseling" onClick={()=>setMobileOpen(false)}>Career Counseling</MobileLink>}
              {userType === 'employer' && <MobileLink to="/manage-jobs" onClick={()=>setMobileOpen(false)}>Manage Jobs</MobileLink>}
              {userType === 'employer' && <MobileLink to="/resume-screening" onClick={()=>setMobileOpen(false)}>AI Screening</MobileLink>}
              <button onClick={()=>{handleLogout(); setMobileOpen(false);}} className="w-full text-left px-3 py-2 rounded-md text-sm font-medium text-red-600 hover:bg-red-50">Logout</button>
            </>
          ) : (
            <>
              <MobileLink to="/login" onClick={()=>setMobileOpen(false)}>Login</MobileLink>
              <Link to="/signup" onClick={()=>setMobileOpen(false)} className="btn-primary w-full justify-center">Sign Up</Link>
            </>
          )}
        </div>
      )}
    </nav>
  );
};

const NavLink = ({ to, label, show = true }) => {
  if (!show) return null;
  return (
    <Link to={to} className="px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:text-brand-600 hover:bg-brand-50 transition-colors">
      {label}
    </Link>
  );
};

const MobileLink = ({ to, children, onClick }) => (
  <Link to={to} onClick={onClick} className="block px-3 py-2 rounded-md text-sm font-medium text-gray-700 hover:bg-brand-50">
    {children}
  </Link>
);

export default Navbar;
