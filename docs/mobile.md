# Using the app from your phone

## 1. Deploy the frontend to Firebase Hosting

One-time setup:

1. Create a project at https://console.firebase.google.com (Hosting is free on the Spark plan).
2. Put its ID in `.firebaserc`.
3. Manual deploy: `npm i -g firebase-tools && firebase login && make deploy`.

Automatic deploys from GitHub (every push to `main` touching `frontend/`, preview URLs on PRs):

1. `firebase init hosting:github` **or** create a service account key in
   Google Cloud → IAM → Service accounts (role *Firebase Hosting Admin*).
2. In GitHub → Settings → Secrets and variables → Actions:
   - Secret `FIREBASE_SERVICE_ACCOUNT` = the JSON key.
   - Variable `FIREBASE_PROJECT_ID` = your project ID.

Your app will be at `https://<project-id>.web.app`.

## 2. Expose the backend over HTTPS

The PWA is served over HTTPS, so the backend must be HTTPS too. Easiest options:

- **Tailscale** (private, recommended): install on PC and phone, then
  `tailscale serve --bg 8000` → `https://<pc>.<tailnet>.ts.net`.
- **Cloudflare Tunnel** (public URL): `cloudflared tunnel --url http://localhost:8000`.
  Set `GA_API_TOKEN` if you do this.

Then add the Firebase URL to `GA_CORS_ORIGINS` in `backend/.env` and restart the API.

## 3. Install on the phone

Open `https://<project-id>.web.app`, go to ⚙️ Ajustes, enter the backend URL (and token), then
"Add to Home Screen" (Safari) / "Install app" (Chrome).
