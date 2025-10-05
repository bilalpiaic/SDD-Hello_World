/**
 * useXeroConnection Hook
 * 
 * Custom hook for managing Xero connection state.
 * Provides connection status, connect/disconnect actions, and auto-refresh.
 */

'use client';

import { useState, useEffect, useCallback } from 'react';
import {
  connectToXero,
  disconnectFromXero,
  checkConnectionStatus,
  refreshXeroToken,
  type XeroConnectionStatus,
} from '@/lib/xero-provider';

interface UseXeroConnectionOptions {
  autoRefresh?: boolean;
  refreshInterval?: number; // in milliseconds
}

export function useXeroConnection(options: UseXeroConnectionOptions = {}) {
  const { autoRefresh = true, refreshInterval = 30000 } = options;
  
  const [status, setStatus] = useState<XeroConnectionStatus>({ connected: false });
  const [isLoading, setIsLoading] = useState(false);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState<Error | null>(null);
  
  /**
   * Load connection status from backend
   */
  const loadStatus = useCallback(async () => {
    try {
      const currentStatus = await checkConnectionStatus();
      setStatus(currentStatus);
      setError(null);
      return currentStatus;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Failed to check status');
      setError(error);
      console.error('Failed to check Xero status:', error);
      return { connected: false };
    }
  }, []);
  
  /**
   * Connect to Xero
   */
  const connect = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const success = await connectToXero();
      
      if (success) {
        await loadStatus();
        return true;
      } else {
        throw new Error('Failed to connect to Xero');
      }
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Connection failed');
      setError(error);
      console.error('Xero connection error:', error);
      return false;
    } finally {
      setIsLoading(false);
    }
  }, [loadStatus]);
  
  /**
   * Disconnect from Xero
   */
  const disconnect = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      await disconnectFromXero();
      setStatus({ connected: false });
      return true;
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Disconnection failed');
      setError(error);
      console.error('Xero disconnection error:', error);
      return false;
    } finally {
      setIsLoading(false);
    }
  }, []);
  
  /**
   * Refresh Xero access token
   */
  const refresh = useCallback(async () => {
    setIsRefreshing(true);
    
    try {
      const success = await refreshXeroToken();
      
      if (success) {
        await loadStatus();
        return true;
      } else {
        throw new Error('Failed to refresh token');
      }
    } catch (err) {
      const error = err instanceof Error ? err : new Error('Refresh failed');
      setError(error);
      console.error('Token refresh error:', error);
      return false;
    } finally {
      setIsRefreshing(false);
    }
  }, [loadStatus]);
  
  /**
   * Check if token needs refresh (expires in < 10 minutes)
   */
  const needsRefresh = useCallback(() => {
    if (!status.connected || !status.expiresAt) return false;
    
    const expiresAt = new Date(status.expiresAt);
    const now = new Date();
    const minutesUntilExpiry = (expiresAt.getTime() - now.getTime()) / 1000 / 60;
    
    return minutesUntilExpiry < 10;
  }, [status]);
  
  // Load status on mount
  useEffect(() => {
    loadStatus();
  }, [loadStatus]);
  
  // Auto-refresh token if enabled
  useEffect(() => {
    if (!autoRefresh || !status.connected) return;
    
    const interval = setInterval(async () => {
      if (needsRefresh()) {
        console.log('Auto-refreshing Xero token...');
        await refresh();
      }
    }, refreshInterval);
    
    return () => clearInterval(interval);
  }, [autoRefresh, status.connected, refreshInterval, needsRefresh, refresh]);
  
  return {
    // Status
    status,
    isConnected: status.connected,
    organizationName: status.organizationName,
    expiresAt: status.expiresAt,
    scopes: status.scopes,
    
    // Loading states
    isLoading,
    isRefreshing,
    
    // Error
    error,
    
    // Actions
    connect,
    disconnect,
    refresh,
    reload: loadStatus,
    
    // Utils
    needsRefresh: needsRefresh(),
  };
}

export default useXeroConnection;
