import React, { createContext, useContext, useCallback, useState, useEffect } from 'react';

const ToastContext = createContext();

export const useToast = () => {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error('useToast must be used within ToastProvider');
  return ctx;
};

let idCounter = 0;

export const ToastProvider = ({ children, autoClose = 4000, max = 5 }) => {
  const [toasts, setToasts] = useState([]);

  const remove = useCallback((id) => {
    setToasts(t => t.filter(toast => toast.id !== id));
  }, []);

  const push = useCallback((message, { type = 'info', duration = autoClose } = {}) => {
    setToasts(current => {
      const next = [...current, { id: ++idCounter, message, type, duration, createdAt: Date.now() }];
      if (next.length > max) next.shift();
      return next;
    });
  }, [autoClose, max]);

  useEffect(() => {
    if (!toasts.length) return;
    const timers = toasts.map(t => setTimeout(() => remove(t.id), t.duration));
    return () => timers.forEach(clearTimeout);
  }, [toasts, remove]);

  return (
    <ToastContext.Provider value={{ push, remove }}>
      {children}
      <div className="fixed z-[100] top-4 right-4 space-y-3 w-72">
        {toasts.map(t => (
          <div key={t.id} className={`flex items-start gap-2 rounded-lg shadow-elevated p-3 text-sm animate-fade-in-down border bg-white dark:bg-gray-800 dark:border-gray-700 ${t.type === 'success' ? 'border-green-300' : t.type === 'error' ? 'border-red-300' : t.type === 'warning' ? 'border-yellow-300' : 'border-gray-200'}`}> 
            <div className={`mt-0.5 h-2 w-2 rounded-full flex-shrink-0 ${t.type === 'success' ? 'bg-green-500' : t.type === 'error' ? 'bg-red-500' : t.type === 'warning' ? 'bg-yellow-500' : 'bg-blue-500'}`} />
            <div className="flex-1 text-gray-700 dark:text-gray-200">{t.message}</div>
            <button onClick={() => remove(t.id)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-300">×</button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
};
