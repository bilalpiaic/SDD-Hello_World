/**
 * Google OAuth Callback Page
 * 
 * Handles the OAuth callback from Google.
 * Shows loading state and redirects to home on success.
 */

'use client';

import { useEffect, useState } from 'react';
import { useSearchParams, useRouter } from 'next/navigation';
import { useSession } from 'next-auth/react';

export default function OAuthCallbackPage() {
  const searchParams = useSearchParams();
  const router = useRouter();
  const { data: session, status } = useSession();
  const [error, setError] = useState<string | null>(null);
  
  useEffect(() => {
    // Check for error in URL params
    const errorParam = searchParams.get('error');
    if (errorParam) {
      setError(decodeURIComponent(errorParam));
      return;
    }
    
    // Wait for session to be established
    if (status === 'authenticated') {
      // Redirect to home after short delay
      setTimeout(() => {
        router.push('/');
      }, 1500);
    } else if (status === 'unauthenticated') {
      setError('Authentication failed. Please try again.');
    }
  }, [status, searchParams, router]);
  
  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
        <div className="max-w-md w-full">
          <div className="bg-white rounded-2xl shadow-xl p-8 text-center space-y-6">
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
                Authentication Failed
              </h2>
              <p className="mt-2 text-gray-600">
                {error}
              </p>
            </div>
            
            <button
              onClick={() => router.push('/auth/login')}
              className="
                w-full px-6 py-3 rounded-lg
                bg-indigo-600 text-white
                hover:bg-indigo-700
                transition-colors
                font-medium
              "
            >
              Back to Login
            </button>
          </div>
        </div>
      </div>
    );
  }
  
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="max-w-md w-full">
        <div className="bg-white rounded-2xl shadow-xl p-8 text-center space-y-6">
          {status === 'authenticated' ? (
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
                  Success!
                </h2>
                <p className="mt-2 text-gray-600">
                  You&apos;ve been authenticated successfully.
                </p>
              </div>
              
              <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                <div className="w-5 h-5 border-2 border-indigo-600 border-t-transparent rounded-full animate-spin" />
                <span>Redirecting...</span>
              </div>
            </>
          ) : (
            <>
              <div className="mx-auto w-16 h-16 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
              
              <div>
                <h2 className="text-2xl font-semibold text-gray-900">
                  Completing Sign In
                </h2>
                <p className="mt-2 text-gray-600">
                  Please wait while we verify your credentials...
                </p>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
