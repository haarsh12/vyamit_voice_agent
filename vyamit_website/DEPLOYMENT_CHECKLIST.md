# Vyamit Website - Quick Deployment Checklist (Monorepo)

## ✅ Pre-Deployment (Completed)

- [x] **.gitignore updated** - Excludes node_modules, dist, .env, etc.
- [x] **render.yaml configured** - Monorepo setup with `rootDir: vyamit_website`
- [x] **Security headers added** - X-Frame-Options, CSP, etc.
- [x] **Cache optimization** - Static assets cached for 1 year
- [x] **Removed separate .git folder** - Now part of manthan_hack monorepo

## 📋 Repository Information

**Main Repository:** `https://github.com/haarsh12/vyamit_ai_sih_2026.git`  
**Branch:** `main`  
**Website Folder:** `vyamit_website/`  
**Structure:** Monorepo (backend_app, frontend_mobileapp, vyamit_website)

## 📋 Deployment Steps (Do This Now)

### 1. Commit to Main Repository (5 minutes)

```bash
# Navigate to main repository root
cd d:\manthan_hack

# Check current status
git status

# Add vyamit_website folder
git add vyamit_website/

# Commit changes
git commit -m "Add vyamit_website for Render deployment with monorepo config"

# Push to GitHub
git push origin main
```

### 2. Deploy on Render (3 minutes)

1. **Go to:** [render.com](https://render.com)
2. **Sign up/Login** with GitHub
3. **Click:** "New +" → "Blueprint" (or "Static Site")
4. **Connect:** Select `haarsh12/vyamit_ai_sih_2026` repository
5. **Configure:**
   - If using Blueprint: Render auto-detects `vyamit_website/render.yaml`
   - If manual: Set **Root Directory** to `vyamit_website`
6. **Apply/Create:** Wait ~2-5 minutes for build
7. **Done:** Get your live URL!

### 3. Verify Deployment (2 minutes)

- [ ] Site loads at Render URL
- [ ] Homepage displays correctly
- [ ] Navigation works
- [ ] All routes work (no 404s)
- [ ] Images load properly
- [ ] Mobile view works

## 🎯 Your Site Will Be Live At:

```
https://vyamit-ai-website.onrender.com
```

(Or custom URL if configured)

## 🔧 Important: Monorepo Configuration

The `render.yaml` file includes **`rootDir: vyamit_website`** which tells Render:
- Build commands run inside the `vyamit_website` folder
- Only changes to `vyamit_website/` trigger rebuilds
- Backend and mobile app changes won't redeploy the website

### Manual Setup Alternative:

If not using Blueprint, make sure to set:
- **Repository:** `haarsh12/vyamit_ai_sih_2026`
- **Branch:** `main`
- **Root Directory:** `vyamit_website` ⚠️ CRITICAL for monorepo
- **Build Command:** `npm ci && npm run build`
- **Publish Directory:** `dist`

## 🔧 Optional: Custom Domain

If you own a domain like `vyamit.ai`:

1. In Render: Settings → Custom Domains
2. Add domain: `vyamit.ai` and `www.vyamit.ai`
3. Copy DNS records shown
4. Add to your domain registrar (GoDaddy, Namecheap, etc.)
5. Wait 24-48 hours for DNS propagation

## 🚨 Troubleshooting

**Build fails?**
- Check logs in Render dashboard
- Try local build: `npm ci && npm run build`

**Site spins down?**
- Free tier sleeps after 15 min inactivity
- First load will be slower (30 seconds)
- Upgrade to paid tier for always-on

**404 on refresh?**
- Already fixed! render.yaml has routing rules

## 📱 Test Your Deployment

```bash
# Test locally first
npm run build
npm run preview

# If this works, Render will work too!
```

## 🎉 That's It!

**Total Time:** ~10 minutes  
**Cost:** $0 (Free tier)  
**Result:** Live website with global CDN + SSL

---

**Need help?** Check `RENDER_DEPLOYMENT.md` for detailed instructions.
