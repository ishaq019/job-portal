import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getJobs, getJobMatchScores, getResumes, applyToJob } from '../services/api';
import { motion } from 'framer-motion';
import { useToast } from '../contexts/ToastContext';

const JobDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const [job, setJob] = useState(null);
  const [loading, setLoading] = useState(true);
  const [resumes, setResumes] = useState([]);
  const [selectedResume, setSelectedResume] = useState(null);
  const [matchScore, setMatchScore] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const allJobs = await getJobs();
        const found = allJobs.find(j => String(j.id) === String(id));
        if (!found) {
          toast.push('Job not found', { type: 'error' });
          navigate('/jobs');
          return;
        }
        setJob(found);
        const r = await getResumes().catch(() => []);
        setResumes(r);
        const primary = r.find(x => x.is_primary) || r[0];
        if (primary) {
          setSelectedResume(primary.id);
          try {
            const scores = await getJobMatchScores(primary.id);
            const match = scores.results.find(s => s.job_id === found.id);
            if (match) setMatchScore(match.match_score);
          } catch {/* ignore */}
        }
      } catch {
        toast.push('Failed to load job', { type: 'error' });
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  const handleResumeChange = async (rid) => {
    setSelectedResume(rid);
    try {
      const scores = await getJobMatchScores(rid);
      const match = scores.results.find(s => s.job_id === job.id);
      setMatchScore(match ? match.match_score : null);
    } catch {
      toast.push('Unable to refresh match score', { type: 'error' });
    }
  };

  const submitApplication = async () => {
    if (!selectedResume) return;
    setSubmitting(true);
    try {
      await applyToJob({ job_id: job.id, resume_id: selectedResume, cover_letter: '' });
      toast.push('Application submitted', { type: 'success' });
    } catch {
      toast.push('Failed to submit application', { type: 'error' });
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <div className="max-w-4xl mx-auto p-6"><div className="h-6 w-1/3 bg-gray-200 rounded mb-6 animate-pulse" /><div className="space-y-3">{Array.from({ length: 6 }).map((_,i)=><div key={i} className="h-4 bg-gray-200 rounded animate-pulse" />)}</div></div>;
  }
  if (!job) return null;

  return (
    <motion.div initial={{ opacity:0, y:20 }} animate={{ opacity:1, y:0 }} className="max-w-4xl mx-auto p-6">
      <button onClick={() => navigate(-1)} className="mb-6 text-sm text-brand-600 hover:underline">← Back</button>
      <div className="card">
        <div className="flex items-start justify-between mb-4">
          <div>
            <h1 className="text-2xl font-bold mb-1">{job.title}</h1>
            <p className="text-gray-500 text-sm">{job.location} • {job.job_type} • {job.experience_level}</p>
          </div>
          {matchScore !== null && (
            <div className="text-right">
              <p className="text-xs uppercase tracking-wide text-gray-500">Match Score</p>
              <p className="text-2xl font-bold text-brand-600">{matchScore}%</p>
            </div>
          )}
        </div>
        <section className="mb-6">
          <h2 className="font-semibold mb-2">Description</h2>
          <p className="text-gray-700 whitespace-pre-line leading-relaxed">{job.description}</p>
        </section>
        {job.requirements && (
          <section className="mb-6">
            <h2 className="font-semibold mb-2">Requirements</h2>
            <p className="text-gray-700 whitespace-pre-line leading-relaxed">{job.requirements}</p>
          </section>
        )}
        {job.responsibilities && (
          <section className="mb-6">
            <h2 className="font-semibold mb-2">Responsibilities</h2>
            <p className="text-gray-700 whitespace-pre-line leading-relaxed">{job.responsibilities}</p>
          </section>
        )}
        {Array.isArray(job.skills_required) && job.skills_required.length > 0 && (
          <section className="mb-6">
            <h2 className="font-semibold mb-2">Skills Required</h2>
            <div className="flex flex-wrap gap-2">
              {job.skills_required.map(s => <span key={s} className="badge">{s}</span>)}
            </div>
          </section>
        )}
        <div className="border-t pt-6 mt-4">
          <h2 className="font-semibold mb-2">Apply</h2>
          {resumes.length === 0 && <p className="text-sm text-gray-500">No resumes uploaded. Upload one first.</p>}
          {resumes.length > 0 && (
            <div className="space-y-4">
              <select value={selectedResume || ''} onChange={(e) => handleResumeChange(parseInt(e.target.value))} className="input-field">
                {resumes.map(r => <option key={r.id} value={r.id}>{r.filename}</option>)}
              </select>
              <button disabled={submitting || !selectedResume} onClick={submitApplication} className="btn-primary w-full">
                {submitting ? 'Submitting...' : 'Submit Application'}
              </button>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
};

export default JobDetail;
