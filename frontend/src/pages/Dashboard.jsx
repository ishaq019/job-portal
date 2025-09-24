import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { getMyApplications, getResumes, getUserStats } from '../services/api';
import { FileText, Search, TrendingUp, Briefcase, CheckCircle, Clock } from 'lucide-react';

const pageVariants = {
  initial: { opacity: 0, y: 20 },
  in: { opacity: 1, y: 0 },
  out: { opacity: 0, y: -20 },
};

const pageTransition = {
  type: 'tween',
  ease: 'anticipate',
  duration: 0.6,
};

const Dashboard = () => {
  const { user } = useAuth();
  const [loading, setLoading] = useState(true);
  const [applications, setApplications] = useState([]);
  const [resumeScore, setResumeScore] = useState(null);
  const [interviewCount, setInterviewCount] = useState(0);
  const [profileViews, setProfileViews] = useState(0); // Placeholder until endpoint exists
  const [activity, setActivity] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    const load = async () => {
      if (!user) return;
      setLoading(true);
      setError('');
      try {
        // Fetch stats endpoint (aggregated) plus fallback granular fetch
        const statsPromise = getUserStats().catch(()=>null);
        const [stats, apps, resumes] = await Promise.all([
          statsPromise,
          getMyApplications().catch(() => []),
          getResumes().catch(() => [])
        ]);
        if (apps) setApplications(apps);
        if (stats) {
          setInterviewCount(stats.interviews_scheduled || 0);
          setProfileViews(stats.profile_views || 0);
          if (typeof stats.resume_score === 'number') {
            setResumeScore(Math.round(stats.resume_score * 100));
          }
          if (Array.isArray(stats.recent_activity)) {
            setActivity(stats.recent_activity.map(a => ({
              action: a.action,
              time: a.time ? new Date(a.time).toLocaleDateString() : '',
              status: a.status || a.action
            })));
          }
        } else {
          const interviews = (apps || []).filter(a => (a.status || '').toLowerCase() === 'interview').length;
          setInterviewCount(interviews);
          if (resumes && resumes.length) {
            const scored = resumes.filter(r => typeof r.ats_score === 'number');
            if (scored.length) {
              const best = scored.sort((a,b)=> (b.ats_score||0) - (a.ats_score||0))[0];
              setResumeScore(Math.round((best.ats_score || 0) * 100));
            }
          }
          const recent = [...(apps||[])].sort((a,b)=> new Date(b.applied_at) - new Date(a.applied_at)).slice(0,5).map(a => ({
            action: `Applied to ${a.job?.title || 'a job'}`,
            time: new Date(a.applied_at).toLocaleDateString(),
            status: a.status
          }));
          setActivity(recent);
        }
      } catch (e) {
        setError('Failed loading dashboard data');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [user]);

  if (!user || loading) {
    return <div className="flex justify-center items-center min-h-screen">Loading dashboard...</div>;
  }

  const quickActions = [
    {
      title: 'Analyze Resume',
      description: 'Get AI feedback on your resume',
      icon: FileText,
      link: '/resume-analysis',
      color: 'bg-blue-500'
    },
    {
      title: 'Find Jobs',
      description: 'Search for perfect job matches',
      icon: Search,
      link: '/jobs',
      color: 'bg-green-500'
    },
    {
      title: 'Career Counseling',
      description: 'Get personalized career advice',
      icon: TrendingUp,
      link: '/career-counseling',
      color: 'bg-purple-500'
    },
    {
      title: 'Track Applications',
      description: 'Monitor your job applications',
      icon: Briefcase,
      link: '/applications',
      color: 'bg-orange-500'
    }
  ];

  const recentActivity = activity;

  return (
    <motion.div
      initial="initial"
      animate="in"
      exit="out"
      variants={pageVariants}
      transition={pageTransition}
      className="min-h-screen bg-gray-50 py-8"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          {/* Welcome Section */}
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">
              Welcome back, {user?.full_name || user?.username}!
            </h1>
            <p className="text-gray-600 mt-2">
              Here's what's happening with your career journey today.
            </p>
          </div>

          {/* Stats Cards */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <Briefcase className="h-8 w-8 text-blue-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">Applications</p>
                  <p className="text-2xl font-semibold text-gray-900">{applications.length}</p>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <CheckCircle className="h-8 w-8 text-green-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">Interviews</p>
                  <p className="text-2xl font-semibold text-gray-900">{interviewCount}</p>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <TrendingUp className="h-8 w-8 text-purple-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">Profile Views</p>
                  <p className="text-2xl font-semibold text-gray-900">{profileViews}</p>
                </div>
              </div>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <FileText className="h-8 w-8 text-orange-600" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">Resume Score</p>
                  <p className="text-2xl font-semibold text-gray-900">{resumeScore !== null ? `${resumeScore}%` : '—'}</p>
                </div>
              </div>
            </div>
          </div>

          {/* Quick Actions */}
          <div className="mb-8">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              {quickActions.map((action, index) => (
                <motion.div
                  key={index}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: index * 0.1 }}
                  whileHover={{ y: -5, boxShadow: "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)" }}
                >
                  <Link
                    to={action.link}
                    className="block bg-white rounded-lg shadow p-6 h-full"
                  >
                    <div className={`${action.color} rounded-lg p-3 w-fit mb-4`}>
                      <action.icon className="h-6 w-6 text-white" />
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">
                      {action.title}
                    </h3>
                    <p className="text-gray-600 text-sm">{action.description}</p>
                  </Link>
                </motion.div>
              ))}
            </div>
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg shadow">
            <div className="p-6 border-b border-gray-200">
              <h2 className="text-xl font-semibold text-gray-900">Recent Activity</h2>
            </div>
            <div className="p-6">
              <div className="space-y-4">
                {recentActivity.length === 0 && <div className="text-sm text-gray-500">No recent activity yet.</div>}
                {recentActivity.map((activity, index) => (
                  <div key={index} className="flex items-center space-x-3">
                    <div className="flex-shrink-0">
                      {activity.status === 'completed' ? (
                        <CheckCircle className="h-5 w-5 text-green-500" />
                      ) : (
                        <Clock className="h-5 w-5 text-yellow-500" />
                      )}
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-900">
                        {activity.action}
                      </p>
                      <p className="text-xs text-gray-500">{activity.time}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
      </div>
    </motion.div>
  );
};

export default Dashboard;
