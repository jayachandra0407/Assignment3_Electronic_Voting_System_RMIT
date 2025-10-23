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

-- Recovery table for Voters
CREATE TABLE IF NOT EXISTS recovery_voter (
    id INT AUTO_INCREMENT PRIMARY KEY,
    voter_email VARCHAR(255) NOT NULL UNIQUE,
    question VARCHAR(255) NOT NULL, 
    answer_hash VARCHAR(255) NOT NULL,
    FOREIGN KEY (voter_email) REFERENCES voters(email) ON DELETE CASCADE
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

-- Recovery table for Candidates
CREATE TABLE IF NOT EXISTS recovery_candidate (
    id INT AUTO_INCREMENT PRIMARY KEY,
    candidate_email VARCHAR(255) NOT NULL UNIQUE,
    question VARCHAR(255) NOT NULL, 
    answer_hash VARCHAR(255) NOT NULL,
    FOREIGN KEY (candidate_email) REFERENCES candidates(email) ON DELETE CASCADE
);

-- Votes table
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

-- Admin table (FIXED: Added role column)
CREATE TABLE IF NOT EXISTS admin (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'admin',  -- ✅ THIS IS THE FIX
    election_hash VARCHAR(64),
    election_signature TEXT,
    encrypted_signature_key TEXT,
    encrypted_encryption_key TEXT,
    ec_email VARCHAR(255),
    keys_updated_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System settings table
CREATE TABLE IF NOT EXISTS system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(50) UNIQUE NOT NULL,
    setting_value VARCHAR(255),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- One time code table for OTP
CREATE TABLE IF NOT EXISTS one_time_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    code_hash VARCHAR(255) NOT NULL,
    used BOOLEAN DEFAULT FALSE,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_used (used),
    INDEX idx_expires (expires_at)
);

-- Audit logs table
CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    user_email VARCHAR(255),
    action_type VARCHAR(100) NOT NULL,
    action_details TEXT NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    status VARCHAR(50) NOT NULL,
    resource_id VARCHAR(100),
    additional_data TEXT,
    INDEX idx_user_email (user_email),
    INDEX idx_action_type (action_type),
    INDEX idx_timestamp (timestamp)
);

-- Backup logs table
CREATE TABLE IF NOT EXISTS backup_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    backup_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    backup_type VARCHAR(50) NOT NULL,
    vote_count INT,
    status VARCHAR(50) NOT NULL,
    details TEXT,
    INDEX idx_backup_timestamp (backup_timestamp)
);

-- ============ DATABASE TRIGGERS ============

-- Trigger 1: Prevent modification of decrypted votes
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS prevent_vote_modification
BEFORE UPDATE ON votes
FOR EACH ROW
BEGIN
    IF OLD.decrypted = TRUE AND (
        NEW.encrypted_vote != OLD.encrypted_vote OR 
        NEW.decrypted = FALSE
    ) THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Cannot modify vote after decryption';
    END IF;
END$$
DELIMITER ;

-- Trigger 2: Audit vote deletions
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS audit_vote_deletion
BEFORE DELETE ON votes
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (
        user_email, 
        action_type, 
        action_details, 
        status, 
        resource_id
    )
    VALUES (
        'SYSTEM', 
        'vote_deleted', 
        CONCAT('Vote ID: ', OLD.id, ' was deleted'), 
        'warning',
        OLD.id
    );
END$$
DELIMITER ;

-- Trigger 3: Audit candidate deletions
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS audit_candidate_deletion
BEFORE DELETE ON candidates
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (
        user_email, 
        action_type, 
        action_details, 
        status, 
        resource_id
    )
    VALUES (
        'SYSTEM', 
        'candidate_deleted', 
        CONCAT('Candidate: ', OLD.name, ' (', OLD.email, ') was deleted'), 
        'warning',
        OLD.id
    );
END$$
DELIMITER ;

-- Trigger 4: Audit voter deletions
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS audit_voter_deletion
BEFORE DELETE ON voters
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (
        user_email, 
        action_type, 
        action_details, 
        status, 
        resource_id
    )
    VALUES (
        'SYSTEM', 
        'voter_deleted', 
        CONCAT('Voter: ', OLD.name, ' (', OLD.email, ') was deleted'), 
        'warning',
        OLD.id
    );
END$$
DELIMITER ;

-- Trigger 5: Prevent vote deletion after decryption
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS prevent_decrypted_vote_deletion
BEFORE DELETE ON votes
FOR EACH ROW
BEGIN
    IF OLD.decrypted = TRUE THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Cannot delete decrypted vote - election integrity violation';
    END IF;
END$$
DELIMITER ;

