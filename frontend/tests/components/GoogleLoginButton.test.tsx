/**
 * GoogleLoginButton Component Tests
 * 
 * Tests for the Google login button component.
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { signIn } from 'next-auth/react';
import GoogleLoginButton from '@/components/auth/GoogleLoginButton';

// Mock next-auth
vi.mock('next-auth/react', () => ({
  signIn: vi.fn(),
}));

describe('GoogleLoginButton', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });
  
  it('renders the button with correct text', () => {
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button', { name: /sign in with google/i });
    expect(button).toBeDefined();
    expect(button.textContent).toContain('Sign in with Google');
  });
  
  it('displays Google logo SVG', () => {
    render(<GoogleLoginButton />);
    
    const svg = screen.getByRole('button').querySelector('svg');
    expect(svg).toBeDefined();
  });
  
  it('calls signIn when clicked', async () => {
    const mockSignIn = vi.mocked(signIn);
    mockSignIn.mockResolvedValue(undefined as any);
    
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button', { name: /sign in with google/i });
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(mockSignIn).toHaveBeenCalledWith('google', {
        callbackUrl: '/',
        redirect: true,
      });
    });
  });
  
  it('uses custom callback URL when provided', async () => {
    const mockSignIn = vi.mocked(signIn);
    mockSignIn.mockResolvedValue(undefined as any);
    
    render(<GoogleLoginButton callbackUrl="/dashboard" />);
    
    const button = screen.getByRole('button', { name: /sign in with google/i });
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(mockSignIn).toHaveBeenCalledWith('google', {
        callbackUrl: '/dashboard',
        redirect: true,
      });
    });
  });
  
  it('shows loading state when clicked', async () => {
    const mockSignIn = vi.mocked(signIn);
    mockSignIn.mockImplementation(() => new Promise(() => {})); // Never resolves
    
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button');
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(button.textContent).toContain('Signing in...');
      expect(button).toHaveProperty('disabled', true);
    });
  });
  
  it('disables button during loading', async () => {
    const mockSignIn = vi.mocked(signIn);
    mockSignIn.mockImplementation(() => new Promise(() => {}));
    
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button');
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(button).toHaveProperty('disabled', true);
    });
  });
  
  it('applies custom className', () => {
    render(<GoogleLoginButton className="custom-class" />);
    
    const button = screen.getByRole('button');
    expect(button.className).toContain('custom-class');
  });
  
  it('handles sign-in errors gracefully', async () => {
    const mockSignIn = vi.mocked(signIn);
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    mockSignIn.mockRejectedValue(new Error('Sign-in failed'));
    
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button');
    fireEvent.click(button);
    
    await waitFor(() => {
      expect(consoleError).toHaveBeenCalledWith('Login failed:', expect.any(Error));
    });
    
    // Button should be enabled again after error
    await waitFor(() => {
      expect(button).toHaveProperty('disabled', false);
    });
    
    consoleError.mockRestore();
  });
  
  it('is accessible with proper aria-label', () => {
    render(<GoogleLoginButton />);
    
    const button = screen.getByRole('button', { name: /sign in with google/i });
    expect(button).toHaveProperty('ariaLabel', 'Sign in with Google');
  });
});
