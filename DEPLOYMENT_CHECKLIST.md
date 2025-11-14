# 🚀 Vercel Deployment Checklist

## ✅ Pre-Deployment Status

### Code Configuration
- [x] `vercel.json` created and configured
- [x] `api/index.py` handler created
- [x] Database configuration updated for PostgreSQL
- [x] File upload handling updated for external storage
- [x] Requirements.txt includes PostgreSQL driver
- [x] Database initialization endpoint added (`/api/init-db`)

### ⚠️ CRITICAL: Required Before Deployment

#### 1. Database Setup (MUST DO)
- [ ] **Set up PostgreSQL database**
  - Option A: Use Vercel Postgres (Recommended)
    - Go to Vercel Dashboard → Your Project → Storage
    - Click "Create Database" → Select "Postgres"
    - This automatically sets `DATABASE_URL`
  
  - Option B: Use external PostgreSQL
    - Create database on Supabase, Neon, Railway, etc.
    - Get connection string
    - Add as `DATABASE_URL` in Vercel environment variables

#### 2. Environment Variables (MUST SET)
Set these in Vercel Dashboard → Settings → Environment Variables:

- [ ] `SECRET_KEY` - A strong random secret key
  ```bash
  # Generate with: python -c "import secrets; print(secrets.token_hex(32))"
  ```

- [ ] `DATABASE_URL` - PostgreSQL connection string
  - Automatically set if using Vercel Postgres
  - Format: `postgresql://user:password@host:port/database`

- [ ] `MAIL_USERNAME` - Your email for OTP sending
  - Example: `your-email@gmail.com`

- [ ] `MAIL_PASSWORD` - App password (not regular password)
  - For Gmail: Generate app password in Google Account settings

- [ ] `INIT_DB_KEY` (Optional) - Secret key for database initialization
  - Used to protect `/api/init-db` endpoint
  - Default: `change-this-key` (CHANGE THIS!)

#### 3. File Upload Storage (IMPORTANT)
- [ ] **Implement external storage for file uploads**
  - Current code has placeholder for external storage
  - Options:
    - Vercel Blob Storage
    - AWS S3
    - Cloudinary
    - Upload to database as base64 (small files only)
  
  **Note**: Without this, file uploads won't work on Vercel!

## 📋 Deployment Steps

### Step 1: Install Vercel CLI
```bash
npm install -g vercel
```

### Step 2: Login
```bash
vercel login
```

### Step 3: Navigate to Project
```bash
cd farmer_assistant
```

### Step 4: Deploy
```bash
vercel
```

Follow prompts:
- Set up and deploy? → **Yes**
- Which scope? → Select your account
- Link to existing project? → **No** (first time)
- Project name? → `farmer-assistance-platform` (or your choice)
- Directory? → `./`
- Override settings? → **No**

### Step 5: Set Environment Variables
1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Select your project
3. Go to **Settings** → **Environment Variables**
4. Add all required variables (see above)

### Step 6: Add PostgreSQL Database
1. In Vercel Dashboard → Your Project
2. Go to **Storage** tab
3. Click **"Create Database"** → Select **"Postgres"**
4. Database will be created and `DATABASE_URL` will be set automatically

### Step 7: Initialize Database
After deployment, call the initialization endpoint:

```bash
# Set your INIT_DB_KEY first in Vercel environment variables
curl -X POST https://your-app.vercel.app/api/init-db \
  -H "X-Init-Key: your-init-key-here" \
  -H "Content-Type: application/json"
```

Or use Postman/Thunder Client:
- URL: `https://your-app.vercel.app/api/init-db`
- Method: POST
- Headers: `X-Init-Key: your-init-key-here`

### Step 8: Production Deployment
```bash
vercel --prod
```

## 🔍 Post-Deployment Verification

- [ ] Visit your deployed URL
- [ ] Test homepage loads
- [ ] Test user registration
- [ ] Test OTP verification (check email)
- [ ] Test login
- [ ] Test query submission
- [ ] Test expert dashboard
- [ ] Test admin dashboard
- [ ] **Change admin password** (from default `admin123`)

## ⚠️ Security Checklist

- [ ] Changed `INIT_DB_KEY` from default
- [ ] Changed admin password from default
- [ ] Removed or protected `/api/init-db` endpoint after initialization
- [ ] Set strong `SECRET_KEY`
- [ ] Verified environment variables are set correctly
- [ ] Checked that sensitive data is not in code

## 🐛 Troubleshooting

### Database Connection Errors
- Verify `DATABASE_URL` is set correctly
- Check PostgreSQL connection string format
- Ensure database is accessible from Vercel

### File Upload Errors
- Implement external storage (currently placeholder)
- Check file size limits
- Verify CORS settings

### Email Not Sending
- Verify `MAIL_USERNAME` and `MAIL_PASSWORD` are correct
- For Gmail, use App Password (not regular password)
- Check email service provider settings

### Deployment Fails
- Check `vercel.json` syntax
- Verify `api/index.py` exists
- Check Python version compatibility
- Review build logs in Vercel dashboard

## 📝 Quick Reference

### Default Admin Credentials (After Init)
- Email: `admin@farmerassistant.com`
- Password: `admin123`
- **⚠️ CHANGE THESE IMMEDIATELY!**

### Important URLs
- Homepage: `https://your-app.vercel.app/`
- Admin Dashboard: `https://your-app.vercel.app/dashboard`
- Init DB: `https://your-app.vercel.app/api/init-db` (POST)

### Environment Variables Summary
```
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://... (auto-set with Vercel Postgres)
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
INIT_DB_KEY=your-secret-init-key
```

---

**Status**: Ready for deployment after completing the checklist above!