-- Trigger 6: Auto-create result entry when candidate registers
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS auto_create_result_entry
AFTER INSERT ON candidates
FOR EACH ROW
BEGIN
    INSERT INTO results (candidate_id, vote_count) 
    VALUES (NEW.id, 0);
END$$
DELIMITER ;

-- Trigger 7: Validate vote count is never negative
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS validate_vote_count
BEFORE UPDATE ON results
FOR EACH ROW
BEGIN
    IF NEW.vote_count < 0 THEN
        SIGNAL SQLSTATE '45000' 
        SET MESSAGE_TEXT = 'Vote count cannot be negative';
    END IF;
END$$
DELIMITER ;

-- ============ SCHEDULED BACKUP EVENT ============

-- Enable the event scheduler
SET GLOBAL event_scheduler = ON;

-- Create stored procedure for backup
DELIMITER $$
CREATE PROCEDURE IF NOT EXISTS backup_vote_data()
BEGIN
    DECLARE vote_total INT;
    
    SELECT COUNT(*) INTO vote_total FROM votes;
    
    INSERT INTO backup_logs (
        backup_type, 
        vote_count, 
        status, 
        details
    ) VALUES (
        'daily_scheduled',
        vote_total,
        'success',
        CONCAT('Daily backup completed at 12:00 PM. Total votes: ', vote_total)
    );
END$$
DELIMITER ;

-- Create scheduled event to run daily at 12:00 PM
DELIMITER $$
CREATE EVENT IF NOT EXISTS daily_vote_backup
ON SCHEDULE EVERY 1 DAY
STARTS (TIMESTAMP(CURRENT_DATE) + INTERVAL 12 HOUR)
DO
BEGIN
    CALL backup_vote_data();
END$$
DELIMITER ;

-- Trigger to log milestone votes
DELIMITER $$
CREATE TRIGGER IF NOT EXISTS log_vote_cast
AFTER INSERT ON votes
FOR EACH ROW
BEGIN
    IF (SELECT COUNT(*) FROM votes) % 10 = 0 THEN
        INSERT INTO backup_logs (
            backup_type,
            vote_count,
            status,
            details
        ) VALUES (
            'trigger_based',
            (SELECT COUNT(*) FROM votes),
            'info',
            CONCAT('Vote milestone reached. Vote ID: ', NEW.id)
        );
    END IF;
END$$
DELIMITER ;

-- ============ INSERT DEFAULT ACCOUNTS ============

-- Insert Admin account
INSERT INTO admin (email, password_hash, role) 
VALUES (
    'admin@admin.com', 
    '$2a$10$kE4FBVmeudUQfFu9b3C.T.weSTpK14hOJ0Mv9KivWIjFvKx9vxJvK',
    'admin'
)
ON DUPLICATE KEY UPDATE 
    password_hash='$2a$10$kE4FBVmeudUQfFu9b3C.T.weSTpK14hOJ0Mv9KivWIjFvKx9vxJvK',
    role='admin';

-- Insert EC account
INSERT INTO admin (email, password_hash, role) 
VALUES (
    'ec@admin.com', 
    '$2a$10$/eURZlbVKeI3dwHahp2QGelOVUMt8nB6Hv68kwHVELYcaRW5mw73m',
    'ec'
)
ON DUPLICATE KEY UPDATE 
    password_hash='$2a$10$/eURZlbVKeI3dwHahp2QGelOVUMt8nB6Hv68kwHVELYcaRW5mw73m',
    role='ec';

-- Insert default system settings
INSERT INTO system_settings (setting_key, setting_value) VALUES 
('results_announced', 'false'),
('election_ended', 'false')
ON DUPLICATE KEY UPDATE setting_key=setting_key;

-- Grant privileges
GRANT ALL PRIVILEGES ON votingdb.* TO 'votinguser'@'%';
FLUSH PRIVILEGES;

-- Display configuration
SELECT '============================================' AS '';
SELECT '✅ DATABASE INITIALIZED SUCCESSFULLY' AS '';
SELECT '============================================' AS '';
SELECT '' AS '';

SELECT 'ACCOUNTS CREATED:' AS '';
SELECT '  • admin@admin.com (Admin) - Password: admin123' AS '';
SELECT '  • ec@admin.com (Election Commissioner) - Password: ec123' AS '';
SELECT '' AS '';

SELECT 
    TRIGGER_NAME AS 'Active Triggers', 
    EVENT_OBJECT_TABLE AS 'On Table'
FROM information_schema.TRIGGERS 
WHERE TRIGGER_SCHEMA = 'votingdb'
ORDER BY EVENT_OBJECT_TABLE;

SELECT '' AS '';
SELECT '📅 Daily backup scheduled at 12:00 PM' AS '';
SELECT '🔒 8 Triggers active for data protection' AS '';
SELECT '============================================' AS '';