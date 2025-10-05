/**
 * Session Provider Component
 * 
 * React Context provider for managing authentication state.
 * Wraps NextAuth SessionProvider and adds backend session management.
 */

'use client';

import { SessionProvider as NextAuthSessionProvider } from 'next-auth/react';
import { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { getBackendSession } from '@/lib/auth';

interface BackendSession {
  user: {
    id: string;
    email: string;
    name: string;
    picture?: string;
  };
  expires_at: string;
  xero_connected: boolean;
}

interface SessionContextValue {
  backendSession: BackendSession | null;
  isLoading: boolean;
  error: Error | null;
  refreshSession: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue>({
  backendSession: null,
  isLoading: true,
  error: null,
  refreshSession: async () => {},
});

export function useBackendSession() {
  const context = useContext(SessionContext);
  if (!context) {
    throw new Error('useBackendSession must be used within SessionProvider');
  }
  return context;
}

interface SessionProviderProps {
  children: ReactNode;
}

export default function SessionProvider({ children }: SessionProviderProps) {
  const [backendSession, setBackendSession] = useState<BackendSession | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  
  const loadSession = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const session = await getBackendSession();
      setBackendSession(session);
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to load session');
      setError(error);
      console.error('Failed to load backend session:', error);
    } finally {
      setIsLoading(false);
    }
  };
  
  useEffect(() => {
    loadSession();
  }, []);
  
  const contextValue: SessionContextValue = {
    backendSession,
    isLoading,
    error,
    refreshSession: loadSession,
  };
  
  return (
    <NextAuthSessionProvider>
      <SessionContext.Provider value={contextValue}>
        {children}
      </SessionContext.Provider>
    </NextAuthSessionProvider>
  );
}
