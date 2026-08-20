# Context Chat — Secure AI Chatbot

Context Chat is a minimal, full-stack AI chatbot. A vanilla JavaScript frontend maintains the conversation history, while a Node.js and Express backend sends that history to OpenRouter. The browser never receives the provider credential.

## What I Built

The implementation includes a responsive chat interface, a `POST /chat` backend route, session-level conversation context, provider error handling, message validation, a health endpoint, and static hosting of the frontend from the backend process.

## API and Model

**API:** OpenRouter Chat Completions API.  
**Model:** `openai/gpt-4o-mini`.  
**Request shape:** `{ "messages": [{ "role": "user", "content": "..." }] }`. The frontend sends the complete conversation array on every request, so follow-up questions retain context.

## Why the API Call Runs on the Backend

The API key is stored in `backend/.env` and read only by `process.env.OPENROUTER_API_KEY`. If the key were placed in frontend JavaScript, anyone could open browser DevTools or inspect the shipped bundle and copy it, so the frontend calls only the local `/chat` proxy.

## Fallback Provider

If OpenRouter credits are unavailable, the fallback is Google Gemini. The two code changes are to replace the OpenRouter base URL with `https://generativelanguage.googleapis.com/v1beta/openai/` and change `OPENROUTER_MODEL` to a Gemini-compatible model such as `gemini-1.5-flash`; the frontend and message-history plumbing remain unchanged.

## Architecture

```text
User → frontend/index.html + script.js → backend/server.js → OpenRouter
                                             ↑
                          OPENROUTER_API_KEY stays in backend/.env
```

## Run Locally

```bash
cd backend
npm install
cp .env.example .env
# Add a real OPENROUTER_API_KEY to .env
npm start
```

Open `http://localhost:3000`. The backend also serves the frontend, so no separate frontend server is required. The health check is available at `GET /health`.

## Configuration

Copy `backend/.env.example` to `backend/.env`. Set `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `PORT`, and `APP_URL`. The `.env` file is ignored by Git; only placeholders are committed.

## Deployment

For Render, use `cd backend && npm install` as the build command and `cd backend && npm start` as the start command. Add `OPENROUTER_API_KEY`, `OPENROUTER_MODEL`, `PORT`, and `APP_URL` in the service environment. Because the backend serves `frontend/`, one deployed service provides both the UI and `/chat` API.

## Live Deployment

**Frontend and backend:** https://3100-ijht42efkm8olqr1lnmhy-2f5d8a99.sg1.manus.computer

This sandbox demo is running without a provider credential, so `/health` and the UI are live while `/chat` correctly returns a configuration error until the deployer supplies `OPENROUTER_API_KEY`. A production deployment should add that secret through the host’s environment settings, never to frontend code.

## Submission Artifacts

The public pull request contains the implementation and this README. The public video walkthrough demonstrates the live chat flow, conversation context, backend-only key usage, and these three README decisions.
