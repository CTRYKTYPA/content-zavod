# TikTok Review Backend

This folder now contains two layers:

- Static review pack for GitHub Pages
- Deployable backend review app for TikTok OAuth and callback flow

## What is real

The backend can do these TikTok review-critical pieces when you provide credentials:

- Start OAuth with a real `/login` route
- Build a PKCE authorization URL
- Receive TikTok callback on `/callback`
- Exchange `code` for tokens
- Query `creator_info`
- Render a server-side dashboard on `/app`
- Expose a simple publish/status API for the review demo

## What is still demo-only

- Final publish request is simulated by `/api/publish`
- Status progression is simulated by `/api/status/{publish_id}`

This is intentional until you decide to wire real posting endpoints and production hosting.

## Quick start

1. Copy `.env.example` to `.env`
2. Fill:
   - `TIKTOK_CLIENT_KEY`
   - `TIKTOK_CLIENT_SECRET`
   - `TIKTOK_REVIEW_BASE_URL`
   - `TIKTOK_REVIEW_REDIRECT_URI`
3. Run:

```powershell
cd d:\PythonProjects\content-zavod-next\tiktok-review-site
..\.venv\Scripts\python.exe review_backend.py
```

If your local virtualenv path differs, use your Python executable.

## Routes

- `/` static landing
- `/auth.html` static review auth page
- `/callback.html` static callback page
- `/app.html` static dashboard page
- `/health` backend health check
- `/login` real OAuth entrypoint
- `/callback` real OAuth callback handler
- `/app` server-rendered dashboard
- `/api/publish` demo publish request endpoint
- `/api/status/{publish_id}` demo status endpoint

## Recording path for strongest review package

1. Open static landing
2. Show privacy and terms
3. Open backend `/login`
4. Complete TikTok auth
5. Show backend `/callback`
6. Show backend `/app`
7. Edit caption/hashtags
8. Confirm publish
9. Show returned status
