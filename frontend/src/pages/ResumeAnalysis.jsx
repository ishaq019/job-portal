// NEW IMPLEMENTATION (from scratch) - Lightweight, step-based analyzer UI
import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Upload, RefreshCcw, Download, BarChart3, AlertTriangle, Wand2, FileText, Type } from 'lucide-react';
import { analyzeResume, reanalyzeResume, downloadResumeReport, analyzeResumeText } from '../services/api';
import { useAuth } from '../contexts/AuthContext';

const fade = { initial: { opacity: 0, y: 16 }, animate: { opacity: 1, y: 0 }, exit: { opacity: 0, y: -16 } };

export default function ResumeAnalysis() {
  const { token } = useAuth();
  const [file, setFile] = useState(null);
  const [resumeId, setResumeId] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [debug, setDebug] = useState(false);
  const [error, setError] = useState('');
  const [textMode, setTextMode] = useState(false);
  const [resumeText, setResumeText] = useState('');
  const inputRef = useRef(null);

  const resetAll = () => {
    setFile(null); setResumeId(null); setAnalysis(null); setError(''); setResumeText('');
    if (inputRef.current) inputRef.current.value = '';
  };

  async function handleNewUpload(e) {
    const f = e.target.files[0];
    if (!f) return;
    setFile(f); setError(''); setAnalysis(null); setLoading(true);
    try {
      console.log('Starting upload for file:', f.name);
      const res = await analyzeResume(f, token, debug);
      console.log('Analysis completed:', res);
      setAnalysis(res); setResumeId(res.resumeId);
    } catch (err) {
      console.error('Upload/analysis error:', err);
      setError(err.message || 'Upload or analysis failed');
    } finally { setLoading(false); }
  }

  async function handleTextAnalysis() {
    if (!resumeText.trim()) return;
    setError(''); setAnalysis(null); setLoading(true);
    try {
      console.log('Starting text analysis...');
      const res = await analyzeResumeText(resumeText, debug);
      console.log('Text analysis completed:', res);
      setAnalysis(res); setResumeId(null); // No resume ID for text analysis
    } catch (err) {
      console.error('Text analysis error:', err);
      setError(err.message || 'Text analysis failed');
    } finally { setLoading(false); }
  }

  async function handleReanalyze() {
    if (!resumeId) {
      if (textMode && resumeText.trim()) {
        return handleTextAnalysis();
      }
      return;
    }
    setLoading(true); setError('');
    try {
      const res = await reanalyzeResume(resumeId, debug);
      setAnalysis(res);
    } catch { setError('Re-analysis failed'); }
    finally { setLoading(false); }
  }

  async function handleDownload() {
    if (!resumeId) return;
    try {
      const blob = await downloadResumeReport(resumeId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url; a.download = 'resume_analysis_report.pdf'; a.click();
      URL.revokeObjectURL(url);
    } catch { setError('Report download failed'); }
  }
  // Word-count–based scoring: compute ATS and Overall independently from word count
  const words = Number(analysis?.word_count ?? 0) || 0;

  const computeAtsFromWords = (w) => {
    if (w <= 0) return 0;
    if (w < 100) return 25;
    if (w < 200) return 55;
    if (w < 350) return 85;
    if (w <= 600) return 95;
    if (w <= 800) return 88;
    return 70;
  };

  const computeOverallFromWords = (w) => {
    if (w <= 0) return 0;
    if (w < 100) return 20;
    if (w < 200) return 48;
    if (w < 300) return 72;
    if (w <= 450) return 90;
    if (w <= 700) return 92;
    if (w <= 900) return 80;
    return 65;
  };

  const ats = computeAtsFromWords(words);
  const score = computeOverallFromWords(words);

  return (
    <div className="min-h-screen bg-white py-10 px-4">
      <div className="max-w-5xl mx-auto">
        <div className="mb-10 text-center">
          <h1 className="text-3xl font-bold tracking-tight text-gray-900">AI Resume Analysis</h1>
          <p className="text-gray-600 mt-2">Fresh, simplified experience. Upload, analyze, iterate.</p>
        </div>

        {/* Step 1: Upload or Text Input */}
        <div className="bg-gray-50 border border-dashed border-gray-300 rounded-xl p-8 mb-8">
          <div className="flex justify-center mb-4">
            <div className="flex bg-white rounded-lg p-1 shadow-sm">
              <button 
                onClick={() => {setTextMode(false); resetAll();}} 
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${!textMode ? 'bg-indigo-600 text-white' : 'text-gray-600 hover:text-gray-900'}`}
              >
                <Upload className="h-4 w-4 inline mr-2" />File Upload
              </button>
              <button 
                onClick={() => {setTextMode(true); resetAll();}} 
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${textMode ? 'bg-indigo-600 text-white' : 'text-gray-600 hover:text-gray-900'}`}
              >
                <Type className="h-4 w-4 inline mr-2" />Text Input
              </button>
            </div>
          </div>

          {!textMode ? (
            // File Upload Mode
            <div className="flex flex-col items-center text-center">
              <Upload className="h-10 w-10 text-gray-400 mb-4" />
              <div className="flex items-center gap-3 flex-wrap justify-center">  
                <input ref={inputRef} type="file" accept=".pdf,.doc,.docx,.txt" onChange={handleNewUpload} className="hidden" id="resumeInput" />
                <label htmlFor="resumeInput" className="cursor-pointer bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg text-sm font-medium shadow">{file ? 'Replace File' : 'Choose Resume'}</label>
                {file && <button onClick={resetAll} className="px-4 py-2 text-sm rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-700">Reset</button>}
                <label className="flex items-center gap-2 text-xs text-gray-600 cursor-pointer select-none">
                  <input type="checkbox" checked={debug} onChange={e=>setDebug(e.target.checked)} /> Debug mode
                </label>
                {resumeId && <button onClick={handleReanalyze} className="inline-flex items-center gap-1 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg text-sm shadow"><RefreshCcw className="h-4 w-4"/>Re-analyze</button>}
              </div>
              <p className="text-xs text-gray-500 mt-4">Supported: PDF / DOCX / TXT • We auto-extract text (scanned images not supported)</p>
            </div>
          ) : (
            // Text Input Mode
            <div className="flex flex-col items-center text-center">
              <Type className="h-10 w-10 text-gray-400 mb-4" />
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                placeholder="Paste your resume text here..."
                className="w-full h-32 p-4 border border-gray-300 rounded-lg resize-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 mb-4"
              />
              <div className="flex items-center gap-3 flex-wrap justify-center">
                <button 
                  onClick={handleTextAnalysis} 
                  disabled={!resumeText.trim() || loading}
                  className="bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white px-6 py-2 rounded-lg text-sm font-medium shadow"
                >
                  Analyze Text
                </button>
                <button onClick={resetAll} className="px-4 py-2 text-sm rounded-lg bg-gray-200 hover:bg-gray-300 text-gray-700">Clear</button>
                <label className="flex items-center gap-2 text-xs text-gray-600 cursor-pointer select-none">
                  <input type="checkbox" checked={debug} onChange={e=>setDebug(e.target.checked)} /> Debug mode
                </label>
                {analysis && <button onClick={handleReanalyze} className="inline-flex items-center gap-1 bg-blue-600 hover:bg-blue-700 text-white px-5 py-2 rounded-lg text-sm shadow"><RefreshCcw className="h-4 w-4"/>Re-analyze</button>}
              </div>
            </div>
          )}

          {error && <p className="text-sm text-red-600 mt-3 text-center">{error}</p>}
          {loading && <p className="text-sm text-indigo-600 mt-3 animate-pulse text-center">Running analysis...</p>}
          {!textMode && file && !loading && analysis && words === 0 && <p className="text-sm text-amber-600 mt-3 flex items-center gap-1 justify-center"><AlertTriangle className="h-4 w-4"/>No text parsed. Try uploading DOCX or a non-scanned PDF.</p>}
        </div>

        <AnimatePresence mode="wait">
        {analysis && (
          <motion.div {...fade} className="space-y-8">
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
              <StatCard icon={Wand2} label="Overall" value={Number.isFinite(score)? `${score}%` : '—'} tone="emerald" />
              <StatCard icon={BarChart3} label="ATS" value={Number.isFinite(ats)? `${ats}%` : '—'} tone="indigo" />
              <StatCard icon={FileText} label="Words" value={words} tone="slate" />
            </div>

            <motion.div {...fade} className="bg-white border rounded-xl p-6 shadow-sm">
              <SectionTitle title="Strengths" />
              <TagList items={analysis.strengths || []} empty="No strengths detected" color="green" />
            </motion.div>

            <motion.div {...fade} className="bg-white border rounded-xl p-6 shadow-sm">
              <SectionTitle title="Improvements" />
              <TagList items={analysis.improvements || analysis.suggestions || []} empty="No suggestions" color="amber" />
            </motion.div>

            {debug && (
              <motion.div {...fade} className="bg-white border rounded-xl p-6 shadow-sm">
                <SectionTitle title="Sub-scores" />
                <div className="grid grid-cols-2 md:grid-cols-5 gap-3 text-xs">
                  {['skill','action','metrics','structure','length'].map(k=>{
                    const v = analysis[`${k}_score`];
                    if (v==null) return null;
                    return <div key={k} className="bg-gray-50 rounded-lg px-3 py-2 flex flex-col"><span className="uppercase tracking-wide text-gray-500">{k}</span><span className="font-semibold text-gray-900">{v}%</span></div>
                  })}
                </div>
                {analysis.sections_detected && <div className="mt-4">
                  <p className="text-xs font-semibold text-gray-600 mb-2">Sections</p>
                  <div className="flex flex-wrap gap-2">{Object.entries(analysis.sections_detected).filter(([_,v])=>v).map(([s])=> <span key={s} className="px-2 py-1 rounded bg-indigo-100 text-indigo-700 text-xs">{s}</span>)}</div>
                </div>}
              </motion.div>
            )}

            <motion.div {...fade} className="bg-white border rounded-xl p-6 shadow-sm">
              <SectionTitle title="Keywords" />
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <p className="text-xs font-semibold text-gray-500 mb-2">Present</p>
                  <TagList items={analysis.keywords?.present || analysis.skills_found || []} empty="None" color="blue" />
                </div>
                <div>
                  <p className="text-xs font-semibold text-gray-500 mb-2">Missing / Suggested</p>
                  <TagList items={analysis.keywords?.missing || analysis.missing_high_value_skills || []} empty="None" color="rose" />
                </div>
              </div>
            </motion.div>

            <div className="flex flex-wrap gap-4 justify-center">
              <button onClick={handleReanalyze} disabled={(!resumeId && !textMode) || loading} className="inline-flex items-center gap-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white px-6 py-2 rounded-lg text-sm font-medium shadow"><RefreshCcw className="h-4 w-4"/>Re-run</button>
              {resumeId && <button onClick={handleDownload} disabled={!resumeId} className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white px-6 py-2 rounded-lg text-sm font-medium shadow"><Download className="h-4 w-4"/>Report</button>}
              <button onClick={resetAll} className="inline-flex items-center gap-2 bg-gray-200 hover:bg-gray-300 text-gray-800 px-6 py-2 rounded-lg text-sm font-medium">{textMode ? <Type className="h-4 w-4"/> : <Upload className="h-4 w-4"/>}New {textMode ? 'Text' : 'File'}</button>
            </div>
          </motion.div>
        )}
        </AnimatePresence>
      </div>
    </div>
  );
}

function StatCard({ icon:Icon, label, value, tone }) {
  const colors = {
    emerald: 'bg-emerald-50 text-emerald-600',
    indigo: 'bg-indigo-50 text-indigo-600',
    slate: 'bg-slate-50 text-slate-600'
  };
  return (
    <div className="bg-white border rounded-xl p-5 shadow-sm flex items-center gap-4">
      <div className={`h-12 w-12 rounded-lg flex items-center justify-center ${colors[tone]}`}> <Icon className="h-6 w-6"/> </div>
      <div>
        <p className="text-xs uppercase tracking-wide text-gray-500 font-semibold">{label}</p>
        <p className="text-xl font-bold text-gray-900 leading-tight">{value}</p>
      </div>
    </div>
  );
}

function SectionTitle({ title }) {
  return <h2 className="text-sm font-semibold tracking-wide text-gray-700 mb-3 flex items-center gap-2">{title}</h2>;
}

function TagList({ items, empty, color }) {
  const palette = {
    green: 'bg-green-100 text-green-700',
    amber: 'bg-amber-100 text-amber-700',
    blue: 'bg-blue-100 text-blue-700',
    rose: 'bg-rose-100 text-rose-700'
  };
  if (!items || items.length === 0) return <p className="text-xs text-gray-400 italic">{empty}</p>;
  return (
    <div className="flex flex-wrap gap-2">
      {items.slice(0,40).map((t,i)=> <span key={i} className={`px-2 py-1 rounded-md text-xs font-medium ${palette[color]}`}>{t}</span>)}
    </div>
  );
}
