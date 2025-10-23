# 🗳️ Secure Voting System - Setup Instructions

## Prerequisites
- Docker & Docker Compose installed
- Python 3.9+ (for key generation)
- Git (optional)

---

## 📁 Step 1: Organize Your Files

Ensure your folder structure looks like this:

```
voting-system/
├── docker-compose.yml
├── generate_keys.py
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── wait-for-db.sh
│   └── app/
│       ├── __init__.py
│       ├── main.py
│       ├── models.py
│       ├── database.py
│       ├── crypto.py
│       ├── utils.py
│       ├── admin.py
│       ├── seed_admin.py
│       └── routes/
│           ├── __init__.py
│           ├── auth.py
│           ├── vote.py
│           ├── admin.py
│           ├── results.py
│           └── voter_candidate.py
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── server.js
│   ├── config.js
│   ├── style.css
│   └── [all HTML files]
└── db/
    └── init.sql
```

---

## 🔑 Step 2: Generate RSA Keys

Run the key generation script:

```bash
python3 generate_keys.py
```

This creates:
- `backend/app/my_ssh_key` (private key - KEEP SECURE!)
- `backend/app/my_ssh_key.pub` (public key)

**⚠️ IMPORTANT:** 
- Back up the private key securely
- The admin will need this to decrypt votes later

---

## 🐳 Step 3: Start Docker Containers

```bash
docker-compose up --build
```

Wait for all services to start:
- ✅ MySQL database (port 3306)
- ✅ Backend API (port 8080)
- ✅ Frontend (port 3000)

---

## 🧪 Step 4: Verify Installation

### Check Backend
Visit: http://localhost:8080/docs

You should see the FastAPI Swagger documentation.

### Check Frontend
Visit: http://localhost:3000

You should see the Secure Voting System homepage.

---

## 👤 Step 5: Login Credentials

### Default Admin Account
- **Email:** admin@example.com
- **Password:** admin123
- **Unlock Key:** secure_unlock_key_2024

(Change these in `docker-compose.yml` before production!)

---

## 🎯 Step 6: Testing the System

### 1. Register Voters and Candidates
1. Go to http://localhost:3000
2. Click "Register as Voter/Candidate"
3. Create at least 2 candidates with symbols
4. Create at least 3 voters

### 2. Cast Votes
1. Login as a voter
2. Click "Cast Your Vote"
3. Select a candidate and submit
4. Verify confetti animation appears

### 3. Admin Workflow
1. Login as admin
2. Enter unlock key: `secure_unlock_key_2024`
3. View statistics (votes cast, pending, etc.)
4. When ready to decrypt:
   - Get private key from: `docker exec -it voting-system-backend-1 cat /app/keys/my_ssh_key`
   - Paste it in the admin dashboard
   - Click "Decrypt All Votes"
5. Verify hash (optional but recommended)
6. Click "Announce Results"

### 4. View Results
1. Any user can now visit the results page
2. Results show percentages and vote counts
3. Confetti animation on announcement

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check logs
docker-compose logs backend

# Common issue: Database not ready
# Solution: Wait 10 seconds and restart
docker-compose restart backend
```

### Frontend can't connect to backend
- Check `frontend/config.js` has correct API URL
- Ensure CORS is configured in `backend/app/main.py`

### Votes won't decrypt
- Verify you're using the correct private key
- Check key format (should be OpenSSH format)
- Look for errors in: `docker-compose logs backend`

### Database issues
```bash
# Reset database
docker-compose down -v
docker-compose up --build
```

---

## 🔐 Security Best Practices

1. **Change default credentials** in production
2. **Use HTTPS** in production (not HTTP)
3. **Store private key offline** after generation
4. **Enable unlock key** for admin (set in environment)
5. **Regular backups** of database
6. **Audit logs** for all admin actions

---

## 📊 API Endpoints Reference

### Authentication
- `POST /auth/register` - Register voter/candidate
- `POST /auth/login` - Login

### Voting
- `GET /candidates` - List all candidates
- `POST /vote/cast` - Cast a vote

### Results
- `GET /results` - Get election results

### Admin
- `POST /admin/unlock` - Unlock admin dashboard
- `GET /admin/stats` - Get election statistics
- `POST /admin/decrypt` - Decrypt all votes
- `POST /admin/verify-hash` - Verify data integrity
- `POST /admin/announce` - Announce results publicly

---

## 📝 Environment Variables

Edit `docker-compose.yml` to customize:

```yaml
environment:
  DATABASE_URL: "mysql+pymysql://user:pass@db:3306/votingdb"
  PUBLIC_KEY_PATH: "/app/keys/my_ssh_key.pub"
  ADMIN_USER: "admin@example.com"
  ADMIN_PASS: "admin123"
  ADMIN_UNLOCK_KEY: "your_secure_key_here"
```

---

## 🆘 Support

For issues:
1. Check logs: `docker-compose logs`
2. Verify all files are in correct locations
3. Ensure ports 3000, 8080, 3306 are available
4. Review this guide step-by-step

---

## ✅ Quick Start Checklist

- [ ] Files organized in correct structure
- [ ] RSA keys generated
- [ ] Docker containers running
- [ ] Backend accessible at :8080
- [ ] Frontend accessible at :3000
- [ ] Admin can login
- [ ] Test voter can register
- [ ] Test candidate can register
- [ ] Votes can be cast
- [ ] Admin can decrypt votes
- [ ] Results can be announced

**All checked? You're ready to run elections! 🎉**