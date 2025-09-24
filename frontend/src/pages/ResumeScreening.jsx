import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Search, Filter, Users, TrendingUp, Award, AlertCircle, 
  FileText, Star, Clock, CheckCircle, XCircle, Eye,
  BarChart3, PieChart, Target, Zap
} from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

const ResumeScreening = () => {
  const { token, user } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [selectedJob, setSelectedJob] = useState(null);
  const [screeningResults, setScreeningResults] = useState(null);
  const [isScreening, setIsScreening] = useState(false);
  const [analytics, setAnalytics] = useState(null);
  const [clusters, setClusters] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user?.user_type === 'employer') {
      fetchEmployerJobs();
    }
  }, [user, token]);

  const fetchEmployerJobs = async () => {
    try {
      const response = await fetch('/api/employers/jobs', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      setJobs(data);
      if (data.length > 0) {
        setSelectedJob(data[0]);
        fetchAnalytics(data[0].id);
      }
    } catch (error) {
      console.error('Failed to fetch jobs:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalytics = async (jobId) => {
    try {
      const response = await fetch(`/api/screening/screening-analytics/${jobId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      setAnalytics(data);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    }
  };

  const screenCandidates = async () => {
    if (!selectedJob) return;

    setIsScreening(true);
    try {
      const response = await fetch('/api/screening/screen-candidates', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          job_id: selectedJob.id,
          max_candidates: 50
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      setScreeningResults(data);
    } catch (error) {
      console.error('Screening failed:', error);
      alert('Screening failed: ' + error.message);
    } finally {
      setIsScreening(false);
    }
  };

  const clusterCandidates = async () => {
    if (!selectedJob) return;

    try {
      const response = await fetch('/api/screening/cluster-candidates', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ job_id: selectedJob.id })
      });

      const data = await response.json();
      setClusters(data);
    } catch (error) {
      console.error('Clustering failed:', error);
    }
  };

  const getRecommendationColor = (recommendation) => {
    switch (recommendation) {
      case 'HIGHLY_RECOMMENDED': return 'text-green-700 bg-green-100';
      case 'RECOMMENDED': return 'text-blue-700 bg-blue-100';
      case 'CONSIDER': return 'text-yellow-700 bg-yellow-100';
      case 'NOT_RECOMMENDED': return 'text-red-700 bg-red-100';
      default: return 'text-gray-700 bg-gray-100';
    }
  };

  const getRecommendationIcon = (recommendation) => {
    switch (recommendation) {
      case 'HIGHLY_RECOMMENDED': return <Star className="h-4 w-4" />;
      case 'RECOMMENDED': return <CheckCircle className="h-4 w-4" />;
      case 'CONSIDER': return <Clock className="h-4 w-4" />;
      case 'NOT_RECOMMENDED': return <XCircle className="h-4 w-4" />;
      default: return <AlertCircle className="h-4 w-4" />;
    }
  };

  if (user?.user_type !== 'employer') {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Access Denied</h2>
          <p className="text-gray-600">This feature is only available for employers.</p>
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading screening dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">AI Resume Screening</h1>
          <p className="text-gray-600">Use BERT-powered AI to intelligently screen and rank candidates</p>
        </div>

        {/* Job Selection */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 mb-8">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Select Job Position</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {jobs.map((job) => (
              <button
                key={job.id}
                onClick={() => {
                  setSelectedJob(job);
                  setScreeningResults(null);
                  setClusters(null);
                  fetchAnalytics(job.id);
                }}
                className={`p-4 rounded-lg border text-left transition-colors ${
                  selectedJob?.id === job.id
                    ? 'border-blue-500 bg-blue-50 text-blue-900'
                    : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                }`}
              >
                <h3 className="font-semibold truncate">{job.title}</h3>
                <p className="text-sm text-gray-600 mt-1">{job.location}</p>
                <p className="text-sm text-gray-500 mt-2">{job.applications_count} applications</p>
              </button>
            ))}
          </div>
        </div>

        {selectedJob && (
          <>
            {/* Analytics Dashboard */}
            {analytics && (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-600">Total Applications</p>
                      <p className="text-2xl font-bold text-gray-900">{analytics.total_applications}</p>
                    </div>
                    <Users className="h-8 w-8 text-blue-600" />
                  </div>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-600">Highly Recommended</p>
                      <p className="text-2xl font-bold text-green-600">{analytics.screening_metrics?.highly_recommended || 0}</p>
                    </div>
                    <Star className="h-8 w-8 text-green-600" />
                  </div>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-600">Recommended</p>
                      <p className="text-2xl font-bold text-blue-600">{analytics.screening_metrics?.recommended || 0}</p>
                    </div>
                    <CheckCircle className="h-8 w-8 text-blue-600" />
                  </div>
                </div>

                <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm font-medium text-gray-600">Consider</p>
                      <p className="text-2xl font-bold text-yellow-600">{analytics.screening_metrics?.consider || 0}</p>
                    </div>
                    <Clock className="h-8 w-8 text-yellow-600" />
                  </div>
                </div>
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex flex-wrap gap-4 mb-8">
              <button
                onClick={screenCandidates}
                disabled={isScreening}
                className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
              >
                <Zap className="h-5 w-5" />
                {isScreening ? 'Screening...' : 'Run AI Screening'}
              </button>

              <button
                onClick={clusterCandidates}
                className="flex items-center gap-2 px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              >
                <Target className="h-5 w-5" />
                Cluster Candidates
              </button>

              {screeningResults && (
                <button className="flex items-center gap-2 px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors">
                  <FileText className="h-5 w-5" />
                  Export Results
                </button>
              )}
            </div>

            {/* Screening Results */}
            <AnimatePresence>
              {screeningResults && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="bg-white rounded-xl shadow-sm border border-gray-200 mb-8"
                >
                  <div className="p-6 border-b border-gray-200">
                    <div className="flex items-center justify-between">
                      <h2 className="text-xl font-semibold text-gray-900">Screening Results</h2>
                      <div className="flex items-center gap-4 text-sm text-gray-600">
                        <span>Total Candidates: {screeningResults.total_candidates}</span>
                        <span>Average Score: {screeningResults.screening_summary?.average_score || 'N/A'}</span>
                      </div>
                    </div>
                  </div>

                  <div className="p-6">
                    <div className="space-y-4">
                      {screeningResults.screened_candidates?.slice(0, 10).map((candidate, index) => (
                        <div key={candidate.id || index} className="border border-gray-200 rounded-lg p-4">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <div className="flex items-center gap-3 mb-2">
                                <h3 className="font-semibold text-gray-900">
                                  {candidate.filename || `Candidate ${index + 1}`}
                                </h3>
                                <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${getRecommendationColor(candidate.recommendation)}`}>
                                  {getRecommendationIcon(candidate.recommendation)}
                                  {candidate.recommendation?.replace('_', ' ')}
                                </span>
                              </div>

                              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-3">
                                <div>
                                  <p className="text-xs text-gray-500">Overall Score</p>
                                  <p className="font-semibold text-lg">{Math.round(candidate.overall_score || 0)}%</p>
                                </div>
                                {candidate.component_scores && (
                                  <>
                                    <div>
                                      <p className="text-xs text-gray-500">Skills</p>
                                      <p className="font-semibold">{Math.round(candidate.component_scores.skills_score || 0)}%</p>
                                    </div>
                                    <div>
                                      <p className="text-xs text-gray-500">Experience</p>
                                      <p className="font-semibold">{Math.round(candidate.component_scores.experience_score || 0)}%</p>
                                    </div>
                                    <div>
                                      <p className="text-xs text-gray-500">Education</p>
                                      <p className="font-semibold">{Math.round(candidate.component_scores.education_score || 0)}%</p>
                                    </div>
                                  </>
                                )}
                              </div>

                              {candidate.insights && (
                                <div className="space-y-2">
                                  {candidate.insights.strengths && candidate.insights.strengths.length > 0 && (
                                    <div>
                                      <p className="text-xs font-medium text-green-700 mb-1">Strengths:</p>
                                      <div className="flex flex-wrap gap-1">
                                        {candidate.insights.strengths.slice(0, 3).map((strength, i) => (
                                          <span key={i} className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">
                                            {strength}
                                          </span>
                                        ))}
                                      </div>
                                    </div>
                                  )}

                                  {candidate.insights.concerns && candidate.insights.concerns.length > 0 && (
                                    <div>
                                      <p className="text-xs font-medium text-red-700 mb-1">Concerns:</p>
                                      <div className="flex flex-wrap gap-1">
                                        {candidate.insights.concerns.slice(0, 2).map((concern, i) => (
                                          <span key={i} className="text-xs bg-red-100 text-red-700 px-2 py-1 rounded">
                                            {concern}
                                          </span>
                                        ))}
                                      </div>
                                    </div>
                                  )}
                                </div>
                              )}
                            </div>

                            <div className="flex gap-2 ml-4">
                              <button className="p-2 text-gray-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors">
                                <Eye className="h-4 w-4" />
                              </button>
                              <button className="p-2 text-gray-600 hover:text-green-600 hover:bg-green-50 rounded-lg transition-colors">
                                <CheckCircle className="h-4 w-4" />
                              </button>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Clustering Results */}
            <AnimatePresence>
              {clusters && clusters.clusters && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  className="bg-white rounded-xl shadow-sm border border-gray-200"
                >
                  <div className="p-6 border-b border-gray-200">
                    <h2 className="text-xl font-semibold text-gray-900">Candidate Clusters</h2>
                    <p className="text-gray-600 mt-1">Candidates grouped by similar profiles and qualifications</p>
                  </div>

                  <div className="p-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                      {clusters.clusters.map((cluster, index) => (
                        <div key={cluster.label} className="border border-gray-200 rounded-lg p-4">
                          <div className="flex items-center gap-2 mb-3">
                            <div className={`w-3 h-3 rounded-full bg-${['blue', 'green', 'purple'][index] || 'gray'}-500`}></div>
                            <h3 className="font-semibold text-gray-900">Cluster {cluster.label + 1}</h3>
                          </div>

                          <p className="text-sm text-gray-600 mb-3">{cluster.description?.description}</p>
                          
                          <div className="text-xs text-gray-500 space-y-1">
                            <p>Size: {cluster.description?.size} candidates</p>
                            {cluster.description?.average_scores && (
                              <div>
                                <p>Avg Skills: {Math.round(cluster.description.average_scores.skills_score)}%</p>
                                <p>Avg Experience: {Math.round(cluster.description.average_scores.experience_score)}%</p>
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </>
        )}
      </div>
    </div>
  );
};

export default ResumeScreening;
