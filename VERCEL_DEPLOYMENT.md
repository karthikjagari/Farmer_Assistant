# Vercel Deployment Guide for Farmer Assistance Platform

## ⚠️ Important Pre-Deployment Checklist

### ✅ Completed
- [x] Vercel configuration file (`vercel.json`) created
- [x] API handler (`api/index.py`) created
- [x] Database configuration updated for PostgreSQL
- [x] File upload handling updated for external storage
- [x] Requirements.txt updated with PostgreSQL driver

### ⚠️ Required Before Deployment

#### 1. **Database Setup (CRITICAL)**
   - **SQLite will NOT work on Vercel** (read-only filesystem)
   - You MUST set up a PostgreSQL database:
     - **Option A**: Vercel Postgres (Recommended)
       - Go to your Vercel project dashboard
       - Add "Vercel Postgres" integration
       - It will automatically provide `DATABASE_URL` environment variable
     
     - **Option B**: External PostgreSQL (Supabase, Neon, Railway, etc.)
       - Create a PostgreSQL database
       - Get the connection string
       - Add it as `DATABASE_URL` in Vercel environment variables

#### 2. **File Upload Storage (CRITICAL)**
   - Vercel's filesystem is read-only, so file uploads won't persist
   - You MUST implement external storage:
     - **Option A**: Vercel Blob Storage
     - **Option B**: AWS S3
     - **Option C**: Cloudinary
     - **Option D**: Upload to database as base64 (not recommended for large files)
   
   **Current Status**: File uploads are configured but need external storage implementation

#### 3. **Environment Variables**
   Set these in Vercel Dashboard → Project Settings → Environment Variables:
   
   ```
   SECRET_KEY=your-super-secret-key-here (REQUIRED)
   DATABASE_URL=postgresql://... (REQUIRED - from Vercel Postgres or external)
   MAIL_USERNAME=your-email@gmail.com (REQUIRED for OTP)
   MAIL_PASSWORD=your-app-password (REQUIRED for OTP)
   VERCEL=1 (Optional - automatically set by Vercel)
   ```

#### 4. **Database Migration**
   After deployment, you need to initialize the database:
   - Run database migrations to create tables
   - Create default admin user
   - Create sample topics
   
   **Solution**: Add a migration script or use Flask-Migrate

## 🚀 Deployment Steps

### Step 1: Install Vercel CLI
```bash
npm i -g vercel
```

### Step 2: Login to Vercel
```bash
vercel login
```

### Step 3: Deploy
```bash
cd farmer_assistant
vercel
```

Follow the prompts:
- Set up and deploy? **Yes**
- Which scope? (Select your account)
- Link to existing project? **No** (for first deployment)
- Project name? **farmer-assistance-platform** (or your choice)
- Directory? **./** (current directory)
- Override settings? **No**

### Step 4: Set Environment Variables
1. Go to Vercel Dashboard
2. Select your project
3. Go to Settings → Environment Variables
4. Add all required variables (see above)

### Step 5: Add PostgreSQL Database
1. In Vercel Dashboard → Your Project
2. Go to Storage tab
3. Click "Create Database" → Select "Postgres"
4. This will automatically add `DATABASE_URL` environment variable

### Step 6: Initialize Database
After first deployment, you need to run database initialization:
- Option 1: Use Vercel CLI to run a one-time script
- Option 2: Add an admin route to initialize (remove after first use)
- Option 3: Use Flask-Migrate commands via Vercel CLI

### Step 7: Redeploy
After setting environment variables:
```bash
vercel --prod
```

## 🔧 Post-Deployment Setup

### Initialize Database Tables
Create a one-time initialization script or use Vercel CLI:

```bash
vercel env pull .env.local
# Then run your initialization script
```

### Create Admin User
You'll need to create the admin user after deployment. Options:
1. Add a temporary admin creation route (remove after use)
2. Use Vercel CLI to run a script
3. Manually insert via database client

## ⚠️ Known Issues & Solutions

### Issue 1: Database Connection
- **Problem**: SQLite doesn't work on Vercel
- **Solution**: Use PostgreSQL (Vercel Postgres recommended)

### Issue 2: File Uploads
- **Problem**: Files won't persist on Vercel filesystem
- **Solution**: Implement external storage (S3, Cloudinary, Vercel Blob)

### Issue 3: Session Storage
- **Problem**: Sessions may not persist across serverless functions
- **Solution**: Use database-backed sessions or Redis

### Issue 4: Email Sending
- **Problem**: SMTP might be blocked or slow
- **Solution**: Use SendGrid, Mailgun, or AWS SES

## 📝 Recommended Improvements for Production

1. **File Storage**: Implement Cloudinary or AWS S3 integration
2. **Session Management**: Use Redis or database sessions
3. **Email Service**: Use SendGrid or Mailgun instead of SMTP
4. **Database Migrations**: Set up Flask-Migrate
5. **Error Monitoring**: Add Sentry or similar
6. **CDN**: Use Vercel's CDN for static assets
7. **Caching**: Implement Redis for caching

## 🔍 Testing Before Deployment

1. Test locally with PostgreSQL:
   ```bash
   # Set DATABASE_URL environment variable
   export DATABASE_URL=postgresql://user:pass@host:port/dbname
   python run.py
   ```

2. Test file uploads with external storage mock

3. Test all routes and functionality

## 📚 Additional Resources

- [Vercel Python Documentation](https://vercel.com/docs/concepts/functions/serverless-functions/runtimes/python)
- [Vercel Postgres](https://vercel.com/docs/storage/vercel-postgres)
- [Flask on Vercel](https://vercel.com/guides/deploying-flask-with-vercel)

## 🆘 Troubleshooting

### Deployment Fails
- Check `vercel.json` syntax
- Verify `api/index.py` exists
- Check Python version compatibility

### Database Connection Errors
- Verify `DATABASE_URL` is set correctly
- Check PostgreSQL connection string format
- Ensure database is accessible from Vercel

### File Upload Errors
- Implement external storage (currently placeholder)
- Check file size limits
- Verify CORS settings

---

**Status**: Ready for deployment with PostgreSQL setup required

