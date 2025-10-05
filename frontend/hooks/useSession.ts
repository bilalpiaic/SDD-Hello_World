/**
 * useSession Hook
 * 
 * Custom hook for managing user session.
 * Provides session data, loading state, and logout functionality.
 */

'use client';

import { useSession as useNextAuthSession, signOut } from 'next-auth/react';
import { useBackendSession } from '@/components/auth/SessionProvider';
import { logoutFromBackend } from '@/lib/auth';
import { useRouter } from 'next/navigation';

export function useSession() {
  const { data: nextAuthSession, status: nextAuthStatus } = useNextAuthSession();
  const { backendSession, isLoading: backendLoading, error, refreshSession } = useBackendSession();
  const router = useRouter();
  
  // Combined loading state
  const isLoading = nextAuthStatus === 'loading' || backendLoading;
  
  // Combined authentication check
  const isAuthenticated = nextAuthStatus === 'authenticated' && !!backendSession;
  
  /**
   * Logout from both NextAuth and backend
   */
  const logout = async () => {
    try {
      // Logout from backend first
      await logoutFromBackend();
      
      // Then logout from NextAuth
      await signOut({
        redirect: false,
      });
      
      // Redirect to login page
      router.push('/auth/login');
    } catch (error) {
      console.error('Logout error:', error);
      // Still redirect to login even if logout fails
      router.push('/auth/login');
    }
  };
  
  /**
   * Get user info from backend session
   */
  const getUser = () => {
    if (!backendSession) return null;
    
    return {
      id: backendSession.user.id,
      email: backendSession.user.email,
      name: backendSession.user.name,
      picture: backendSession.user.picture,
    };
  };
  
  /**
   * Check if Xero is connected
   */
  const isXeroConnected = () => {
    return backendSession?.xero_connected ?? false;
  };
  
  /**
   * Get session expiration time
   */
  const getExpiresAt = () => {
    return backendSession?.expires_at;
  };
  
  return {
    // Session data
    session: backendSession,
    nextAuthSession,
    user: getUser(),
    
    // Status
    isLoading,
    isAuthenticated,
    isXeroConnected: isXeroConnected(),
    expiresAt: getExpiresAt(),
    
    // Error
    error,
    
    // Actions
    logout,
    refreshSession,
  };
}

export default useSession;
