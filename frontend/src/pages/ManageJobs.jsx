import React, { useEffect, useState } from 'react';
import { createJob, getEmployerJobs, deleteJob } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const initialForm = { title: '', description: '', requirements: '', responsibilities: '', location: '', job_type: 'full-time', experience_level: 'entry' };

const ManageJobs = () => {
  const { userType } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const loadJobs = async () => {
    try { const data = await getEmployerJobs(); setJobs(data); } catch { /* ignore */ }
  };
  useEffect(() => { if (userType === 'employer') loadJobs(); }, [userType]);

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true); setError('');
    try {
      await createJob({ ...form, salary_min: null, salary_max: null, department: null, skills_required: [], benefits: [] });
      setForm(initialForm); loadJobs();
    } catch { setError('Failed to create job'); } finally { setLoading(false); }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this job?')) return;
    try { await deleteJob(id); loadJobs(); } catch { /* ignore */ }
  };

  if (userType !== 'employer') return <div className="p-6">Access denied.</div>;

  return (
    <div className="max-w-5xl mx-auto p-6 space-y-6">
      <h1 className="text-2xl font-semibold">Manage Jobs</h1>
      <form onSubmit={handleSubmit} className="grid grid-cols-1 gap-4 bg-white p-4 rounded shadow">
        {error && <div className="text-red-600 text-sm">{error}</div>}
        <input name="title" value={form.title} onChange={handleChange} placeholder="Title" required className="border p-2 rounded" />
        <textarea name="description" value={form.description} onChange={handleChange} placeholder="Description" required className="border p-2 rounded" />
        <textarea name="requirements" value={form.requirements} onChange={handleChange} placeholder="Requirements" required className="border p-2 rounded" />
        <textarea name="responsibilities" value={form.responsibilities} onChange={handleChange} placeholder="Responsibilities" required className="border p-2 rounded" />
        <input name="location" value={form.location} onChange={handleChange} placeholder="Location" required className="border p-2 rounded" />
        <div className="flex gap-4">
          <select name="job_type" value={form.job_type} onChange={handleChange} className="border p-2 rounded flex-1">
            <option value="full-time">Full-time</option>
            <option value="part-time">Part-time</option>
            <option value="contract">Contract</option>
            <option value="remote">Remote</option>
          </select>
          <select name="experience_level" value={form.experience_level} onChange={handleChange} className="border p-2 rounded flex-1">
            <option value="entry">Entry</option>
            <option value="mid">Mid</option>
            <option value="senior">Senior</option>
            <option value="executive">Executive</option>
          </select>
        </div>
        <button type="submit" disabled={loading} className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700">{loading ? 'Saving...' : 'Create Job'}</button>
      </form>
      <div className="bg-white p-4 rounded shadow">
        <h2 className="text-lg font-medium mb-4">Your Jobs</h2>
        <div className="space-y-3">
          {jobs.map(j => (
            <div key={j.id} className="border rounded p-3 flex justify-between items-center">
              <div>
                <p className="font-semibold">{j.title}</p>
                <p className="text-sm text-gray-600">{j.location} • {j.job_type}</p>
              </div>
              <button onClick={() => handleDelete(j.id)} className="text-red-600 text-sm hover:underline">Delete</button>
            </div>
          ))}
          {jobs.length === 0 && <p className="text-sm text-gray-500">No jobs yet.</p>}
        </div>
      </div>
    </div>
  );
};

export default ManageJobs;
