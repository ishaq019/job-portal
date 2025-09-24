import React, { useState, useEffect } from 'react';
import { getJobs, applyToJob, getMyApplications, getResumes, getJobMatchScores } from '../services/api';
import { useToast } from '../contexts/ToastContext';
import { motion } from 'framer-motion';
import { Search, MapPin, Bookmark, Heart } from 'lucide-react';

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

const JobSearch = () => {
  const [jobs, setJobs] = useState([]);
  const [appliedIds, setAppliedIds] = useState(new Set());
  const [filteredJobs, setFilteredJobs] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [location, setLocation] = useState('');
  const [selectedType, setSelectedType] = useState('all');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [activeJob, setActiveJob] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [matchScores, setMatchScores] = useState({});
  const toast = useToast();
  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      setError('');
      try {
        const [jobsData, appsData, resumesData] = await Promise.all([
          getJobs(),
          getMyApplications().catch(() => []),
          getResumes().catch(() => [])
        ]);
        setJobs(jobsData);
        setFilteredJobs(jobsData);
        setAppliedIds(new Set(appsData.map(a => a.job_id)));
        setResumes(resumesData);
        const primary = resumesData.find(r => r.is_primary) || resumesData[0];
        if (primary) {
          try {
            const scoresResp = await getJobMatchScores(primary.id);
            const map = {};
            scoresResp.results.forEach(r => { map[r.job_id] = r.match_score; });
            setMatchScores(map);
          } catch { /* silent */ }
        }
      } catch (err) {
        setError('Failed to fetch jobs.');
        toast.push('Failed to load jobs', { type: 'error' });
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  useEffect(() => {
    const filtered = jobs.filter(job =>
      job.title.toLowerCase().includes(searchTerm.toLowerCase()) &&
      job.location.toLowerCase().includes(location.toLowerCase()) &&
      (selectedType === 'all' || job.job_type === selectedType)
    );
    setFilteredJobs(filtered);
  }, [searchTerm, location, selectedType, jobs]);

  const getMatchColor = (match) => {
    if (match >= 90) return 'text-green-600 bg-green-100';
    if (match >= 80) return 'text-blue-600 bg-blue-100';
    if (match >= 70) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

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
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Find Your Perfect Job
          </h1>
          <p className="text-gray-600 max-w-2xl mx-auto">
            Discover opportunities that match your skills and career goals with our AI-powered job matching
          </p>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="relative">
              <Search className="h-5 w-5 text-gray-400 absolute left-3 top-3" />
              <input
                type="text"
                placeholder="Job title or company"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <div className="relative">
              <MapPin className="h-5 w-5 text-gray-400 absolute left-3 top-3" />
              <input
                type="text"
                placeholder="Location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
            <select
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            >
              <option value="all">All Types</option>
              <option value="full-time">Full-time</option>
              <option value="part-time">Part-time</option>
              <option value="remote">Remote</option>
              <option value="contract">Contract</option>
            </select>
            <button
              onClick={() => {
                const filtered = jobs.filter(job =>
                  job.title.toLowerCase().includes(searchTerm.toLowerCase()) &&
                  job.location.toLowerCase().includes(location.toLowerCase()) &&
                  (selectedType === 'all' || job.job_type === selectedType)
                );
                setFilteredJobs(filtered);
              }}
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition-colors"
            >
              Search Jobs
            </button>
          </div>
        </div>

        <div className="flex justify-between items-center mb-6">
          <p className="text-gray-600">
            Showing {filteredJobs.length} of {jobs.length} jobs
          </p>
          <select className="px-4 py-2 border border-gray-300 rounded-lg">
            <option>Sort by relevance</option>
            <option>Sort by date</option>
            <option>Sort by salary</option>
          </select>
        </div>

        {loading && (
          <div className="space-y-6 animate-pulse">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="bg-white rounded-xl shadow p-6 border border-gray-100">
                <div className="h-5 bg-gray-200 rounded w-1/3 mb-4" />
                <div className="h-3 bg-gray-200 rounded w-full mb-2" />
                <div className="h-3 bg-gray-200 rounded w-5/6 mb-6" />
                <div className="flex gap-2">
                  <div className="h-8 bg-gray-200 rounded w-24" />
                  <div className="h-8 bg-gray-200 rounded w-24" />
                </div>
              </div>
            ))}
          </div>
        )}
  <div className={`space-y-6 ${loading ? 'opacity-50 pointer-events-none' : ''}`}>
          {filteredJobs.map((job, index) => (
            <motion.div
              key={job.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: index * 0.05 }}
              className="bg-white rounded-xl shadow-elevated hover:shadow-xl transition-all p-6 border border-gray-100 group"
            >
              <div className="flex justify-between items-start mb-4">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-xl font-semibold text-gray-900 flex items-center gap-2">
                      {job.title}
                      {matchScores[job.id] !== undefined && (
                        <span className={`px-2 py-0.5 rounded text-xs font-medium ${getMatchColor(matchScores[job.id])}`}>
                          {matchScores[job.id]}%
                        </span>
                      )}
                    </h3>
                    {job.skills_required && job.skills_required.length > 0 && (
                      <span className="badge">Skills: {job.skills_required.length}</span>
                    )}
                    <button className="p-2 text-gray-400 hover:text-red-500 transition-colors">
                      <Heart className="h-5 w-5" />
                    </button>
                    <button className="p-2 text-gray-400 hover:text-blue-500 transition-colors">
                      <Bookmark className="h-5 w-5" />
                    </button>
                  </div>
                </div>
              </div>
              <p className="text-gray-600 mb-4 line-clamp-2">{job.description}</p>
              
              <div className="flex justify-between items-center">
                <div className="flex space-x-2">
                  <button
                    disabled={appliedIds.has(job.id)}
                    onClick={() => { setActiveJob(job); setShowModal(true); setSelectedResume(resumes[0]?.id || null); }}
                    className={`px-4 py-2 rounded-lg text-sm transition-colors ${appliedIds.has(job.id) ? 'bg-gray-400 cursor-not-allowed text-white' : 'bg-blue-600 hover:bg-blue-700 text-white'}`}
                  >
                    {appliedIds.has(job.id) ? 'Applied' : 'Apply'}
                  </button>
                  <button onClick={() => { setActiveJob(job); setShowModal(true); }} className="border border-gray-300 text-gray-700 hover:bg-gray-50 px-4 py-2 rounded-lg text-sm transition-colors">
                    View Details
                  </button>
                </div>
                <p className="text-sm text-gray-500 capitalize">{job.job_type} • {job.experience_level}</p>
              </div>
            </motion.div>
          ))}
        </div>

        {filteredJobs.length === 0 && (
          <div className="text-center py-12">
            <p className="text-gray-500 text-lg">No jobs found matching your criteria.</p>
            <p className="text-gray-400 mt-2">Try adjusting your search filters.</p>
          </div>
        )}
      </div>
      {showModal && activeJob && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6 relative">
            <button onClick={() => { setShowModal(false); setActiveJob(null); }} className="absolute top-3 right-3 text-gray-400 hover:text-gray-600">✕</button>
            <h2 className="text-2xl font-bold mb-2">{activeJob.title}</h2>
            <p className="text-sm text-gray-500 mb-4">Location: {activeJob.location} • Type: {activeJob.job_type}</p>
            <div className="space-y-4 mb-6">
              <div>
                <h3 className="font-semibold mb-1">Description</h3>
                <p className="text-gray-700 whitespace-pre-line">{activeJob.description}</p>
              </div>
              {activeJob.requirements && (
                <div>
                  <h3 className="font-semibold mb-1">Requirements</h3>
                  <p className="text-gray-700 whitespace-pre-line">{activeJob.requirements}</p>
                </div>
              )}
            </div>
            <div className="border-t pt-4">
              <h3 className="font-semibold mb-2">Apply with a Resume</h3>
              {resumes.length === 0 ? (
                <p className="text-sm text-red-500">No resumes found. Please upload a resume in your Profile or Resume Analysis page before applying.</p>
              ) : (
                <select
                  value={selectedResume || ''}
                  onChange={async (e) => {
                    const val = e.target.value ? parseInt(e.target.value) : null;
                    setSelectedResume(val);
                    if (val) {
                      try {
                        const scoresResp = await getJobMatchScores(val);
                        const map = {};
                        scoresResp.results.forEach(r => { map[r.job_id] = r.match_score; });
                        setMatchScores(map);
                        toast.push('Updated match scores for selected resume', { type: 'info', duration: 2500 });
                      } catch {
                        toast.push('Failed to update match scores', { type: 'error' });
                      }
                    }
                  }}
                  className="w-full border rounded px-3 py-2 mb-4"
                >
                  {resumes.map(r => <option key={r.id} value={r.id}>{r.filename}</option>)}
                </select>
              )}
              <button
                disabled={submitting || appliedIds.has(activeJob.id) || resumes.length === 0}
                onClick={async () => {
                  if (!selectedResume) return;
                  setSubmitting(true);
                  try {
                    await applyToJob({ job_id: activeJob.id, cover_letter: '', resume_id: selectedResume });
                    setAppliedIds(new Set([...appliedIds, activeJob.id]));
                    setShowModal(false);
                    toast.push('Application submitted', { type: 'success' });
                  } catch (e) {
                    toast.push('Failed to submit application', { type: 'error' });
                  } finally {
                    setSubmitting(false);
                  }
                }}
                className={`w-full py-2 rounded-lg text-sm font-medium ${appliedIds.has(activeJob.id) ? 'bg-gray-400 text-white' : 'bg-blue-600 hover:bg-blue-700 text-white'} disabled:opacity-60`}
              >
                {appliedIds.has(activeJob.id) ? 'Already Applied' : submitting ? 'Submitting...' : 'Submit Application'}
              </button>
            </div>
          </div>
        </div>
      )}
    </motion.div>
  );
};

export default JobSearch;
