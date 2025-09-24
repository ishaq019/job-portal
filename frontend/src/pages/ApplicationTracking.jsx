import React, { useState, useEffect } from 'react';
import { getApplications, updateApplication, deleteApplication } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { motion } from 'framer-motion';
// Removed faker dependency; relying on real application data from API
import { Clock, CheckCircle, XCircle, Calendar, MapPin, DollarSign, Eye } from 'lucide-react';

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

const ApplicationTracking = () => {
  const [applications, setApplications] = useState([]);
  const [filter, setFilter] = useState('all');
  const [updatingId, setUpdatingId] = useState(null);
  const [showDetail, setShowDetail] = useState(null); // application object
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [editingNotesId, setEditingNotesId] = useState(null);
  const [notesDraft, setNotesDraft] = useState('');
  const [schedulingId, setSchedulingId] = useState(null);
  const [scheduleDate, setScheduleDate] = useState('');
  const { token } = useAuth();

  useEffect(() => {
    const fetchApps = async () => {
      setLoading(true);
      setError('');
      try {
        const data = await getApplications();
        // Normalize backend application objects into UI friendly shape
        const mapped = data.map(a => ({
          id: a.id,
          raw: a,
          status: a.status, // backend enum (pending, reviewed, interview, accepted, rejected)
          statusLabel: a.status.charAt(0).toUpperCase() + a.status.slice(1),
          jobTitle: a.job ? a.job.title : '—',
          company: a.job && a.job.employer ? a.job.employer.company_name || a.job.employer.full_name : '—',
          location: a.job ? a.job.location : '—',
          salary: a.job && (a.job.salary_min || a.job.salary_max) ? `${a.job.salary_min || ''}${a.job.salary_min && a.job.salary_max ? ' - ' : ''}${a.job.salary_max || ''} ${a.job.salary_currency || ''}`.trim() : '—',
          appliedDate: a.applied_at,
          notes: a.notes || '',
          interviewDate: a.interview_date,
          coverLetter: a.cover_letter || ''
        }));
        setApplications(mapped);
      } catch (err) {
        setError('Failed to fetch applications.');
      } finally {
        setLoading(false);
      }
    };
    fetchApps();
  }, [token]);

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending': return <Clock className="h-5 w-5 text-blue-500" />;
      case 'reviewed': return <Eye className="h-5 w-5 text-yellow-500" />;
      case 'interview': return <Calendar className="h-5 w-5 text-purple-500" />;
      case 'accepted': return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'rejected': return <XCircle className="h-5 w-5 text-red-500" />;
      default: return <Clock className="h-5 w-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending': return 'bg-blue-100 text-blue-800';
      case 'reviewed': return 'bg-yellow-100 text-yellow-800';
      case 'interview': return 'bg-purple-100 text-purple-800';
      case 'accepted': return 'bg-green-100 text-green-800';
      case 'rejected': return 'bg-red-100 text-red-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const filteredApplications = filter === 'all' ? applications : applications.filter(app => app.status === filter);

  const statusKeys = ['pending','reviewed','interview','accepted','rejected'];
  const statusCounts = statusKeys.reduce((acc, key) => { acc[key] = applications.filter(a => a.status === key).length; return acc; }, { all: applications.length });

  if (loading) {
    return <div className="flex justify-center items-center min-h-screen">Loading applications...</div>;
  }
  if (error) {
    return <div className="flex justify-center items-center min-h-screen text-red-500">{error}</div>;
  }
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
            <h1 className="text-3xl font-bold text-gray-900 mb-4">Application Tracking</h1>
            <p className="text-gray-600 max-w-2xl mx-auto">Keep track of all your job applications and stay organized throughout your job search</p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-8">
            {['all', ...statusKeys].map(status => (
              <motion.div key={status} whileHover={{ y: -5 }} className={`bg-white rounded-lg shadow p-4 cursor-pointer transition-all ${filter === status ? 'ring-2 ring-blue-500' : 'hover:shadow-md'}`} onClick={() => setFilter(status)}>
                <div className="text-center"><div className="text-2xl font-bold text-gray-900">{status === 'all' ? statusCounts.all : statusCounts[status]}</div><div className="text-sm text-gray-500 capitalize">{status === 'all' ? 'Total' : status}</div></div>
              </motion.div>
            ))}
          </div>
          <div className="space-y-4">
            {filteredApplications.map((application, index) => (
              <motion.div key={application.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: index * 0.05 }} className="bg-white rounded-lg shadow hover:shadow-lg transition-shadow p-6">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between">
                  <div className="flex-1">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="text-xl font-semibold text-gray-900 mb-1">{application.jobTitle}</h3>
                        <p className="text-lg text-blue-600 font-medium mb-2">{application.company}</p>
                        <div className="flex flex-wrap gap-4 text-sm text-gray-600">
                          <div className="flex items-center"><MapPin className="h-4 w-4 mr-1" />{application.location}</div>
                          <div className="flex items-center"><DollarSign className="h-4 w-4 mr-1" />{application.salary}</div>
                          <div className="flex items-center"><Calendar className="h-4 w-4 mr-1" />Applied: {application.appliedDate ? new Date(application.appliedDate).toLocaleDateString() : ''}</div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-3">{getStatusIcon(application.status)}<span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(application.status)}`}>{application.statusLabel}</span>{typeof application.raw?.ai_match_score === 'number' && (<span className="px-2 py-1 rounded text-xs bg-blue-100 text-blue-700 font-medium">AI {Math.round(application.raw.ai_match_score)}%</span>)}</div>
                    </div>
                    {application.status === 'interview' && (<div className="bg-purple-50 border border-purple-200 rounded-lg p-3 mb-4"><div className="flex items-center"><Calendar className="h-4 w-4 text-purple-600 mr-2" /><span className="text-sm text-purple-800">Interview: {application.interviewDate ? new Date(application.interviewDate).toLocaleString() : 'TBD'}</span></div></div>)}
                    {application.status === 'accepted' && (<div className="bg-green-50 border border-green-200 rounded-lg p-3 mb-4"><div className="flex items-center"><CheckCircle className="h-4 w-4 text-green-600 mr-2" /><span className="text-sm text-green-800">Congratulations! Offer accepted.</span></div></div>)}
                    {application.status === 'rejected' && (<div className="bg-red-50 border border-red-200 rounded-lg p-3 mb-4"><div className="flex items-center"><XCircle className="h-4 w-4 text-red-600 mr-2" /><span className="text-sm text-red-800">Application rejected.</span></div></div>)}
                    <p className="text-gray-600 text-sm mb-4">{application.notes || 'No notes yet.'}</p>
                    {editingNotesId === application.id && (
                      <div className="mb-4 space-y-2">
                        <textarea value={notesDraft} onChange={e=>setNotesDraft(e.target.value)} rows={3} className="w-full border rounded px-3 py-2 text-sm" />
                        <div className="flex gap-2">
                          <button className="bg-green-600 hover:bg-green-700 text-white px-3 py-1 rounded text-sm" disabled={updatingId===application.id} onClick={async ()=>{ setUpdatingId(application.id); try { await updateApplication(application.id, { notes: notesDraft }); setApplications(applications.map(a=> a.id===application.id? { ...a, notes: notesDraft }: a)); setEditingNotesId(null);} finally { setUpdatingId(null);} }}>Save</button>
                          <button className="px-3 py-1 border rounded text-sm" onClick={()=> setEditingNotesId(null)}>Cancel</button>
                        </div>
                      </div>
                    )}
                    <div className="flex flex-wrap gap-3">
                      <button onClick={() => setShowDetail(application)} className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm transition-colors">View Details</button>
                      <div className="relative">
                        <select disabled={updatingId === application.id} value={application.status} onChange={async (e) => { const newStatus = e.target.value; setUpdatingId(application.id); try { await updateApplication(application.id, { status: newStatus }); const updated = applications.map(a => a.id === application.id ? { ...a, status: newStatus, statusLabel: newStatus.charAt(0).toUpperCase() + newStatus.slice(1) } : a); setApplications(updated); } finally { setUpdatingId(null); } }} className="border rounded px-3 py-2 text-sm">
                          {statusKeys.map(s => <option key={s} value={s}>{s}</option>)}
                        </select>
                      </div>
                      <button disabled={updatingId === application.id} onClick={async () => { if (!window.confirm('Delete this application?')) return; setUpdatingId(application.id); try { await deleteApplication(application.id); setApplications(applications.filter(a => a.id !== application.id)); } finally { setUpdatingId(null); } }} className="border border-red-300 text-red-600 hover:bg-red-50 px-4 py-2 rounded-lg text-sm transition-colors">Delete</button>
                    </div>
                  </div>
                </div>
                <div className="border-t border-gray-200 pt-4 mt-4">
                  <div className="flex flex-wrap gap-3">
                    <button onClick={() => { setEditingNotesId(application.id); setNotesDraft(application.notes || ''); }} className="border border-gray-300 text-gray-700 hover:bg-gray-50 px-4 py-2 rounded-lg text-sm transition-colors">{editingNotesId === application.id ? 'Editing' : 'Add Notes'}</button>
                    {schedulingId === application.id ? (
                      <div className="flex items-center gap-2">
                        <input type="datetime-local" value={scheduleDate} onChange={e=>setScheduleDate(e.target.value)} className="border rounded px-2 py-1 text-sm" />
                        <button className="bg-purple-600 hover:bg-purple-700 text-white px-3 py-1 rounded text-sm" disabled={updatingId===application.id} onClick={async ()=>{ if(!scheduleDate) return; setUpdatingId(application.id); try { await updateApplication(application.id, { interview_date: scheduleDate }); setApplications(applications.map(a=> a.id===application.id? { ...a, interviewDate: scheduleDate, status: a.status==='pending'?'interview':a.status, statusLabel: a.status==='pending'? 'Interview': a.statusLabel }: a)); setSchedulingId(null);} finally { setUpdatingId(null);} }}>Set</button>
                        <button className="px-3 py-1 border rounded text-sm" onClick={()=> setSchedulingId(null)}>Cancel</button>
                      </div>
                    ) : (
                      <button onClick={()=> { setSchedulingId(application.id); setScheduleDate(''); }} className="border border-purple-300 text-purple-600 hover:bg-purple-50 px-4 py-2 rounded-lg text-sm transition-colors">Schedule Interview</button>
                    )}
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
          {filteredApplications.length === 0 && (<div className="text-center py-12"><p className="text-gray-500 text-lg">No applications found for the selected filter.</p><p className="text-gray-400 mt-2">Try selecting a different status or apply to more jobs!</p></div>)}
          {showDetail && (
            <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
              <div className="bg-white rounded-lg shadow-xl max-w-lg w-full p-6 relative">
                <button className="absolute top-3 right-3 text-gray-400 hover:text-gray-600" onClick={() => setShowDetail(null)}>✕</button>
                <h2 className="text-xl font-semibold mb-2">{showDetail.jobTitle}</h2>
                <p className="text-sm text-gray-500 mb-4">Applied {showDetail.appliedDate ? new Date(showDetail.appliedDate).toLocaleString() : ''}</p>
                <div className="space-y-4 text-sm">
                  <div><span className="font-medium text-gray-700">Company:</span> {showDetail.company}</div>
                  <div><span className="font-medium text-gray-700">Location:</span> {showDetail.location}</div>
                  <div><span className="font-medium text-gray-700">Salary:</span> {showDetail.salary}</div>
                  <div><span className="font-medium text-gray-700">Status:</span> <span className={`px-2 py-1 rounded-full text-xs font-medium ${getStatusColor(showDetail.status)}`}>{showDetail.statusLabel}</span></div>
                  {showDetail.coverLetter && (<div><span className="font-medium text-gray-700">Cover Letter:</span><pre className="whitespace-pre-wrap bg-gray-50 p-3 rounded mt-1 max-h-40 overflow-y-auto">{showDetail.coverLetter}</pre></div>)}
                </div>
              </div>
            </div>
          )}
      </div>
    </motion.div>
  );
};

export default ApplicationTracking;
