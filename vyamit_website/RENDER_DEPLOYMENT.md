# Vyamit Website - Render Deployment Guide (Monorepo Setup)

This guide will walk you through deploying the Vyamit AI website from the manthan_hack monorepo to Render as a static site. .

## 📦 Repository Structure

```
manthan_hack/                           # Main repository
├── backend_app/                        # Backend application
├── frontend_mobileapp/                 # Mobile app
├── vyamit_website/                     # Website (this will be deployed)
│   ├── src/
│   ├── public/
│   ├── package.json
│   ├── render.yaml                     # Render configuration
│   └── ...
└── .git/                               # Main git repository
```

**GitHub Repository:** `https://github.com/haarsh12/vyamit_ai_sih_2026.git`

## Prerequisites

- [x] Monorepo structure (manthan_hack)
- [x] vyamit_website is a subfolder (not a separate git repo)
- [x] Build command: `npm ci && npm run build`
- [x] Output directory: `./dist`
- [ ] GitHub repository pushed with vyamit_website folder
- [ ] Render account (free tier works fine)

## Step-by-Step Deployment Instructions

### 1. Commit vyamit_website to Main Repository

The vyamit_website folder is now part of the manthan_hack monorepo:

```bash
# Navigate to main repository
cd d:\manthan_hack

# Add vyamit_website folder to git
git add vyamit_website/

# Commit the website
git commit -m "Add vyamit_website for Render deployment"

# Push to main branch
git push origin main
```

### 2. Create a Render Account

