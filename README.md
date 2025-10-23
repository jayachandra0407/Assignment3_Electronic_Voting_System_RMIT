# 🗳️ Secure Voting System - Complete Setup Guide


## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [Prerequisites](#prerequisites)
3. [Pre-Docker Setup](#pre-docker-setup)
4. [Docker Container Setup](#docker-container-setup)
5. [Post-Deployment Configuration](#post-deployment-configuration)
6. [Access URLs](#access-urls)
7. [Default Credentials](#default-credentials)
8. [Election Workflow](#election-workflow)
9. [Troubleshooting](#troubleshooting)
10. [Security Best Practices](#security-best-practices)

---

## 🎯 System Overview

### Architecture Components

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Ports 3000, 3443)          │
│  • Voter Dashboard     • Admin Dashboard                │
│  • Candidate Dashboard • EC Portal                      │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│                Backend API (Ports 8000, 8443)           │
│  • Authentication      • Vote Encryption                │
│  • Admin Operations    • Digital Signatures             │
└─────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────┐
│              MySQL Database (Port 3306)                  │
│  • Encrypted Votes     • User Data                      │
│  • Results             • Audit Logs                     │
└─────────────────────────────────────────────────────────┘
```

### Key Features

- ✅ **End-to-End Encryption**: All votes encrypted with RSA-2048
- ✅ **Digital Signatures**: Election results cryptographically signed
- ✅ **EC Approval Workflow**: Election Commissioner controls critical operations
- ✅ **Two-Factor Auth**: OTP-based login for voters/candidates
- ✅ **Audit Logging**: Complete audit trail of all actions
- ✅ **Tamper Detection**: Cryptographic verification of results

---

## 📦 Prerequisites

### Required Software

- **Docker** (20.10+) and **Docker Compose** (1.29+)
- **Python** (3.9+)
- **Git** (optional, for version control)

### System Requirements

- **RAM**: Minimum 2GB, Recommended 4GB
- **Disk Space**: 5GB free space
- **OS**: Linux, macOS, or Windows with WSL2

### Install Docker

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo usermod -aG docker $USER
```

**macOS:**
```bash
brew install --cask docker
```

**Windows:**
Download [Docker Desktop](https://www.docker.com/products/docker-desktop)

---

## 🔧 Pre-Docker Setup

### Step 1: Clone/Download Project

```bash
# If using Git
git clone <repository-url>
cd voting-system

# Or extract ZIP file
unzip voting-system.zip
cd voting-system
```

### Step 2: Generate RSA Key Pairs

**🔐 IMPORTANT**: Generate TWO separate key pairs:
1. **Digital Signature Keys** - For signing election results
2. **Vote Encryption Keys** - For encrypting/decrypting votes

```bash
# Run the key generation script
python3 generate_keys.py
```

**Expected Output:**
```
🔐 Generating RSA key pairs for voting system...

1️⃣ Generating Vote Encryption Keys...
   ✅ Vote Encryption Private Key: backend/app/keys/vote_encryption_private.key
   ✅ Vote Encryption Public Key: backend/app/keys/vote_encryption_pub.key

2️⃣ Generating Digital Signature Keys...
   ✅ Digital Signature Private Key: backend/app/keys/digital_sign_private.key
   ✅ Digital Signature Public Key: backend/app/keys/digital_sign_pub.key

======================================================================
⚠️  IMPORTANT SECURITY NOTES:
======================================================================
1. Keep BOTH private keys SECURE - never share them!
2. Vote Encryption Private Key: Used to decrypt votes
3. Digital Signature Private Key: Used to sign election results
4. Public keys can be shared - they verify signatures
5. Back up BOTH private keys in a secure location
======================================================================
```

**✅ Verify Keys Were Created:**
```bash
ls -lh backend/app/keys/
```

You should see:
```
-rw------- digital_sign_private.key      (KEEP SECRET!)
-rw-r--r-- digital_sign_pub.key
-rw------- vote_encryption_private.key   (KEEP SECRET!)
-rw-r--r-- vote_encryption_pub.key
```

### Step 3: Generate SSL Certificates

**Option A: Using Python Script (Recommended)**
```bash
python3 generate_ssl_with_python.py
```

**Option B: Using OpenSSL**
```bash
mkdir -p ssl

openssl req -x509 -newkey rsa:4096 \
  -keyout ssl/key.pem \
  -out ssl/cert.pem \
  -days 365 -nodes \
  -subj "/C=AU/ST=Victoria/L=Melbourne/O=RMIT/OU=Voting/CN=localhost"
```

**Expected Output:**
```
🔐 Generating SSL certificates using Python...
🔐 Generating RSA private key...
📄 Creating self-signed certificate...
💾 Saving private key...
💾 Saving certificate...
✅ SSL certificates generated successfully!
   🔐 ssl/key.pem  (Private Key)
   📄 ssl/cert.pem (Certificate)
🔒 HTTPS will be available on:
   - Backend: https://localhost:8443
   - Frontend: https://localhost:3443
💡 These certificates are valid for 1 year
```

**✅ Verify SSL Files:**
```bash
ls -lh ssl/
```

You should see:
```
-rw-r--r-- cert.pem
-rw------- key.pem
```

### Step 4: Verify File Structure

```bash
tree -L 3 -I '__pycache__|node_modules'
```

**Expected Structure:**
```
voting-system2/
├── README.md
├── docker-compose.yml
├── generate_keys.py
├── generate_ssl_with_python.py
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── ssl_server.py
│   └── app/
│       ├── main.py
│       ├── models.py
│       ├── routes/
│       │   ├── admin.py
│       │   ├── auth.py
│       │   ├── ec.py
│       │   └── ...
│       └── keys/
│           ├── digital_sign_private.key    ✅
│           ├── digital_sign_pub.key        ✅
│           ├── vote_encryption_private.key ✅
│           └── vote_encryption_pub.key     ✅
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── https_server.js
│   ├── index.html
│   ├── admin-dashboard.html
│   ├── ec-portal.html
│   └── ...
├── db/
│   └── init.sql
└── ssl/
    ├── cert.pem  ✅
    └── key.pem   ✅
```

---

## 🐳 Docker Container Setup

### Step 1: Review Configuration

Check `docker-compose.yml` for environment variables:

```yaml
backend:
  environment:
    DATABASE_URL: "mysql+pymysql://votinguser:votingpass@db:3306/votingdb"
    ADMIN_USER: "admin@admin.com"
    ADMIN_PASS: "Ad!@#$%^&*()min"              # ⚠️ CHANGE IN PRODUCTION
    GMAIL_SENDER_EMAIL: "your@gmail.com"  # For OTP emails
    GMAIL_APP_PASSWORD: "your-app-password"
```

**🔐 IMPORTANT**: Update these values:
- `ADMIN_PASS` - Strong admin password
- `GMAIL_SENDER_EMAIL` - Your Gmail address
- `GMAIL_APP_PASSWORD` - Gmail App Password (not your regular password)

**How to Get Gmail App Password:**
1. Go to [Google Account Settings](https://myaccount.google.com/)
2. Security → 2-Step Verification (enable if not enabled)
3. App Passwords → Generate new password
4. Copy the 16-character password

### Step 2: Build and Start Containers

```bash
# Build and start all containers
docker-compose up --build -d

# Wait for services to initialize (30 seconds)
sleep 30

# Check container status
docker-compose ps
```

**Expected Output:**
```
NAME              IMAGE              STATUS        PORTS
voting-backend    voting_backend     Up 30 sec     0.0.0.0:8000->8000/tcp, 8443->8443/tcp
voting-frontend   voting_frontend    Up 30 sec     0.0.0.0:3000->3000/tcp, 3443->3443/tcp
voting-db         mysql:8            Up 30 sec     0.0.0.0:3306->3306/tcp
voting-keystore   alpine:latest      Up 30 sec     
```

### Step 3: Verify Services

**Check Backend:**
```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","service":"voting-system-backend"}
```

**Check Frontend:**
```bash
curl http://localhost:3000
# Expected: HTML content
```

**Check Database:**
```bash
docker exec -i voting-db mysql -uroot -prootpass -e "SHOW DATABASES;" | grep votingdb
# Expected: votingdb
```

### Step 4: View Logs

```bash
# View all logs
docker-compose logs

# Follow backend logs
docker-compose logs -f backend

# Follow frontend logs
docker-compose logs -f frontend

# View last 50 lines
docker-compose logs --tail=50
```

---

## 🔑 Post-Deployment Configuration

### Step 1: Verify Database Initialization

```bash
# Check admin accounts
docker exec -i voting-db mysql -uroot -prootpass votingdb << 'EOF'
SELECT id, email, role, created_at FROM admin;
EOF
```

**Expected Output:**
```
+----+-----------------+-------+---------------------+
| id | email           | role  | created_at          |
+----+-----------------+-------+---------------------+
|  1 | admin@admin.com | admin | 2025-10-23 10:30:00 |
|  2 | ec@admin.com    | ec    | 2025-10-23 10:30:00 |
+----+-----------------+-------+---------------------+
```

### Step 2: Upload EC Keys (CRITICAL)

**⚠️ This step MUST be done after elections needs to be end fine even if you share before elections, depends on your choice**

#### Option A: Via EC Portal (Recommended)

1. **Open EC Portal**: http://localhost:3000/ec-portal.html

2. **Login as EC:**
   - Email: `ec@admin.com`
   - Password: `Ec!@#$%^&*()ec`

3. **Upload Digital Signature Key:**
   - Copy content from: `backend/app/keys/digital_sign_private.key`
   - Paste into "Digital Signature Private Key" field
   - Click "Upload & Encrypt Signature Key"

4. **Upload Encryption Key:**
   - Copy content from: `backend/app/keys/vote_encryption_private.key`
   - Paste into "Vote Encryption Private Key" field
   - Click "Upload & Encrypt Encryption Key"

5. **Verify Upload:**
   - Both keys should show "✅ Uploaded"
   - Keys are encrypted with EC password before storage

#### Option B: Via Command Line

```bash
# Read the keys
SIGNATURE_KEY=$(cat backend/app/keys/digital_sign_private.key)
ENCRYPTION_KEY=$(cat backend/app/keys/vote_encryption_private.key)

# Upload signature key
curl -X POST http://localhost:8000/ec/upload-signature-key \
  -H "Content-Type: application/json" \
  -H "X-EC-Email: ec@admin.com" \
  -H "X-EC-Password: $(echo -n 'Ec!@#$%^&*()ec' | base64)" \
  -d "{\"private_key\":\"$SIGNATURE_KEY\"}"

# Upload encryption key
curl -X POST http://localhost:8000/ec/upload-encryption-key \
  -H "Content-Type: application/json" \
  -H "X-EC-Email: ec@admin.com" \
  -H "X-EC-Password: $(echo -n 'Ec!@#$%^&*()ec' | base64)" \
  -d "{\"private_key\":\"$ENCRYPTION_KEY\"}"
```

### Step 3: Verify EC Keys Uploaded

```bash
curl http://localhost:8000/ec/check-keys-uploaded | jq
```

**Expected Output:**
```json
{
  "signature_key_uploaded": true,
  "encryption_key_uploaded": true
}
```

**If `false`, repeat Step 2!**

### Step 4: Store Private Keys in Keystore (Critical)

```bash
# Copy keys to secure keystore container
docker cp backend/app/keys/vote_encryption_private.key voting-keystore:/secure_keys/
docker cp backend/app/keys/digital_sign_private.key voting-keystore:/secure_keys/

# Verify stored
docker exec voting-keystore ls -lh /secure_keys/

# Set strict permissions
docker exec voting-keystore chmod 600 /secure_keys/*.key
```

---

## 🌐 Access URLs

### Frontend Pages (User Interface)

| Page | HTTP | HTTPS | Purpose |
|------|------|-------|---------|
| **Home** | http://localhost:3000 | https://localhost:3443 | Landing page |
| **Register** | http://localhost:3000/register.html | https://localhost:3443/register.html | Voter/Candidate registration |
| **Login** | http://localhost:3000/login.html | https://localhost:3443/login.html | Voter/Candidate login |
| **Voter Dashboard** | http://localhost:3000/voter-dashboard.html | https://localhost:3443/voter-dashboard.html | Voter portal |
| **Candidate Dashboard** | http://localhost:3000/candidate-dashboard.html | https://localhost:3443/candidate-dashboard.html | Candidate portal |
| **Vote** | http://localhost:3000/vote.html | https://localhost:3443/vote.html | Cast vote |
| **Results** | http://localhost:3000/results.html | https://localhost:3443/results.html | View results |
| **Admin Login** | http://localhost:3000/adminlogin.html | https://localhost:3443/adminlogin.html | Admin login |
| **Admin Dashboard** | http://localhost:3000/admin-dashboard.html | https://localhost:3443/admin-dashboard.html | Admin portal |
| **EC Portal** | http://localhost:3000/ec-portal.html | https://localhost:3443/ec-portal.html | EC key management |
| **Password Reset** | http://localhost:3000/passwordreset.html | https://localhost:3443/passwordreset.html | Password recovery |

### Backend API Endpoints

| Endpoint | URL | Purpose |
|----------|-----|---------|
| **API Docs (Swagger)** | http://localhost:8000/docs | Interactive API documentation |
| **Health Check** | http://localhost:8000/health | Service status |
| **CORS Test** | http://localhost:8000/cors-test | Verify CORS configuration |

### Database

| Service | URL | Credentials |
|---------|-----|-------------|
| **MySQL** | localhost:3306 | user: `votinguser`, pass: `votingpass` |
| **Database** | votingdb | - |

**Connect via MySQL Client:**
```bash
mysql -h localhost -P 3306 -u votinguser -pvotingpass votingdb
```

---

## 🔑 Default Credentials

### Admin Account

- **URL**: http://localhost:3000/adminlogin.html
- **Email**: `admin@admin.com`
- **Password**: `Ad!@#$%^&*()min`
- **Role**: Administrator (full control)

### Election Commissioner (EC) Account

- **URL**: http://localhost:3000/ec-portal.html
- **Email**: `ec@admin.com`
- **Password**: `Ec!@#$%^&*()ec`
- **Role**: Key Management & Approval

### Database

- **Root Password**: `rootpass`
- **User**: `votinguser`
- **Password**: `votingpass`
- **Database**: `votingdb`

**⚠️ PRODUCTION WARNING**: Change ALL default passwords before deploying!

---

## 📊 Election Workflow

### Phase 1: Setup (Before Election Starts)

```
1. Users register (voters and candidates)
   ✓ Email verification required
   ✓ Password complexity enforced
```

### Phase 2: Election Active

```
1. Voters and candidates login
   ✓ OTP verification required
   
2. Users cast votes
   ✓ One vote per user
   ✓ Votes encrypted with public key
   ✓ Anonymous and untraceable

3. Admin monitors statistics
   ✓ Total votes cast
   ✓ Voter participation
```

### Phase 3: End Election

```
1. EC uploads cryptographic keys via EC Portal
   ✓ Digital Signature Key

2. Admin verifies keys are uploaded
   ✓ Check admin dashboard for green status

3. Admin clicks "End Election"
   ✓ Confirms action
   
3. EC approval required
   ✓ Admin enters EC credentials
   ✓ System retrieves signature key
   
4. Election permanently closed
   ✓ Digital signature created
   ✓ Voting closed forever
   ✓ Hash of all votes recorded
```

### Phase 4: Decrypt Votes

```
1. EC uploads cryptographic keys via EC Portal
   ✓ Vote Encryption Key

2. Admin verifies keys are uploaded
   ✓ Check admin dashboard for green status

3. Admin clicks "Decrypt Votes"
   ✓ Confirms action
   
4. EC approval required
   ✓ Admin enters EC credentials
   ✓ System retrieves encryption key
   
5. All votes decrypted
   ✓ Vote totals calculated
   ✓ Results ready for verification
```

### Phase 5: Verify & Announce

```
1. System verifies digital signature
   ✓ Confirms no tampering
   ✓ Validates integrity

2. Admin announces results
   ✓ Results published publicly
   ✓ Visible to all users
```

---

## 🔍 Troubleshooting

### Issue 1: Containers Won't Start

**Symptoms:**
```
ERROR: port is already allocated
ERROR: cannot start service backend
```

**Solution:**
```bash
# Check what's using the ports
sudo lsof -i :3000
sudo lsof -i :8000
sudo lsof -i :3306

# Stop conflicting services or change ports in docker-compose.yml

# Restart containers
docker-compose down
docker-compose up -d
```

### Issue 2: Backend Cannot Connect to Database

**Symptoms:**
```
OperationalError: (2003, "Can't connect to MySQL server")
```

**Solution:**
```bash
# Wait for database to fully start
docker-compose logs db | grep "ready for connections"

# If not ready, wait 30 seconds and restart backend
docker-compose restart backend
```

### Issue 3: EC Keys Not Uploaded

**Symptoms:**
```
⚠️ Waiting for EC Key Upload
Election cannot proceed
```

**Solution:**
```bash
# Check if keys exist in database
docker exec -i voting-db mysql -uroot -prootpass votingdb << 'EOF'
SELECT 
    email, 
    role,
    CASE WHEN encrypted_signature_key IS NOT NULL THEN 'YES' ELSE 'NO' END as sig_key,
    CASE WHEN encrypted_encryption_key IS NOT NULL THEN 'YES' ELSE 'NO' END as enc_key
FROM admin;
EOF

# If NO, go to EC Portal and upload keys manually
# http://localhost:3000/ec-portal.html
```

### Issue 4: Admin Cannot End Election

**Symptoms:**
```
Failed to end election
Invalid private key format
```

**Solution:**
```bash
# Verify key format
head -1 backend/app/keys/digital_sign_private.key
# Should show: -----BEGIN OPENSSH PRIVATE KEY-----

# If wrong format, regenerate keys
python3 generate_keys.py

# Re-upload via EC Portal
```

### Issue 5: Browser Shows SSL Warning

**Symptoms:**
```
NET::ERR_CERT_AUTHORITY_INVALID
Your connection is not private
```

**Solution:**
This is normal for self-signed certificates!

**In Chrome/Edge:**
1. Click "Advanced"
2. Click "Proceed to localhost (unsafe)"

**In Firefox:**
1. Click "Advanced"
2. Click "Accept the Risk and Continue"

**Alternative:** Use HTTP instead (no warnings)
- http://localhost:3000 instead of https://localhost:3443

### Issue 6: OTP Email Not Received

**Symptoms:**
```
OTP sent but email not received
```

**Solution:**
```bash
# Check Gmail configuration
docker-compose logs backend | grep "GMAIL"

# Verify Gmail App Password is correct
# Try generating new App Password:
# https://myaccount.google.com/apppasswords

# Update docker-compose.yml with new password
# Restart: docker-compose restart backend
```

### Issue 7: Database Reset Needed

**Solution:**
```bash
# Complete reset (deletes all data!)
docker-compose down -v
docker volume rm voting-system2_db_data
docker-compose up -d

# Wait for initialization
sleep 30

# Re-upload EC keys!
```

### Common Commands

```bash
# View logs
docker-compose logs -f

# Restart specific service
docker-compose restart backend

# Stop all containers
docker-compose down

# Remove all data and start fresh
docker-compose down -v
docker-compose up --build

# Check disk space
docker system df

# Clean up unused resources
docker system prune -a
```

---

## 🔒 Security Best Practices

### 1. Change Default Passwords

**Before production, update:**

```yaml
# docker-compose.yml
ADMIN_PASS: "YourStrong123!Password"  # 12+ chars, complexity
MYSQL_ROOT_PASSWORD: "YourRootPass456!"
MYSQL_PASSWORD: "YourUserPass789!"
```

**Also change EC password in database:**
```bash
# Generate new password hash
python3 -c "from passlib.context import CryptContext; print(CryptContext(schemes=['bcrypt']).hash('YourNewECPassword'))"

# Update database
docker exec -i voting-db mysql -uroot -prootpass votingdb << 'EOF'
UPDATE admin SET password_hash='$2a$...' WHERE email='ec@admin.com';
EOF
```

### 2. Secure Private Keys

```bash
# After deployment, remove private keys from server
# (Keep offline backup!)
rm backend/app/keys/*_private.key

# Or move to encrypted storage
gpg -c backend/app/keys/digital_sign_private.key
gpg -c backend/app/keys/vote_encryption_private.key
rm backend/app/keys/*_private.key
```

### 3. Enable HTTPS Only

```yaml
# docker-compose.yml - Remove HTTP ports
ports:
  # - "3000:3000"  # Remove this
  - "3443:3443"    # Keep only HTTPS
  # - "8000:8000"  # Remove this
  - "8443:8443"    # Keep only HTTPS
```

### 4. Database Security

```bash
# Create database backups
docker exec voting-db mysqldump -uroot -prootpass votingdb > backup_$(date +%Y%m%d).sql

# Encrypt backup
gpg -c backup_$(date +%Y%m%d).sql
rm backup_$(date +%Y%m%d).sql
```

### 5. Regular Updates

```bash
# Update base images
docker-compose pull

# Rebuild with updates
docker-compose up --build -d
```

### 6. Monitoring

```bash
# Setup log monitoring
docker-compose logs -f | grep -i error

# Monitor failed login attempts
docker exec -i voting-db mysql -uroot -prootpass votingdb << 'EOF'
SELECT * FROM audit_logs WHERE status='failure' ORDER BY timestamp DESC LIMIT 10;
EOF
```

---

## 📚 Additional Resources

### Documentation

- **FastAPI Docs**: http://localhost:8000/docs
- **API Redoc**: http://localhost:8000/redoc
- **Project Issues**: Create an issue in the repository

### Key Files

- **Backend Main**: `backend/app/main.py`
- **Database Schema**: `db/init.sql`
- **Docker Config**: `docker-compose.yml`
- **Admin Dashboard**: `frontend/admin-dashboard.html`
- **EC Portal**: `frontend/ec-portal.html`

### Useful Commands

```bash
# Full system check
docker-compose ps && \
curl -s http://localhost:8000/health && \
docker exec -i voting-db mysql -uroot -prootpass -e "SELECT COUNT(*) FROM votingdb.admin;"

# Quick restart
docker-compose restart

# Update one container
docker-compose up -d --no-deps --build backend

# View live resource usage
docker stats
```

---

## ✅ Quick Start Checklist

- [ ] Python 3.9+ installed
- [ ] Docker & Docker Compose installed
- [ ] Generated RSA keys (`python3 generate_keys.py`)
- [ ] Generated SSL certificates (`python3 generate_ssl_with_python.py`)
- [ ] Updated Gmail credentials in `docker-compose.yml`
- [ ] Started containers (`docker-compose up -d`)
- [ ] Uploaded EC keys via EC Portal
- [ ] Verified services at http://localhost:3000
- [ ] Tested admin login (admin@admin.com / admin123)
- [ ] Tested EC portal (ec@admin.com / ec123)
- [ ] Registered test voter/candidate
- [ ] Cast test vote
- [ ] Admin ended election successfully
- [ ] Admin decrypted votes successfully
- [ ] Results announced and visible

---

## 🆘 Getting Help

**If you encounter issues:**

1. **Check logs**: `docker-compose logs -f`
2. **Review this README** section-by-section
3. **Run diagnostics**:
   ```bash
   # Check all services
   docker-compose ps
   
   # Check backend health
   curl http://localhost:8000/health
   
   # Check database
   docker exec voting-db mysqladmin -uroot -prootpass ping
   
   # Check EC keys
   curl http://localhost:8000/ec/check-keys-uploaded
   ```

4. **Common fixes**:
   ```bash
   # Full reset
   docker-compose down -v && docker-compose up --build -d
   
   # Re-upload EC keys
   # Visit: http://localhost:3000/ec-portal.html
   ```

---

## 📝 License

This project is provided as-is for educational and organizational use.

---

## 🎉 You're Ready!

Your secure voting system is now running!

**Access the system:**
- 🏠 **Home**: http://localhost:3000
- 👤 **Admin**: http://localhost:3000/adminlogin.html
- 🔐 **EC Portal**: http://localhost:3000/ec-portal.html
- 📊 **API Docs**: http://localhost:8000/docs

**Happy Voting! 🗳️**
