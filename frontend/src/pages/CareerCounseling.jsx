import React, { useState } from 'react';
import { getCareerCounselingResult, getSkillAnalysis } from '../services/api';
import { useAuth } from '../contexts/AuthContext';
import { motion } from 'framer-motion';
import { Brain, TrendingUp, Target, Award, ArrowRight, CheckCircle } from 'lucide-react';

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

const CareerCounseling = () => {
  const [currentStep, setCurrentStep] = useState(0);
  const [responses, setResponses] = useState({});
  const [counselingResult, setCounselingResult] = useState(null);
  const [skillAnalysis, setSkillAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { token } = useAuth();

  const questions = [
    {
      id: 'skills',
      title: 'What are your key technical skills?',
      type: 'multiselect',
      options: ['JavaScript', 'Python', 'React', 'Node.js', 'SQL', 'Machine Learning', 'UI/UX Design', 'Project Management']
    },
    {
      id: 'interests',
      title: 'What type of work interests you most?',
      type: 'multiselect',
      options: ['Frontend Development', 'Backend Development', 'Data Science', 'AI/ML', 'Product Management', 'Design', 'DevOps', 'Research']
    },
    {
      id: 'experience',
      title: "What's your experience level?",
      type: 'single',
      options: ['Entry Level (0-2 years)', 'Mid Level (3-5 years)', 'Senior Level (6-10 years)', 'Expert Level (10+ years)']
    },
    {
      id: 'goals',
      title: 'What are your career goals?',
      type: 'multiselect',
      options: ['Leadership Role', 'Technical Expertise', 'Entrepreneurship', 'Work-Life Balance', 'High Salary', 'Remote Work', 'Innovation', 'Social Impact']
    }
  ];

  const handleResponse = (questionId, value) => {
    setResponses(prev => ({ ...prev, [questionId]: value }));
  };

  const nextStep = async () => {
    if (currentStep < questions.length - 1) {
      setCurrentStep(currentStep + 1);
    } else {
      setLoading(true);
      setError('');
      try {
        const [recs, skills] = await Promise.all([
          getCareerCounselingResult().catch(()=>[]),
          getSkillAnalysis().catch(()=>null)
        ]);
        // Adapt backend recommendations list into UI structure expected earlier
        const mapped = {
          recommendedPaths: (recs || []).map(r => ({
            title: r.title,
            description: r.description,
            match: Math.round(r.match_percentage),
            salary: `${r.salary_range.min || r.salary_range.low || ''}-${r.salary_range.max || r.salary_range.high || ''} ${r.salary_range.currency || ''}`.trim(),
            growth: r.job_growth || 'Stable',
            steps: r.learning_path || []
          })),
          strengths: (skills?.present_skills || []).slice(0,5),
          recommendations: (skills?.missing_skills || []).map(s => `Develop skill: ${s}`)
        };
        setCounselingResult(mapped);
        setSkillAnalysis(skills);
      } catch (err) {
        setError('Failed to get recommendations. Please try again.');
      } finally {
        setLoading(false);
      }
    }
  };

  const prevStep = () => {
    if (currentStep > 0) setCurrentStep(currentStep - 1);
  };

  if (loading) {
    return <div className="flex justify-center items-center min-h-screen">Generating recommendations...</div>;
  }
  if (counselingResult) {
    return (
      <motion.div
        initial="initial"
        animate="in"
        exit="out"
        variants={pageVariants}
        transition={pageTransition}
        className="min-h-screen bg-gray-50 py-8"
      >
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center mb-8">
              <h1 className="text-3xl font-bold text-gray-900 mb-4">Your Personalized Career Plan</h1>
              <p className="text-gray-600">Based on your responses, here are our AI-powered recommendations</p>
            </div>
            <div className="space-y-6 mb-8">
              <h2 className="text-2xl font-semibold text-gray-900">Recommended Career Paths</h2>
              {counselingResult.recommendedPaths.map((path, index) => (
                <motion.div key={index} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.6, delay: index * 0.2 }} className="bg-white rounded-lg shadow-lg p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-gray-900">{path.title}</h3>
                      <p className="text-gray-600 mt-2">{path.description}</p>
                    </div>
                    <div className="text-right">
                      <div className="text-2xl font-bold text-blue-600">{path.match}%</div>
                      <div className="text-sm text-gray-500">Match</div>
                    </div>
                  </div>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
                    <div><p className="text-sm font-medium text-gray-700">Salary Range</p><p className="text-lg font-semibold text-green-600">{path.salary}</p></div>
                    <div><p className="text-sm font-medium text-gray-700">Growth Potential</p><p className="text-lg font-semibold text-purple-600">{path.growth}</p></div>
                    <div><button className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors">View Jobs</button></div>
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-700 mb-2">Next Steps:</p>
                    <ul className="space-y-1">{path.steps.map((step, stepIndex) => (<li key={stepIndex} className="flex items-center text-sm text-gray-600"><ArrowRight className="h-4 w-4 text-blue-500 mr-2" />{step}</li>))}</ul>
                  </div>
                </motion.div>
              ))}
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white rounded-lg shadow-lg p-6"><div className="flex items-center mb-4"><Award className="h-6 w-6 text-yellow-500 mr-2" /><h3 className="text-lg font-semibold text-gray-900">Your Strengths</h3></div><ul className="space-y-2">{counselingResult.strengths.map((strength, index) => (<li key={index} className="flex items-center"><CheckCircle className="h-4 w-4 text-green-500 mr-2" /><span className="text-gray-700">{strength}</span></li>))}</ul></div>
              <div className="bg-white rounded-lg shadow-lg p-6"><div className="flex items-center mb-4"><Target className="h-6 w-6 text-blue-500 mr-2" /><h3 className="text-lg font-semibold text-gray-900">Recommendations</h3></div><ul className="space-y-2">{counselingResult.recommendations.map((rec, index) => (<li key={index} className="flex items-start"><TrendingUp className="h-4 w-4 text-blue-500 mr-2 mt-0.5" /><span className="text-gray-700">{rec}</span></li>))}</ul></div>
            </div>
            <div className="text-center mt-8">
              <button onClick={() => { setCurrentStep(0); setCounselingResult(null); setResponses({}); }} className="bg-gray-600 hover:bg-gray-700 text-white px-6 py-2 rounded-lg mr-4 transition-colors">Start Over</button>
              <button className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition-colors">Schedule Follow-up</button>
            </div>
        </div>
      </motion.div>
    );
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
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-8">
            <Brain className="h-12 w-12 text-blue-600 mx-auto mb-4" />
            <h1 className="text-3xl font-bold text-gray-900 mb-4">AI Career Counseling</h1>
            <p className="text-gray-600">Answer a few questions to get personalized career recommendations</p>
          </div>
          <div className="mb-8">
            <div className="flex justify-between text-sm text-gray-600 mb-2"><span>Question {currentStep + 1} of {questions.length}</span><span>{Math.round(((currentStep + 1) / questions.length) * 100)}% Complete</span></div>
            <div className="w-full bg-gray-200 rounded-full h-2"><div className="bg-blue-600 h-2 rounded-full transition-all duration-500" style={{ width: `${((currentStep + 1) / questions.length) * 100}%` }}></div></div>
          </div>
          <div className="bg-white rounded-lg shadow-lg p-8">
            {error && <div className="text-red-500 text-sm mb-4 text-center">{error}</div>}
            <h2 className="text-xl font-semibold text-gray-900 mb-6">{questions[currentStep].title}</h2>
            <div className="space-y-3">
              {questions[currentStep].options.map((option, index) => (
                <label key={index} className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 cursor-pointer transition-colors">
                  <input type={questions[currentStep].type === 'single' ? 'radio' : 'checkbox'} name={questions[currentStep].id} value={option} checked={questions[currentStep].type === 'single' ? responses[questions[currentStep].id] === option : responses[questions[currentStep].id]?.includes(option) || false} onChange={(e) => { if (questions[currentStep].type === 'single') { handleResponse(questions[currentStep].id, e.target.value); } else { const current = responses[questions[currentStep].id] || []; const newValue = e.target.checked ? [...current, option] : current.filter(item => item !== option); handleResponse(questions[currentStep].id, newValue); } }} className="h-4 w-4 text-blue-600 mr-3" />
                  <span className="text-gray-700">{option}</span>
                </label>
              ))}
            </div>
            <div className="flex justify-between mt-8">
              <button onClick={prevStep} disabled={currentStep === 0} className="px-6 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-colors">Previous</button>
              <button onClick={nextStep} disabled={!responses[questions[currentStep].id]} className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors">{currentStep === questions.length - 1 ? 'Get Recommendations' : 'Next'}</button>
            </div>
          </div>
      </div>
    </motion.div>
  );
};

export default CareerCounseling;
