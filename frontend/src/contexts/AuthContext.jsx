import React, { createContext, useContext, useState } from 'react';
import { getUserProfile } from '../services/api';

const AuthContext = createContext();

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [userType, setUserType] = useState(null); // 'jobseeker' or 'employer'
  const [token, setToken] = useState(() => localStorage.getItem('token') || null);

  // On mount, if token exists, fetch user profile
  React.useEffect(() => {
    const fetchProfile = async () => {
      if (!token) return; // Skip if no token yet (user not logged in)
      try {
        const profile = await getUserProfile();
        setUser(profile);
        setUserType(profile.user_type || null);
      } catch (e) {
        const status = e?.response?.status;
        // Only clear auth state if backend explicitly says unauthorized
        if (status === 401) {
          setUser(null);
          setUserType(null);
          setToken(null);
          localStorage.removeItem('token');
        } else {
          // For other errors (network/server), keep token and optionally log
          console.warn('Profile fetch failed (non-auth):', status);
        }
      }
    };
    fetchProfile();
  }, [token]);

  const login = (userData, type, jwtToken) => {
    setUser(userData);
    setUserType(type);
    setToken(jwtToken);
    localStorage.setItem('token', jwtToken);
  };

  const logout = () => {
    setUser(null);
    setUserType(null);
    setToken(null);
    localStorage.removeItem('token');
  };

  const value = {
    user,
    userType,
    token,
    login,
    logout,
    isAuthenticated: !!user && !!token
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export { AuthProvider };
