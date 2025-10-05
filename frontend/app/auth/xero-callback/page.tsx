/**
 * Xero OAuth Callback Page
 * 
 * Handles the OAuth callback from Xero.
 * Processes authorization code and closes the popup window.
 */

'use client';

import { useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';

export default function XeroCallbackPage() {
  const searchParams = useSearchParams();
  const [status, setStatus] = useState<'processing' | 'success' | 'error'>('processing');
  const [message, setMessage] = useState('Processing authorization...');
  
  useEffect(() => {
    handleCallback();
  }, []);
  
  const handleCallback = async () => {
    try {
      // Get authorization code and state from URL
      const code = searchParams.get('code');
      const state = searchParams.get('state');
      const error = searchParams.get('error');
      
      if (error) {
        throw new Error(error);
      }
      
      if (!code || !state) {
        throw new Error('Missing authorization code or state');
      }
      
      // Verify state matches what we stored
      const storedState = sessionStorage.getItem('xero_oauth_state');
      if (state !== storedState) {
        throw new Error('State mismatch - possible CSRF attack');
      }
      
      // Send authorization code to backend
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_BACKEND_URL}/api/auth/xero/callback?code=${code}&state=${state}`,
        {
          method: 'GET',
          credentials: 'include',
        }
      );
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || 'Failed to complete authorization');
      }
      
      // Success - clean up and notify parent window
      sessionStorage.removeItem('xero_oauth_state');
      setStatus('success');
      setMessage('Successfully connected to Xero!');
      
      // Close window after short delay
      setTimeout(() => {
        window.close();
      }, 2000);
    } catch (err) {
      console.error('Xero callback error:', err);
      setStatus('error');
      setMessage(err instanceof Error ? err.message : 'Authorization failed');
      
      // Close window after longer delay to show error
      setTimeout(() => {
        window.close();
      }, 5000);
    }
  };
  
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center space-y-6">
          {status === 'processing' && (
            <>
              <div className="mx-auto w-16 h-16 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin" />
              
              <div>
                <h2 className="text-2xl font-semibold text-gray-900">
                  Connecting to Xero
                </h2>
                <p className="mt-2 text-gray-600">
                  {message}
                </p>
              </div>
            </>
          )}
          
          {status === 'success' && (
            <>
              <div className="mx-auto w-16 h-16 bg-green-100 rounded-full flex items-center justify-center">
                <svg
                  className="w-8 h-8 text-green-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M5 13l4 4L19 7"
                  />
                </svg>
              </div>
              
              <div>
                <h2 className="text-2xl font-semibold text-gray-900">
                  Connected!
                </h2>
                <p className="mt-2 text-gray-600">
                  {message}
                </p>
                <p className="mt-4 text-sm text-gray-500">
                  This window will close automatically...
                </p>
              </div>
            </>
          )}
          
          {status === 'error' && (
            <>
              <div className="mx-auto w-16 h-16 bg-red-100 rounded-full flex items-center justify-center">
                <svg
                  className="w-8 h-8 text-red-600"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                </svg>
              </div>
              
              <div>
                <h2 className="text-2xl font-semibold text-gray-900">
                  Connection Failed
                </h2>
                <p className="mt-2 text-gray-600">
                  {message}
                </p>
                <p className="mt-4 text-sm text-gray-500">
                  This window will close automatically...
                </p>
              </div>
              
              <button
                onClick={() => window.close()}
                className="
                  w-full px-6 py-3 rounded-lg
                  bg-gray-100 text-gray-700
                  hover:bg-gray-200
                  transition-colors
                  font-medium
                "
              >
                Close Window
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
