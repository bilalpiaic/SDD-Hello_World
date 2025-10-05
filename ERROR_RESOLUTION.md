# Frontend Environment Error - RESOLVED

## Error Details

**Error Message:**
`
Runtime Error
NEXT_PUBLIC_BACKEND_URL is not defined

lib\auth.ts (12:9)
`

**Location:** rontend/lib/auth.ts line 12

## Root Cause

The .env.local file was missing the NEXT_PUBLIC_BACKEND_URL environment variable that the application code requires. The file had NEXT_PUBLIC_API_URL but not NEXT_PUBLIC_BACKEND_URL.

## Resolution Applied

Updated rontend/.env.local to include all required environment variables:

`nv
# Backend API URL
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000
`

## Why This Happened

During initial setup, the .env.local file was created with only NEXT_PUBLIC_API_URL, but the codebase uses NEXT_PUBLIC_BACKEND_URL consistently across:
- lib/auth.ts (NextAuth configuration)
- lib/api-client.ts (API client)
- lib/xero-provider.ts (Xero provider)
- pp/auth/xero/callback/page.tsx (OAuth callback)

## Next Steps

1. **Restart the Next.js development server** to load the new environment variables
2. **Configure Google OAuth credentials** in .env.local (GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)
3. **Ensure backend is running** on http://localhost:8000

## How to Restart Frontend

### Option 1: If running in terminal
Press Ctrl+C to stop the server, then run:
`ash
cd frontend
npm run dev
`

### Option 2: Clean restart
`ash
cd frontend
rm -rf .next
npm run dev
`

## Verification

After restart, the frontend should:
- ✅ Load without runtime errors
- ✅ Successfully connect to backend at http://localhost:8000
- ✅ Show login page (though Google OAuth won't work until credentials are configured)

## Configuration Status

| Component | Status | Notes |
|-----------|--------|-------|
| NEXT_PUBLIC_BACKEND_URL | ✅ Fixed | Now defined in .env.local |
| NEXT_PUBLIC_API_URL | ✅ Present | Already existed |
| NEXTAUTH_URL | ✅ Present | Already existed |
| NEXTAUTH_SECRET | ⚠️ Dev Secret | Change in production |
| GOOGLE_CLIENT_ID | ❌ Empty | Requires user configuration |
| GOOGLE_CLIENT_SECRET | ❌ Empty | Requires user configuration |

## Additional Recommendations

1. **Backend .env**: Ensure backend also has matching Google OAuth credentials
2. **Testing**: Once OAuth is configured, test the complete authentication flow
3. **Production**: Use strong secrets and HTTPS URLs before deployment
