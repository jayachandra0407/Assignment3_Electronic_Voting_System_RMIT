-- Create database if not exists
CREATE DATABASE IF NOT EXISTS votingdb;
USE votingdb;

-- Voters table
CREATE TABLE IF NOT EXISTS voters (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    has_voted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- recovery table for Voters
CREATE TABLE IF NOT EXISTS recovery_voter (
	id INT AUTO_INCREMENT PRIMARY KEY,
	voter_email VARCHAR(255) NOT NULL, 
    question VARCHAR(255) NOT NULL, 
	answer_hash VARCHAR(255) NOT NULL,
	FOREIGN KEY (voter_email) REFERENCES voter (email)
);

-- Candidates table
CREATE TABLE IF NOT EXISTS candidates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    symbol VARCHAR(255) NOT NULL,
    has_voted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- recovery table for Candidates
CREATE TABLE IF NOT EXISTS recovery_candidate (
	id INT AUTO_INCREMENT PRIMARY KEY
	candidate_email INT NOT NULL,
    question VARCHAR(255) NOT NULL, 
	answer_hash VARCHAR(255) NOT NULL
	FOREIGN KEY (candidate_email) REFERENCES candidate (email)
	);

-- Votes table (NO vote_hash column!)
CREATE TABLE IF NOT EXISTS votes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    encrypted_vote TEXT NOT NULL,
    decrypted BOOLEAN DEFAULT FALSE,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Decrypted votes table
CREATE TABLE IF NOT EXISTS decrypted_votes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    vote_id INT NOT NULL,
    candidate_id INT NOT NULL,
    decrypted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (vote_id) REFERENCES votes(id) ON DELETE CASCADE,
    FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
);

-- Results table
CREATE TABLE IF NOT EXISTS results (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_id INT NOT NULL UNIQUE,
    vote_count INT DEFAULT 0,
    FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
);

-- Admin table (with digital signature fields)
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    election_hash VARCHAR(64),
    election_signature TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System settings table
CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(50) UNIQUE NOT NULL,
    setting_value VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- One time code table for OTP login
CREATE TABLE IF NOT EXISTS one_time_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    code_hash VARCHAR(255) NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX (email)
);

-- Insert default admin (email: admin@admin.com, password: admin123)
INSERT INTO admin (email, password_hash) 
VALUES (
    'admin@admin.com', 
    '$2b$12$sS.fz9XZK0vAw4IpFVjj.ujCeSZkmdWd0/HbAh6aeAwrtxcQFZkkK'
)
ON DUPLICATE KEY UPDATE email=email;

-- Insert default system settings
INSERT INTO system_settings (setting_key, setting_value) VALUES 
('results_announced', 'false'),
('election_ended', 'false')
ON DUPLICATE KEY UPDATE setting_key=setting_key;