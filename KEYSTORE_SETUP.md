# 🔐 Keystore Container Setup - Two Key Pairs

## Purpose
The keystore container stores BOTH private keys securely:
1. **Vote Encryption Private Key** - Decrypts votes
2. **Digital Signature Private Key** - Signs election results

Only the Election Commissioner (EC) can access these keys.

---

## Initial Setup

### 1. Start all containers
```bash
docker-compose up -d

# Copy vote encryption private key
docker cp backend/app/keys/vote_encryption_private.key voting-keystore:/secure_keys/vote_encryption_private.key

# Copy digital signature private key
docker cp backend/app/keys/digital_sign_private.key voting-keystore:/secure_keys/digital_sign_private.key

# Verify both were copied
docker exec voting-keystore ls -la /secure_keys/