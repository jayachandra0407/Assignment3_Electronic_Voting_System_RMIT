# 🔄 Migration Checklist - Fix Your Current System

Use this checklist to systematically fix all issues in your existing code.

---

## 📋 Backend Fixes

### ✅ File Structure
- [ ] Create `backend/` directory
- [ ] Create `backend/app/` directory
- [ ] Create `backend/app/routes/` directory
- [ ] Move all Python files to correct locations
- [ ] Create `backend/Dockerfile`
- [ ] Verify `requirements.txt` is in `backend/`

### ✅ Database Setup
- [ ] Create `db/` directory at root
- [ ] Move/rename `schema.sql` to `db/init.sql`
- [ ] Add `system_settings` table definition
- [ ] Update `docker-compose.yml` to mount init.sql

### ✅ Models (backend/app/models.py)
- [ ] Add `SystemSettings` model
- [ ] Add `created_at` timestamps
- [ ] Verify all relationships are correct

### ✅ Crypto Module (backend/app/crypto.py)
- [ ] Add `load_private_key_from_string()` function
- [ ] Add PEM format support
- [ ] Add proper error handling

### ✅ Admin Module (backend/app/admin.py)
- [ ] Remove duplicate `/admin/unlock` route
- [ ] Fix `decrypt_votes()` to return (totals, count) tuple
- [ ] Add `get_admin_stats()` function
- [ ] Add `announce_results()` function
- [ ] Add `are_results_announced()` function
- [ ] Use `load_private_key_from_string()` in decrypt

### ✅ Routes - Auth (backend/app/routes/auth.py)
- [ ] Update `RegisterSchema` to include `symbol` field
- [ ] Add symbol validation for candidates
- [ ] Merge admin login into main `/login` endpoint
- [ ] Return proper role information

### ✅ Routes - Vote (backend/app/routes/vote.py)
- [ ] Support both voters AND candidates voting
- [ ] Update `has_voted` for both user types
- [ ] Add proper error messages
- [ ] Use correct key path from environment

### ✅ Routes - Results (backend/app/routes/results.py)
- [ ] Check `are_results_announced()` before showing
- [ ] Calculate vote percentages
- [ ] Sort results by vote count
- [ ] Return proper JSON structure

### ✅ Routes - Admin (backend/app/routes/admin.py)
- [ ] Add `/admin/stats` endpoint
- [ ] Add `/admin/verify-hash` endpoint
- [ ] Fix `/admin/decrypt` to return proper format
- [ ] Fix `/admin/announce` logic
- [ ] Remove duplicate code

### ✅ Routes - Voter/Candidate (backend/app/routes/voter_candidate.py)
- [ ] Add `/candidates` endpoint (GET all)
- [ ] Return `has_voted` in dashboards
- [ ] Add proper error handling

---

## 📋 Frontend Fixes

### ✅ File Structure
- [ ] Create `frontend/` directory
- [ ] Move all HTML files to `frontend/`
- [ ] Move `config.js`, `style.css`, `server.js` to `frontend/`
- [ ] Move `package.json` to `frontend/`
- [ ] Create `frontend/Dockerfile`

### ✅ New Files to Create
- [ ] `register.html` - Registration page
- [ ] Update `index.html` - Add registration link

### ✅ Update HTML Files
- [ ] `index.html` - Add registration link, improve layout
- [ ] `register.html` - Create complete registration form
- [ ] `login.html` - Use sessionStorage, improve UX
- [ ] `vote.html` - Fetch from `/candidates`, handle errors
- [ ] `results.html` - Show announced/not announced states
- [ ] `admin-dashboard.html` - Complete rewrite with all features
- [ ] `voter-dashboard.html` - Show vote status properly
- [ ] `candidate-dashboard.html` - Show symbol, message, vote status

### ✅ Update CSS (frontend/style.css)
- [ ] Modern gradient background
- [ ] Better button styles
- [ ] Card hover effects
- [ ] Responsive design
- [ ] Success/error message styles

### ✅ Update Config (frontend/config.js)
- [ ] Verify API_BASE URL is correct
- [ ] Add comments for customization

---

## 📋 Docker Configuration

### ✅ docker-compose.yml
- [ ] Add database healthcheck
- [ ] Mount `db/init.sql` for initialization
- [ ] Add `vote_keys` volume
- [ ] Add `key_storage` service for private key
- [ ] Update environment variables
- [ ] Verify all paths are correct

### ✅ Backend Dockerfile
- [ ] Create with correct Python base
- [ ] Install netcat for wait script
- [ ] Copy files correctly
- [ ] Make wait script executable

### ✅ Frontend Dockerfile
- [ ] Create with Node base
- [ ] Copy package files first
- [ ] Run npm install
- [ ] Copy remaining files

---

## 📋 Configuration Files

### ✅ backend/wait-for-db.sh
- [ ] Verify it waits for MySQL
- [ ] Check permissions (chmod +x)

### ✅ backend/requirements.txt
- [ ] Verify all dependencies listed
- [ ] Check versions if needed

### ✅ frontend/package.json
- [ ] Verify dependencies (express, cors)
- [ ] Check start script

---

## 📋 Security & Keys

### ✅ RSA Keys
- [ ] Run `generate_keys.py` script
- [ ] Verify `my_ssh_key` created
- [ ] Verify `my_ssh_key.pub` created
- [ ] Back up private key securely
- [ ] Update path in docker-compose if needed

### ✅ Admin Credentials
- [ ] Update default admin password
- [ ] Set unlock key in environment
- [ ] Hash is generated correctly in init.sql

---

## 📋 Testing Checklist

### ✅ Registration
- [ ] Can register as voter
- [ ] Can register as candidate (with symbol)
- [ ] Email uniqueness enforced
- [ ] Password hashing works

### ✅ Login
- [ ] Voter login works
- [ ] Candidate login works
- [ ] Admin login works
- [ ] Redirects to correct dashboard

### ✅ Voting
- [ ] Candidates list loads
- [ ] Vote submission works
- [ ] Can't vote twice
- [ ] Confetti appears on success
- [ ] Both voters AND candidates can vote

### ✅ Admin Dashboard
- [ ] Unlock with key works
- [ ] Statistics load correctly
- [ ] Can paste private key
- [ ] Decryption works
- [ ] Hash verification works (optional)
- [ ] Announce button appears
- [ ] Results announcement works

### ✅ Results Page
- [ ] Shows "not announced" before admin announces
- [ ] Shows results after announcement
- [ ] Percentages calculated correctly
- [ ] Confetti on first view after announcement
- [ ] Auto-refresh works

---

## 📋 Final Verification

- [ ] All Docker containers start without errors
- [ ] Database initializes with correct schema
- [ ] Backend API docs accessible at /docs
- [ ] Frontend loads at localhost:3000
- [ ] No console errors in browser
- [ ] Complete flow: register → login → vote → decrypt → announce → view results
- [ ] Logs show no errors: `docker-compose logs`

---

## 🎯 Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Backend won't start | Check DATABASE_URL, wait for MySQL |
| Frontend can't connect | Verify config.js API_BASE URL |
| Keys not found | Run generate_keys.py, check paths |
| Decryption fails | Verify correct private key format |
| Results not showing | Check if announced flag is set |
| Vote fails | Check candidate exists, user hasn't voted |

---

**Once all items are checked, your system should be fully functional! 🎉**