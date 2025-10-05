/**
 * Xero Connect Button Component
 * 
 * Allows users to connect/disconnect their Xero account.
 * Shows connection status and organization info when connected.
 */

'use client';

import { useState, useEffect } from 'react';
import {
  connectToXero,
  disconnectFromXero,
  checkConnectionStatus,
  type XeroConnectionStatus,
} from '@/lib/xero-provider';

interface XeroConnectButtonProps {
  onConnectionChange?: (connected: boolean) => void;
  className?: string;
}

export default function XeroConnectButton({
  onConnectionChange,
  className = '',
}: XeroConnectButtonProps) {
  const [status, setStatus] = useState<XeroConnectionStatus>({ connected: false });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  // Check connection status on mount
  useEffect(() => {
    loadStatus();
  }, []);
  
  const loadStatus = async () => {
    try {
      const currentStatus = await checkConnectionStatus();
      setStatus(currentStatus);
      onConnectionChange?.(currentStatus.connected);
    } catch (err) {
      console.error('Failed to check Xero status:', err);
    }
  };
  
  const handleConnect = async () => {
    setIsLoading(true);
    setError(null);
    
    try {
      const success = await connectToXero();
      
      if (success) {
        await loadStatus();
      } else {
        setError('Failed to connect to Xero');
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Connection failed';
      setError(message);
      console.error('Xero connection error:', err);
    } finally {
      setIsLoading(false);
    }
  };
  
  const handleDisconnect = async () => {
    if (!confirm('Are you sure you want to disconnect from Xero?')) {
      return;
    }
    
    setIsLoading(true);
    setError(null);
    
    try {
      await disconnectFromXero();
      setStatus({ connected: false });
      onConnectionChange?.(false);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Disconnection failed';
      setError(message);
      console.error('Xero disconnection error:', err);
    } finally {
      setIsLoading(false);
    }
  };
  
  if (status.connected) {
    return (
      <div className={`space-y-2 ${className}`}>
        <div className="flex items-center gap-3 px-4 py-3 bg-green-50 border border-green-200 rounded-lg">
          <div className="flex-shrink-0 w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-green-900">
              Connected to Xero
            </p>
            {status.organizationName && (
              <p className="text-xs text-green-700 truncate">
                {status.organizationName}
              </p>
            )}
          </div>
          <button
            onClick={handleDisconnect}
            disabled={isLoading}
            className="
              px-3 py-1 text-sm
              bg-white text-red-600
              border border-red-300
              rounded-md
              hover:bg-red-50
              disabled:opacity-50 disabled:cursor-not-allowed
              transition-colors
            "
          >
            {isLoading ? 'Disconnecting...' : 'Disconnect'}
          </button>
        </div>
        
        {error && (
          <p className="text-sm text-red-600 px-4">
            {error}
          </p>
        )}
      </div>
    );
  }
  
  return (
    <div className={`space-y-2 ${className}`}>
      <button
        onClick={handleConnect}
        disabled={isLoading}
        className="
          flex items-center justify-center gap-3
          px-6 py-3 w-full rounded-lg
          bg-[#13B5EA] text-white
          hover:bg-[#0E8FB8]
          disabled:opacity-50 disabled:cursor-not-allowed
          transition-all duration-200
          font-medium
          shadow-sm hover:shadow-md
        "
        aria-label="Connect to Xero"
      >
        {isLoading ? (
          <>
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            <span>Connecting...</span>
          </>
        ) : (
          <>
            <svg
              className="w-6 h-6"
              viewBox="0 0 24 24"
              fill="currentColor"
              aria-hidden="true"
            >
              <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
            </svg>
            <span>Connect to Xero</span>
          </>
        )}
      </button>
      
      {error && (
        <p className="text-sm text-red-600 text-center px-4">
          {error}
        </p>
      )}
      
      <p className="text-xs text-gray-500 text-center px-4">
        Connect your Xero account to enable accounting features
      </p>
    </div>
  );
}
