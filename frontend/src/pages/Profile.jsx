import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { getUserProfile, updateUserProfile, getResumes, analyzeResume, setPrimaryResume } from '../services/api';

const pageVariants = {
  initial: { opacity: 0, y: 20 },
  in: { opacity: 1, y: 0 },
  out: { opacity: 0, y: -20 }
};

const pageTransition = { type: 'tween', ease: 'anticipate', duration: 0.5 };

export default function Profile() {
  const { user, token } = useAuth();
  const [form, setForm] = useState({ full_name: '', location: '', bio: '', skills: [] });
  const [skillInput, setSkillInput] = useState('');
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [resumes, setResumes] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [uploadingResumeId, setUploadingResumeId] = useState(null);

  useEffect(() => {
    const load = async () => {
      if (!token) return;
      try {
        const profile = await getUserProfile();
        setForm({
          full_name: profile.full_name || '',
            location: profile.location || '',
            bio: profile.bio || '',
            skills: Array.isArray(profile.skills) ? profile.skills : []
        });
        try {
          const resList = await getResumes();
          setResumes(resList);
        } catch { /* ignore */ }
      } catch (e) {
        setError('Failed to load profile');
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [token]);

  const addSkill = () => {
    const v = skillInput.trim();
    if (!v) return;
    if (!form.skills.includes(v)) {
      setForm(f => ({ ...f, skills: [...f.skills, v] }));
    }
    setSkillInput('');
  };

  const removeSkill = (s) => setForm(f => ({ ...f, skills: f.skills.filter(k => k !== s) }));

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage('');
    setError('');
    try {
      await updateUserProfile({
        full_name: form.full_name,
        location: form.location,
        bio: form.bio,
        skills: form.skills
      });
      setMessage('Profile updated');
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to save profile');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div className="flex items-center justify-center min-h-screen">Loading profile...</div>;

  return (
    <motion.div initial="initial" animate="in" exit="out" variants={pageVariants} transition={pageTransition} className="min-h-screen bg-gray-50 py-10">
      <div className="max-w-3xl mx-auto px-4">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">Profile</h1>
  <form onSubmit={handleSave} className="space-y-8 bg-white p-6 rounded-lg shadow">
          {message && <div className="text-green-600 text-sm bg-green-50 border border-green-200 rounded px-3 py-2">{message}</div>}
          {error && <div className="text-red-600 text-sm bg-red-50 border border-red-200 rounded px-3 py-2">{error}</div>}
          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">Full Name</label>
              <input className="input-field" value={form.full_name} onChange={e=>setForm(f=>({...f, full_name: e.target.value}))} required />
            </div>
            <div className="space-y-2">
              <label className="block text-sm font-medium text-gray-700">Location</label>
              <input className="input-field" value={form.location} onChange={e=>setForm(f=>({...f, location: e.target.value}))} />
            </div>
            <div className="space-y-2 md:col-span-2">
              <label className="block text-sm font-medium text-gray-700">Bio</label>
              <textarea className="input-field min-h-[120px]" value={form.bio} onChange={e=>setForm(f=>({...f, bio: e.target.value}))} placeholder="Tell us about your experience and goals" />
            </div>
          </div>
          <div className="space-y-3">
            <label className="block text-sm font-medium text-gray-700">Skills</label>
            <div className="flex gap-2">
              <input className="input-field flex-1" value={skillInput} onChange={e=>setSkillInput(e.target.value)} placeholder="Add a skill and press +" onKeyDown={e=>{ if(e.key==='Enter'){ e.preventDefault(); addSkill(); }}} />
              <button type="button" onClick={addSkill} className="btn-primary">+</button>
            </div>
            <div className="flex flex-wrap gap-2">
              {form.skills.map(s => (
                <span key={s} className="badge flex items-center gap-1">
                  {s}
                  <button type="button" onClick={()=>removeSkill(s)} className="ml-1 text-xs text-red-500 hover:text-red-600">×</button>
                </span>
              ))}
              {form.skills.length === 0 && <span className="text-xs text-gray-500">No skills added yet.</span>}
            </div>
          </div>
          <div className="flex justify-end">
            <button type="submit" disabled={saving} className="btn-primary disabled:opacity-60">{saving ? 'Saving...' : 'Save Changes'}</button>
          </div>
          {/* Resume Upload Section */}
          <div className="border-t pt-6 space-y-4">
            <h2 className="text-xl font-semibold text-gray-800">Resumes</h2>
            {uploadError && <div className="text-red-600 text-xs">{uploadError}</div>}
            <div className="flex items-center gap-4">
              <label className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded cursor-pointer text-sm font-medium">
                {uploading ? 'Uploading...' : 'Upload Resume'}
                <input
                  type="file"
                  accept=".pdf,.doc,.docx,.txt"
                  disabled={uploading}
                  onChange={async (e)=>{
                    const f = e.target.files?.[0];
                    if(!f) return;
                    setUploading(true); setUploadError('');
                    try {
                      const analysis = await analyzeResume(f);
                      // Optimistic insert while refetching list
                      setMessage(`Uploaded resume (ATS ${analysis.score}%)`);
                      try {
                        const list = await getResumes();
                        setResumes(list);
                      } catch {/*ignore*/}
                    } catch (er) {
                      setUploadError('Failed to upload');
                    } finally { setUploading(false); e.target.value=''; }
                  }}
                  className="hidden"
                />
              </label>
              <p className="text-xs text-gray-500">Upload to enable job applications and improve match scores.</p>
            </div>
            <div className="space-y-3">
              {resumes.length === 0 && <p className="text-sm text-gray-500">No resumes uploaded yet.</p>}
              {resumes.map(r => (
                <div key={r.id} className="flex items-center justify-between bg-gray-50 px-4 py-3 rounded border border-gray-200 relative overflow-hidden group">
                  <div className="flex items-center gap-4">
                    {/* ATS circular meter */}
                    <div className="relative w-14 h-14">
                      <svg viewBox="0 0 36 36" className="w-14 h-14">
                        <path d="M18 2.0845a 15.9155 15.9155 0 0 1 0 31.831" fill="none" stroke="#e5e7eb" strokeWidth="3" />
                        <path
                          d="M18 2.0845a 15.9155 15.9155 0 0 1 0 31.831"
                          fill="none"
                          stroke={r.ats_score >= 80 ? '#10b981' : r.ats_score >= 60 ? '#f59e0b' : '#ef4444'}
                          strokeWidth="3"
                          strokeDasharray={`${Math.min(100, r.ats_score || 0)}, 100`}
                          strokeLinecap="round"
                          className="transition-all duration-500"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <span className="text-xs font-semibold text-gray-700">{r.ats_score != null ? `${Math.round(r.ats_score)}%` : '—'}</span>
                      </div>
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-800 break-all max-w-xs">{r.filename}</p>
                      <p className="text-xs text-gray-500">{r.is_primary ? 'Primary' : 'Secondary'} resume</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      className="text-xs px-3 py-1 rounded bg-indigo-600 text-white hover:bg-indigo-500 disabled:opacity-50"
                      disabled={uploadingResumeId === r.id}
                      onClick={async ()=>{
                        setUploadingResumeId(r.id);
                        try {
                          // Re-run analysis using same-origin API (proxied in dev)
                          const res = await fetch(`/api/resumes/${r.id}/analyze`, { method: 'POST', headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } });
                          if(res.ok){
                            const json = await res.json();
                            const newAts = (typeof json.ats_score === 'number') ? json.ats_score : (typeof json.score === 'number' ? json.score : 0);
                            setResumes(cur => cur.map(x => x.id===r.id ? { ...x, ats_score: newAts } : x));
                            setMessage(`Re-analyzed: ATS ${Math.round(newAts)}%`);
                          }
                        } catch {/* ignore */} finally { setUploadingResumeId(null); }
                      }}
                    >Re-analyze</button>
                    {r.is_primary ? (
                      <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">Primary</span>
                    ) : (
                      <button type="button" className="text-xs px-3 py-1 rounded bg-gray-200 hover:bg-gray-300" onClick={async ()=>{
                        try { await setPrimaryResume(r.id); } catch {/* ignore */}
                        setResumes(cur => cur.map(x => ({...x, is_primary: x.id===r.id})));
                        setMessage('Primary resume updated');
                      }}>Make Primary</button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </form>
      </div>
    </motion.div>
  );
}
