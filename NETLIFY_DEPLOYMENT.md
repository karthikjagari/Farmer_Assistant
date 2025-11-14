# Netlify Deployment Guide – Farmer Assistance Platform

This project can be deployed to Netlify by running the Flask app inside a Netlify Function. The steps below assume you already have a Netlify account and the Netlify CLI installed.

---

## 1. Netlify Project Setup

1. Install the Netlify CLI if you have not already:
   ```bash
   npm install -g netlify-cli
   ```
2. Login:
   ```bash
   netlify login
   ```
3. Inside the repository, run the initial setup:
   ```bash
   netlify init
   ```
   - Select “Create & configure a new site”.
   - Choose your team.
   - Provide a site name (or let Netlify generate one).
   - Accept the defaults for the build command and publish directory. The `netlify.toml` we added contains the authoritative values.

---

## 2. Environment Variables

In the Netlify Dashboard → Site Settings → Environment variables, add:

| Key | Value |
| --- | --- |
| `SECRET_KEY` | Strong random string |
| `DATABASE_URL` | PostgreSQL connection string (e.g. from Neon/Supabase) |
| `MAIL_USERNAME` | SMTP username (Gmail address or provider account) |
| `MAIL_PASSWORD` | SMTP App password / API key |
| `INIT_DB_KEY` | Key that protects `/api/init-db` route (optional but recommended) |

> **Note**: SQLite is not supported in Netlify Functions. You must supply a PostgreSQL database via `DATABASE_URL`.

---

## 3. Storage & File Uploads

Netlify Functions run on an ephemeral filesystem. To keep file uploads working:

- Configure an external storage service (S3, Cloudinary, Supabase Storage, etc.).
- Set the credentials/secrets for that service as environment variables.
- Update the upload logic in `app.py` to use the external storage backend when `os.getenv("NETLIFY")` is truthy.

Until that is implemented, uploads will not persist after each invocation.

---

## 4. Deploy

Deploying via CLI:

```bash
netlify deploy --build   # For preview (requires confirmation of URL)
netlify deploy --build --prod  # For production
```

The `--build` flag ensures Netlify runs the build defined in `netlify.toml`:
- Installs Python dependencies
- Packages the Netlify Function located at `netlify/functions/farmer_app.py`
- Applies the redirect so all requests route to the Flask app inside the function

---

## 5. Database Initialization

After the first deploy:

1. Call the `/api/init-db` endpoint once to create tables, admin user, and sample topics.
   ```bash
   curl -X POST https://<your-site>.netlify.app/api/init-db \
     -H "Content-Type: application/json" \
     -H "X-Init-Key: <INIT_DB_KEY>"
   ```
2. Remove or protect the endpoint once initialization is complete.

---

## 6. Local Testing with Netlify CLI

You can run the Netlify dev server locally to mimic production:

```bash
netlify dev
```

This command:
- Spins up Netlify dev server
- Proxies routes through the redirect rules
- Serves the serverless function using the same handler (`farmer_app`), so you can verify behavior before deploying

---

## 7. Troubleshooting

| Symptom | Possible Cause | Fix |
| --- | --- | --- |
| 502 or 500 errors | Missing dependencies in function bundle | Ensure `serverless-wsgi` is installed and keep `netlify/functions/requirements.txt` synced with root requirements |
| “No module named app” | Project files not bundled into function | Verify `included_files` array in `netlify.toml` contains `app.py`, `templates/**`, etc. |
| Uploads disappear | Using local filesystem | Implement external object storage |
| DB errors | `DATABASE_URL` not set or wrong | Double-check env vars in Netlify dashboard |

---

With these changes, every request hits the Netlify Function (`/.netlify/functions/farmer_app`) which runs the Flask application through `serverless-wsgi`, preserving the same routes and behavior you use locally.


