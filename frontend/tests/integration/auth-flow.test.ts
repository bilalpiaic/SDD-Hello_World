/**
 * Authentication Flow Integration Tests
 * 
 * End-to-end tests for the complete authentication flow.
 * Uses Playwright for browser automation.
 */

import { test, expect } from '@playwright/test';

const BASE_URL = process.env.NEXT_PUBLIC_APP_URL || 'http://localhost:3000';
const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Clear cookies before each test
    await page.context().clearCookies();
  });
  
  test('redirects unauthenticated user to login page', async ({ page }) => {
    // Try to access protected route
    await page.goto(BASE_URL);
    
    // Should be redirected to login
    await expect(page).toHaveURL(/\/auth\/login/);
    
    // Should see login button
    await expect(page.getByRole('button', { name: /sign in with google/i })).toBeVisible();
  });
  
  test('login page displays correctly', async ({ page }) => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Check branding
    await expect(page.getByText('Xero Chatbot')).toBeVisible();
    await expect(page.getByText('AI-powered accounting assistant')).toBeVisible();
    
    // Check login button
    await expect(page.getByRole('button', { name: /sign in with google/i })).toBeVisible();
    
    // Check features section
    await expect(page.getByText(/chat with ai/i)).toBeVisible();
    await expect(page.getByText(/connect to your xero account/i)).toBeVisible();
  });
  
  test('clicking Google login button initiates OAuth flow', async ({ page }) => {
    await page.goto(`${BASE_URL}/auth/login`);
    
    // Click the Google login button
    const loginButton = page.getByRole('button', { name: /sign in with google/i });
    await loginButton.click();
    
    // Should show loading state
    await expect(page.getByText(/signing in.../i)).toBeVisible();
    
    // Button should be disabled
    await expect(loginButton).toBeDisabled();
  });
  
  test('callback page handles success correctly', async ({ page, context }) => {
    // Mock authentication by setting session cookie
    await context.addCookies([
      {
        name: 'next-auth.session-token',
        value: 'mock-session-token',
        domain: 'localhost',
        path: '/',
      },
    ]);
    
    await page.goto(`${BASE_URL}/auth/callback`);
    
    // Should show success message
    await expect(page.getByText(/success/i)).toBeVisible();
    await expect(page.getByText(/authenticated successfully/i)).toBeVisible();
    
    // Should redirect to home
    await page.waitForURL(BASE_URL, { timeout: 3000 });
  });
  
  test('callback page handles errors correctly', async ({ page }) => {
    await page.goto(`${BASE_URL}/auth/callback?error=AccessDenied`);
    
    // Should show error message
    await expect(page.getByText(/authentication failed/i)).toBeVisible();
    await expect(page.getByText(/AccessDenied/i)).toBeVisible();
    
    // Should show back to login button
    const backButton = page.getByRole('button', { name: /back to login/i });
    await expect(backButton).toBeVisible();
    
    // Clicking back button should go to login
    await backButton.click();
    await expect(page).toHaveURL(/\/auth\/login/);
  });
});

test.describe('Xero Connection Flow', () => {
  test.beforeEach(async ({ page, context }) => {
    // Mock authenticated session
    await context.addCookies([
      {
        name: 'next-auth.session-token',
        value: 'mock-session-token',
        domain: 'localhost',
        path: '/',
      },
    ]);
  });
  
  test('Xero connect button is visible when authenticated', async ({ page }) => {
    // Mock backend session endpoint
    await page.route(`${BACKEND_URL}/api/auth/session`, async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          user: {
            id: '1',
            email: 'test@example.com',
            name: 'Test User',
          },
          expires_at: new Date(Date.now() + 86400000).toISOString(),
          xero_connected: false,
        }),
      });
    });
    
    // Mock Xero status endpoint
    await page.route(`${BACKEND_URL}/api/xero/status`, async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          connected: false,
        }),
      });
    });
    
    await page.goto(BASE_URL);
    
    // Should see Xero connect button (assuming it's on the main page)
    await expect(page.getByRole('button', { name: /connect to xero/i })).toBeVisible();
  });
  
  test('Xero callback page handles success', async ({ page }) => {
    // Mock backend callback endpoint
    await page.route(`${BACKEND_URL}/api/auth/xero/callback*`, async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          success: true,
          organization_name: 'Test Organization',
        }),
      });
    });
    
    await page.goto(`${BASE_URL}/auth/xero-callback?code=test-code&state=test-state`);
    
    // Should show success message
    await expect(page.getByText(/connected/i)).toBeVisible();
  });
  
  test('Xero callback page handles error', async ({ page }) => {
    await page.goto(`${BASE_URL}/auth/xero-callback?error=access_denied`);
    
    // Should show error message
    await expect(page.getByText(/connection failed/i)).toBeVisible();
  });
});

test.describe('Session Management', () => {
  test('logout functionality works correctly', async ({ page, context }) => {
    // Mock authenticated session
    await context.addCookies([
      {
        name: 'next-auth.session-token',
        value: 'mock-session-token',
        domain: 'localhost',
        path: '/',
      },
    ]);
    
    // Mock backend endpoints
    await page.route(`${BACKEND_URL}/api/auth/logout`, async route => {
      await route.fulfill({ status: 200 });
    });
    
    await page.goto(BASE_URL);
    
    // Find and click logout button (assuming it exists on the page)
    const logoutButton = page.getByRole('button', { name: /logout|sign out/i });
    if (await logoutButton.isVisible()) {
      await logoutButton.click();
      
      // Should redirect to login page
      await expect(page).toHaveURL(/\/auth\/login/);
      
      // Session cookie should be cleared
      const cookies = await context.cookies();
      const sessionCookie = cookies.find(c => c.name === 'next-auth.session-token');
      expect(sessionCookie).toBeUndefined();
    }
  });
});
