import React, { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Plus, Users, Briefcase, TrendingUp, Eye, Star, Download, RefreshCw } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';
import { useToast } from '../contexts/ToastContext';
import {
  getEmployerDashboard,
  getEmployerJobs,
  getCandidates,
  updateCandidateStatus,
  createJob,
  getJobApplications,
  updateJob,
  deleteJob
} from '../services/api';

const pageVariants = { initial: { opacity: 0, y: 20 }, in: { opacity: 1, y: 0 }, out: { opacity: 0, y: -20 } };
const pageTransition = { type: 'tween', ease: 'anticipate', duration: 0.6 };

const EmployerDashboard = () => {
  const [activeTab, setActiveTab] = useState('overview');
  const [candidates, setCandidates] = useState([]);
  const [jobs, setJobs] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [showJobForm, setShowJobForm] = useState(false);
  const [creatingJob, setCreatingJob] = useState(false);
  const [newJob, setNewJob] = useState({ title: '', description: '', requirements: '', responsibilities: '', location: '', job_type: 'full-time', experience_level: 'entry' });
  const [editingJobId, setEditingJobId] = useState(null);
  const [jobEditDraft, setJobEditDraft] = useState({ title: '', location: '', job_type: 'full-time', experience_level: 'entry', description: '', requirements: '', responsibilities: '' });
  const { user } = useAuth();
  const toast = useToast();

  const loadAll = useCallback(async () => {
    setLoading(true);
    try {
      const [dashboard, jobsData, candidatesData] = await Promise.all([
        getEmployerDashboard(),
        getEmployerJobs(),
        getCandidates()
      ]);
      setStats(dashboard);
      setJobs(jobsData);
      setCandidates(candidatesData.map(c => ({
        ...c,
        aiScore: c.ai_match_score || c.aiScore || 0,
        status: c.status ? c.status.charAt(0).toUpperCase() + c.status.slice(1) : 'Pending'
      })));
    } catch (e) {
      console.warn('Employer data load failed', e);
      toast.push('Failed to load employer data', { type: 'error' });
    } finally {
      setLoading(false);
    }
  }, [toast]);

  useEffect(() => { loadAll(); }, [loadAll]);

  const getScoreColor = (score) => (score >= 90 ? 'text-green-600' : score >= 80 ? 'text-blue-600' : score >= 70 ? 'text-yellow-600' : 'text-red-600');
  const getStatusColor = (status) => ({
    Pending: 'bg-blue-100 text-blue-800',
    Reviewed: 'bg-yellow-100 text-yellow-800',
    Interview: 'bg-purple-100 text-purple-800',
    Accepted: 'bg-green-100 text-green-800',
    Rejected: 'bg-red-100 text-red-800'
  }[status] || 'bg-gray-100 text-gray-800');

  if (!user) return <div className="flex justify-center items-center min-h-screen">Loading...</div>;
  if (loading) return <div className="flex justify-center items-center min-h-screen">Loading employer data...</div>;

  const OverviewTab = () => (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0"><Briefcase className="h-8 w-8 text-blue-600" /></div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Active Jobs</p>
              <p className="text-2xl font-semibold text-gray-900">{stats ? stats.active_jobs : jobs.filter(j => j.is_active).length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0"><Users className="h-8 w-8 text-green-600" /></div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Total Applicants</p>
              <p className="text-2xl font-semibold text-gray-900">{stats ? stats.total_applicants : candidates.length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0"><TrendingUp className="h-8 w-8 text-purple-600" /></div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Pending Reviews</p>
              <p className="text-2xl font-semibold text-gray-900">{stats ? stats.pending_reviews : candidates.filter(c => c.status === 'Pending').length}</p>
            </div>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center">
            <div className="flex-shrink-0"><Star className="h-8 w-8 text-yellow-600" /></div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-500">Top Matches (&gt;= 90%)</p>
              <p className="text-2xl font-semibold text-gray-900">{candidates.filter(c => c.aiScore >= 90).length}</p>
            </div>
          </div>
        </div>
      </div>
      <div className="bg-white rounded-lg shadow">
        <div className="p-6 border-b border-gray-200"><h3 className="text-lg font-semibold text-gray-900">Recent Applications</h3></div>
        <div className="p-6">
          <div className="space-y-4">
            {candidates.slice(0, 5).map(candidate => (
              <div key={candidate.application_id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center space-x-4">
                  <div className="flex-shrink-0"><div className="h-10 w-10 bg-blue-100 rounded-full flex items-center justify-center"><span className="text-blue-600 font-medium">{candidate.full_name?.split(' ').map(n => n[0]).join('')}</span></div></div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{candidate.full_name}</p>
                    <p className="text-sm text-gray-500">{candidate.job_title}</p>
                  </div>
                </div>
                <div className="flex items-center space-x-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getScoreColor(candidate.aiScore)}`}>{candidate.aiScore}% match</span>
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(candidate.status)}`}>{candidate.status}</span>
                  <button className="text-blue-600 hover:text-blue-800 text-sm font-medium" onClick={() => setActiveTab('candidates')}>View</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );

  const CandidatesTab = () => (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <div className="p-6 border-b border-gray-200">
        <div className="flex justify-between items-center">
          <h3 className="text-lg font-semibold text-gray-900">All Candidates</h3>
          <div className="flex space-x-2">
            <select className="px-3 py-2 border border-gray-300 rounded-md text-sm"><option>All Positions</option></select>
            <select className="px-3 py-2 border border-gray-300 rounded-md text-sm">
              <option>All Status</option>
              <option>Pending</option>
              <option>Reviewed</option>
              <option>Interview</option>
              <option>Accepted</option>
              <option>Rejected</option>
            </select>
          </div>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Candidate</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Position</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">AI Score</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Applied</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {candidates.map(candidate => (
              <tr key={candidate.application_id} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div className="flex-shrink-0"><div className="h-8 w-8 bg-blue-100 rounded-full flex items-center justify-center"><span className="text-blue-600 font-medium text-sm">{candidate.full_name?.split(' ').map(n => n[0]).join('')}</span></div></div>
                    <div className="ml-4">
                      <div className="text-sm font-medium text-gray-900">{candidate.full_name}</div>
                      <div className="text-sm text-gray-500">{candidate.email}</div>
                    </div>
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">{candidate.job_title}</td>
                <td className="px-6 py-4 whitespace-nowrap"><span className={`text-sm font-medium ${getScoreColor(candidate.aiScore)}`}>{candidate.aiScore}%</span></td>
                <td className="px-6 py-4 whitespace-nowrap"><span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(candidate.status)}`}>{candidate.status}</span></td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">{candidate.applied_at ? new Date(candidate.applied_at).toLocaleDateString() : ''}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium space-x-2">
                  <button className="text-blue-600 hover:text-blue-900" onClick={async () => {
                    try {
                      await updateCandidateStatus(candidate.application_id, 'reviewed');
                      toast.push('Marked reviewed', { type: 'success' });
                      loadAll();
                    } catch (e) {
                      console.warn('Review update failed', e);
                      toast.push('Update failed', { type: 'error' });
                    }
                  }}><Eye className="h-4 w-4" /></button>
                  <button className="text-green-600 hover:text-green-900" onClick={async () => {
                    try {
                      await updateCandidateStatus(candidate.application_id, 'interview');
                      toast.push('Set to interview', { type: 'success' });
                      loadAll();
                    } catch (e) {
                      console.warn('Interview update failed', e);
                      toast.push('Update failed', { type: 'error' });
                    }
                  }}><Download className="h-4 w-4" /></button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );

  const JobsTab = () => (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold text-gray-900">Job Postings</h3>
        <div className="flex gap-2">
          <button onClick={() => loadAll()} className="p-2 border rounded hover:bg-gray-50" title="Refresh"><RefreshCw className="h-4 w-4" /></button>
          <button onClick={() => setShowJobForm(true)} className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors flex items-center"><Plus className="h-4 w-4 mr-2" />Post New Job</button>
        </div>
      </div>
      {showJobForm && (
        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          <h4 className="font-semibold text-gray-900">Create Job</h4>
          <div className="grid gap-4 md:grid-cols-2">
            <input className="border rounded px-3 py-2" placeholder="Title" value={newJob.title} onChange={e => setNewJob({ ...newJob, title: e.target.value })} />
            <input className="border rounded px-3 py-2" placeholder="Location" value={newJob.location} onChange={e => setNewJob({ ...newJob, location: e.target.value })} />
            <select className="border rounded px-3 py-2" value={newJob.job_type} onChange={e => setNewJob({ ...newJob, job_type: e.target.value })}>
              <option value="full-time">Full-time</option>
              <option value="part-time">Part-time</option>
              <option value="remote">Remote</option>
              <option value="contract">Contract</option>
            </select>
            <select className="border rounded px-3 py-2" value={newJob.experience_level} onChange={e => setNewJob({ ...newJob, experience_level: e.target.value })}>
              <option value="entry">Entry</option>
              <option value="mid">Mid</option>
              <option value="senior">Senior</option>
              <option value="executive">Executive</option>
            </select>
          </div>
          <textarea className="border rounded w-full px-3 py-2" rows={3} placeholder="Description" value={newJob.description} onChange={e => setNewJob({ ...newJob, description: e.target.value })} />
          <textarea className="border rounded w-full px-3 py-2" rows={3} placeholder="Requirements" value={newJob.requirements} onChange={e => setNewJob({ ...newJob, requirements: e.target.value })} />
          <textarea className="border rounded w-full px-3 py-2" rows={3} placeholder="Responsibilities" value={newJob.responsibilities} onChange={e => setNewJob({ ...newJob, responsibilities: e.target.value })} />
          <div className="flex gap-2">
            <button
              disabled={creatingJob}
              onClick={async () => {
                setCreatingJob(true);
                try {
                  await createJob(newJob);
                  toast.push('Job created', { type: 'success' });
                  setShowJobForm(false);
                  setNewJob({ title: '', description: '', requirements: '', responsibilities: '', location: '', job_type: 'full-time', experience_level: 'entry' });
                  loadAll();
                } catch (e) {
                  console.warn('Job creation failed', e);
                  toast.push('Failed to create job', { type: 'error' });
                } finally {
                  setCreatingJob(false);
                }
              }}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded disabled:opacity-60"
            >{creatingJob ? 'Creating...' : 'Create'}</button>
            <button onClick={() => setShowJobForm(false)} className="px-4 py-2 border rounded">Cancel</button>
          </div>
        </div>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {jobs.length === 0 && <p className="text-sm text-gray-500 col-span-full">No job postings yet.</p>}
        {jobs.map(job => (
          <motion.div key={job.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }} className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-start mb-4">
              <h4 className="text-lg font-semibold text-gray-900">{job.title}</h4>
              <span className={`px-2 py-1 rounded-full text-xs font-medium ${job.is_active ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'}`}>{job.is_active ? 'Active' : 'Inactive'}</span>
            </div>
            <p className="text-gray-600 mb-2">{job.location}</p>
            <p className="text-sm text-gray-500 mb-2">Created: {job.created_at ? new Date(job.created_at).toLocaleDateString() : ''}</p>
            <p className="text-xs text-gray-400 mb-4">Views: {job.views_count ?? 0}</p>
            {editingJobId === job.id && (
              <div className="space-y-2 mb-4">
                <input className="border rounded px-2 py-1 w-full text-sm" value={jobEditDraft.title} onChange={e => setJobEditDraft({ ...jobEditDraft, title: e.target.value })} />
                <input className="border rounded px-2 py-1 w-full text-sm" value={jobEditDraft.location} onChange={e => setJobEditDraft({ ...jobEditDraft, location: e.target.value })} />
                <textarea className="border rounded px-2 py-1 w-full text-sm" rows={3} value={jobEditDraft.description} onChange={e => setJobEditDraft({ ...jobEditDraft, description: e.target.value })} />
                <div className="flex gap-2">
                  <button className="bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded text-sm" onClick={async () => {
                    try {
                      await updateJob(job.id, { title: jobEditDraft.title, location: jobEditDraft.location, description: jobEditDraft.description });
                      await loadAll();
                      setEditingJobId(null);
                    } catch (e) {
                      console.warn('Update job failed', e);
                      toast.push('Update failed', { type: 'error' });
                    }
                  }}>Save</button>
                  <button className="px-3 py-1 border rounded text-sm" onClick={() => setEditingJobId(null)}>Cancel</button>
                </div>
              </div>
            )}
            <div className="flex justify-between items-center mb-4">
              <div>
                <p className="text-2xl font-bold text-blue-600">{job.applications_count}</p>
                <p className="text-sm text-gray-500">Applicants</p>
              </div>
              <div className="text-right"><p className="text-sm text-gray-500 capitalize">{job.job_type}</p></div>
            </div>
            <div className="flex space-x-2 flex-wrap">
              <button className="flex-1 bg-blue-600 hover:bg-blue-700 text-white px-3 py-2 rounded text-sm transition-colors" onClick={async () => {
                try {
                  const list = await getJobApplications(job.id);
                  setCandidates(list.map(c => ({ ...c, aiScore: c.ai_match_score || 0, status: c.status.charAt(0).toUpperCase() + c.status.slice(1) })));
                  setActiveTab('candidates');
                } catch (e) {
                  console.warn('Load applications failed', e);
                  toast.push('Failed to load applications', { type: 'error' });
                }
              }}>View Applications</button>
              <button className="flex-1 border border-gray-300 text-gray-700 hover:bg-gray-50 px-3 py-2 rounded text-sm" onClick={() => {
                setEditingJobId(job.id);
                setJobEditDraft({ title: job.title, location: job.location, description: job.description || '', requirements: job.requirements || '', responsibilities: job.responsibilities || '', job_type: job.job_type, experience_level: job.experience_level });
              }}>Edit</button>
              <button className="flex-1 border border-red-300 text-red-600 hover:bg-red-50 px-3 py-2 rounded text-sm" onClick={async () => {
                if (!window.confirm('Delete this job?')) return;
                try {
                  await deleteJob(job.id);
                  loadAll();
                } catch (e) {
                  console.warn('Delete job failed', e);
                  toast.push('Failed to delete', { type: 'error' });
                }
              }}>Delete</button>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );

  return (
    <motion.div initial="initial" animate="in" exit="out" variants={pageVariants} transition={pageTransition} className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Employer Dashboard</h1>
          <p className="text-gray-600">Manage your job postings and find the perfect candidates with AI-powered screening</p>
        </div>
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            {[
              { id: 'overview', label: 'Overview' },
              { id: 'candidates', label: 'Candidates' },
              { id: 'jobs', label: 'Job Postings' }
            ].map(tab => (
              <button key={tab.id} onClick={() => setActiveTab(tab.id)} className={`py-2 px-1 border-b-2 font-medium text-sm ${activeTab === tab.id ? 'border-blue-500 text-blue-600' : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'}`}>{tab.label}</button>
            ))}
          </nav>
        </div>
        {activeTab === 'overview' && <OverviewTab />}
        {activeTab === 'candidates' && <CandidatesTab />}
        {activeTab === 'jobs' && <JobsTab />}
      </div>
    </motion.div>
  );
};

export default EmployerDashboard;
