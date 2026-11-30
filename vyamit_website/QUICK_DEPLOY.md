# ⚡ Quick Deploy Commands

## 📦 Repository Info
- **GitHub:** `https://github.com/haarsh12/vyamit_ai_sih_2026.git`
- **Branch:** `main`
- **Folder:** `vyamit_website/` (inside monorepo)

---

## 🚀 Deploy Now - Copy & Paste

### Step 1: Commit to GitHub
```bash
cd d:\manthan_hack
git add vyamit_website/
git commit -m "Add vyamit_website for Render deployment (monorepo setup)"
git push origin main
```

### Step 2: Deploy on Render
1. Go to: https://render.com
2. Sign in with GitHub
3. New + → Blueprint (or Static Site)
4. Select: `haarsh12/vyamit_ai_sih_2026`
5. If Manual: Set **Root Directory** to `vyamit_website`
6. Click Apply/Create

---

## 🎯 Result
Your site will be live at:
```
https://vyamit-ai-website.onrender.com
```

---

## ✅ Verification Checklist
- [ ] Committed vyamit_website to main repo
- [ ] Pushed to GitHub (haarsh12/vyamit_ai_sih_2026)
- [ ] Connected repository to Render
- [ ] Set Root Directory to `vyamit_website`
- [ ] Build succeeded on Render
- [ ] Site is accessible at Render URL

---

## 🔧 Key Settings for Render

**If using Blueprint:** ✅ Automatic (render.yaml detected)

**If Manual Setup:**
- Repository: `haarsh12/vyamit_ai_sih_2026`
- Branch: `main`
- Root Directory: `vyamit_website` ⚠️ **MUST SET THIS!**
- Build Command: `npm ci && npm run build`
- Publish Directory: `dist`

---

## 📝 Notes
- Monorepo setup: vyamit_website is a subfolder
- Only changes to vyamit_website/ trigger rebuilds
- Backend and mobile app deployments are separate
- Free tier includes 100GB bandwidth + CDN + SSL

---

**That's it! Total time: ~5 minutes** ⚡