1. Go to [render.com](https://render.com)
2. Click **"Get Started for Free"**
3. Sign up with GitHub (recommended) or email

### 3. Deploy Your Static Site from Monorepo

#### Option A: Using render.yaml (Automatic - Recommended)

Your project has a `render.yaml` configuration file configured for monorepo deployment!

1. **In Render Dashboard:**
   - Click **"New +"** → **"Blueprint"**
   - Connect your GitHub repository: `haarsh12/vyamit_ai_sih_2026`
   - Render will automatically detect the `vyamit_website/render.yaml` file
   - The `rootDir: vyamit_website` setting tells Render to build from that subfolder
   - Click **"Apply"**
   
2. **Wait for deployment:**
   - Render will automatically build and deploy your site
   - Build time: ~2-5 minutes
   - You'll get a URL like: `https://vyamit-ai-website.onrender.com`

#### Option B: Manual Setup (Alternative)

If you prefer to set up manually:

1. **In Render Dashboard:**
   - Click **"New +"** → **"Static Site"**
   
2. **Connect Repository:**
   - Select your GitHub repository: `haarsh12/vyamit_ai_sih_2026`
   - Click **"Connect"**

3. **Configure Build Settings:**
   - **Name:** `vyamit-ai-website` (or any name you prefer)
   - **Branch:** `main`
   - **Root Directory:** `vyamit_website` (IMPORTANT for monorepo!)
   - **Build Command:** `npm ci && npm run build`
   - **Publish Directory:** `dist`
   
4. **Advanced Settings (optional):**
   - **Auto-Deploy:** Yes (recommended - deploys on every push to main)
   - **Pull Request Previews:** Yes (optional - creates preview URLs for PRs)

5. **Click "Create Static Site"**

### 4. Configure Custom Domain (Optional)

If you have a custom domain:

1. In your Render dashboard, go to your site
2. Click **"Settings"** → **"Custom Domains"**
3. Click **"Add Custom Domain"**
4. Enter your domain (e.g., `vyamit.ai` or `www.vyamit.ai`)
5. Add the DNS records shown by Render to your domain registrar
6. Wait for DNS propagation (can take up to 48 hours)

### 5. Environment Variables (If Needed)

If your app requires environment variables:

1. In Render dashboard → Your site → **"Environment"**
2. Add variables in **"Environment Variables"** section
3. Format: `KEY = value`
4. Example variables you might need:
   - `NODE_ENV = production`
   - `VITE_API_URL = https://your-api.com`

**Note:** Vite requires environment variables to be prefixed with `VITE_` to be exposed to the client.

### 6. Monitor Your Deployment

1. **Build Logs:**
   - Click on your site → **"Logs"** tab
   - Watch the build process in real-time
   
2. **Build Status:**
   - Green check = successful
   - Red X = failed (check logs for errors)

### 7. Automatic Redeployments

With the current setup:
- Every push to `main` branch triggers a new deployment
- Build takes ~2-5 minutes
- Zero downtime during deployment

## Project Structure (For Reference)

```
manthan_hack/                           # GitHub: haarsh12/vyamit_ai_sih_2026
├── backend_app/                        # Backend FastAPI application
├── frontend_mobileapp/                 # Flutter mobile app
├── vyamit_website/                     # Website (deployed to Render)
│   ├── dist/                           # Build output (not in git)
│   ├── node_modules/                   # Dependencies (not in git)
│   ├── public/                         # Static assets
│   ├── src/                            # Source code
│   ├── .gitignore                      # Git ignore rules
│   ├── render.yaml                     # Render configuration
│   ├── package.json                    # Dependencies and scripts
│   └── vite.config.ts                  # Vite configuration
└── .git/                               # Main repository git folder
```

## Troubleshooting

### Build Fails

**Problem:** Build command fails
**Solution:** 
- Check the build logs in Render
- Try building locally: `npm ci && npm run build`
- Ensure all dependencies are in `package.json`

### 404 on Page Refresh

**Problem:** Direct URLs or page refresh returns 404
**Solution:** 
- Already handled! The `render.yaml` includes routing rules:
  ```yaml
  routes:
    - type: rewrite
      source: /*
      destination: /index.html
  ```

### Slow Initial Load

**Problem:** First visit is slow
**Solution:**
- Render's free tier spins down after inactivity
- Consider upgrading to a paid plan for always-on hosting
- Alternatively, use a service like [UptimeRobot](https://uptimerobot.com/) to ping your site

### Build Takes Too Long

**Problem:** Build timeout
**Solution:**
- Optimize dependencies
- Use `npm ci` instead of `npm install` (already configured)
- Consider upgrading Render plan if needed

## Post-Deployment Checklist

- [ ] Site is accessible at Render URL
- [ ] All pages load correctly
- [ ] Images and assets load properly
- [ ] Navigation works (no 404s on direct URLs)
- [ ] Mobile responsive design works
- [ ] Forms submit correctly (if applicable)
- [ ] API calls work (if applicable)
- [ ] Analytics tracking works (Vercel Analytics/Speed Insights)
- [ ] SEO meta tags are present
- [ ] SSL certificate is active (automatic on Render)

## Useful Commands

```bash
# Local development
npm run dev

# Local production build
npm run build

# Preview production build locally
npm run preview

# Check for errors
npm run lint
```

## Render Free Tier Limits

- ✅ **Bandwidth:** 100GB/month
- ✅ **Build Minutes:** 500 minutes/month
- ✅ **Sites:** Unlimited static sites
- ⚠️ **Spin Down:** Sites spin down after 15 minutes of inactivity
- ✅ **SSL:** Free automatic SSL certificates
- ✅ **CDN:** Global CDN included

## Alternative Hosting Options

If Render doesn't meet your needs, consider:

1. **Vercel** - Excellent for React/Vite, free tier, edge functions
2. **Netlify** - Great CI/CD, form handling, serverless functions
3. **Cloudflare Pages** - Fast global CDN, generous free tier
4. **GitHub Pages** - Free for public repos, simple setup
5. **AWS S3 + CloudFront** - More complex, full control

## Support & Resources

- **Render Docs:** https://render.com/docs/static-sites
- **Render Community:** https://community.render.com
- **Vite Docs:** https://vitejs.dev/guide/static-deploy.html
- **React Router Docs:** https://reactrouter.com

---

## Quick Deploy Summary

1. Push code to GitHub
2. Connect GitHub to Render
3. Create new Static Site (or use Blueprint)
4. Render auto-detects `render.yaml` and deploys
5. Get your live URL: `https://vyamit-ai.onrender.com`

**That's it! Your site is live! 🚀**
