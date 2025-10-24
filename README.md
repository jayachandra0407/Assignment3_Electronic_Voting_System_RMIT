markdown# 🗳️ Secure Voting System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-brightgreen.svg)](https://www.docker.com/)

A comprehensive, secure, and transparent voting system with end-to-end encryption, digital signatures, and tamper-proof result verification.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Security](#security)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Usage](#usage)
- [Contributors](#contributors)
- [License](#license)

---

## 🎯 Overview

The Secure Voting System is a web-based election platform designed for organizations, institutions, and communities that require transparent and verifiable voting processes. It implements advanced cryptographic techniques to ensure:

- **Vote Privacy**: Votes are encrypted and cannot be traced to individual voters
- **Result Integrity**: Digital signatures prevent tampering with election results
- **Transparency**: All actions are auditable and verifiable
- **Security**: Multi-layered security with isolated key storage

### Use Cases

- University student council elections
- Corporate board member elections
- Community association voting
- Non-profit organization elections
- Small-scale democratic processes

---

## ✨ Features

### For Voters
- ✅ Self-registration with email verification
- ✅ Secure login with bcrypt-hashed passwords
- ✅ One-time anonymous voting
- ✅ Real-time vote confirmation with visual feedback
- ✅ Access to published results

### For Candidates
- ✅ Candidate registration with campaign symbol
- ✅ Ability to cast their own vote
- ✅ Real-time candidate dashboard
- ✅ Access to final results

### For Election Administrators
- ✅ Comprehensive election statistics dashboard
- ✅ Vote decryption with encryption private key
- ✅ Digital signature creation and verification
- ✅ Result announcement controls
- ✅ Complete audit trail

### Security Features
- 🔐 RSA-2048 encryption for all votes
- 🔏 Separate key pairs for encryption and signatures
- 🔒 Private keys stored in isolated Docker container
- ✅ Digital signature verification for tamper detection
- 🛡️ Role-based access control (RBAC)
- 🔑 Secure password hashing with bcrypt
- 📝 Complete audit logging

---

## 🏗️ Architecture

### System Architecture
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Port 3000)                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Voter     │  │  Candidate  │  │    Admin    │    │
│  │  Dashboard  │  │  Dashboard  │  │  Dashboard  │    │
│  └─────────────┘  └─────────────┘  └─────────────┘    │
└─────────────────────────────────────────────────────────┘
│
↓ HTTP/REST API
┌─────────────────────────────────────────────────────────┐
│                 Backend API (Port 8080)                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │     Auth     │  │     Vote     │  │    Admin     │ │
│  │   Routes     │  │   Routes     │  │   Routes     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ Encryption   │  │   Digital    │  │   Database   │ │
│  │   Module     │  │  Signatures  │  │    Layer     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────┘
│
↓
┌─────────────────────────────────────────────────────────┐
│              MySQL Database (Port 3306)                  │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  │
│  │ Voters  │  │Candidates│  │  Votes  │  │ Results │  │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘  │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│            Keystore Container (Isolated)                 │
│  ┌─────────────────────────────────────────────────┐   │
│  │  🔒 Vote Encryption Private Key                 │   │
│  │  🔏 Digital Signature Private Key               │   │
│  │  (EC/Admin Access Only - No Network Exposure)   │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘

### Data Flow

#### 1. Voting Process
Voter → Select Candidate → Encrypt with Public Key → Store in DB

#### 2. Election End Process
Admin → End Election → Generate Hash → Sign with Signature Key → Store Signature

#### 3. Decryption Process
Admin → Enter Encryption Key → Decrypt Votes → Calculate Hash → Verify Signature

#### 4. Results Announcement