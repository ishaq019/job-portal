import React, { useState } from 'react';
import { requestPasswordReset, confirmPasswordReset } from '../services/api';
import { Link } from 'react-router-dom';

const ForgotPassword = () => {
  const [step, setStep] = useState(1);
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRequest = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);
    try {
      await requestPasswordReset(email);
      // Backend returns only a message (no token). Advance user to step 2 to paste token from email.
      setMessage('If the email exists, a password reset token has been emailed. Enter the token below.');
      setStep(2);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to request reset');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    if (newPassword.length < 8) {
      setError('Password must be at least 8 characters');
      return;
    }
    setLoading(true);
    try {
      await confirmPasswordReset(token, newPassword);
      setMessage('Password reset successful. You can now log in.');
      setStep(3);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to reset password');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-indigo-100 p-4">
      <div className="bg-white rounded-lg shadow-xl p-8 w-full max-w-md space-y-6">
        <div className="text-center space-y-1">
          <h1 className="text-2xl font-bold text-gray-900">Reset Your Password</h1>
          <p className="text-sm text-gray-600">Regain access to your TalentForge account</p>
        </div>
        {message && <div className="text-green-600 text-sm bg-green-50 border border-green-200 rounded px-3 py-2">{message}</div>}
        {error && <div className="text-red-600 text-sm bg-red-50 border border-red-200 rounded px-3 py-2">{error}</div>}
        {step === 1 && (
          <form onSubmit={handleRequest} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <input type="email" value={email} onChange={e=>setEmail(e.target.value)} required className="input-field" placeholder="you@example.com" />
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full disabled:opacity-60">
              {loading ? 'Sending...' : 'Send Reset Email'}
            </button>
          </form>
        )}
        {step === 2 && (
          <form onSubmit={handleReset} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Reset Token</label>
              <input type="text" value={token} onChange={e=>setToken(e.target.value)} required className="input-field" placeholder="Paste token from email" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
              <input type="password" value={newPassword} onChange={e=>setNewPassword(e.target.value)} required className="input-field" placeholder="At least 8 characters" />
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full disabled:opacity-60">{loading ? 'Resetting...' : 'Reset Password'}</button>
          </form>
        )}
        {step === 3 && (
          <div className="space-y-4 text-center">
            <div className="text-sm text-gray-700">Password updated successfully.</div>
            <Link to="/login" className="btn-primary w-full inline-block">Return to Login</Link>
          </div>
        )}
        <div className="text-center text-xs text-gray-500"><Link to="/login" className="text-blue-600 hover:underline">Back to login</Link></div>
      </div>
    </div>
  );
};

export default ForgotPassword;
