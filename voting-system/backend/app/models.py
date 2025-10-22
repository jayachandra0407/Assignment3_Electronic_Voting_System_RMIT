from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.database import Base

class Voter(Base):
    __tablename__ = "voters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    has_voted = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())

class RecoveryVoter(Base):
    __tablename__ = "recovery_voter"
    id = Column(Integer, primary_key=True, index=True)
    voter_email = Column(String(255), nullable=False, unique=True)
    question = Column(String(255), nullable=False)
    answer_hash = Column(String(255), nullable=False)

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    symbol = Column(String(255), nullable=False)
    has_voted = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    votes = relationship("Result", back_populates="candidate")

class RecoveryCandidate(Base):
    __tablename__ = "recovery_candidate"
    id = Column(Integer, primary_key=True, index=True)
    candidate_email = Column(String(255), nullable=False, unique=True)
    question = Column(String(255), nullable=False)
    answer_hash = Column(String(255), nullable=False)

class Vote(Base):
    __tablename__ = "votes"
    id = Column(Integer, primary_key=True, index=True)
    encrypted_vote = Column(Text, nullable=False)
    decrypted = Column(Boolean, default=False)
    # vote_hash removed!
    timestamp = Column(TIMESTAMP, server_default=func.now())

class DecryptedVote(Base):
    __tablename__ = "decrypted_votes"
    id = Column(Integer, primary_key=True, index=True)
    vote_id = Column(Integer, ForeignKey("votes.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    decrypted_at = Column(TIMESTAMP, server_default=func.now())

class Result(Base):
    __tablename__ = "results"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False, unique=True)
    vote_count = Column(Integer, default=0)
    candidate = relationship("Candidate", back_populates="votes")

class Admin(Base):
    __tablename__ = "admin"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    election_hash = Column(String(64), nullable=True)
    election_signature = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

class SystemSettings(Base):
    __tablename__ = "system_settings"
    id = Column(Integer, primary_key=True, index=True)
    setting_key = Column(String(50), unique=True, nullable=False)
    setting_value = Column(String(255))
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    user_email = Column(String(255), nullable=True)  # NULL for anonymous actions
    action_type = Column(String(100), nullable=False)  # login, vote, admin_action, etc.
    action_details = Column(Text, nullable=False)
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(Text, nullable=True)
    status = Column(String(50), nullable=False)  # success, failure
    resource_id = Column(String(100), nullable=True)  # vote_id, election_id, etc.
    additional_data = Column(Text, nullable=True)  # Using Text instead of JSON for compatibility
    
    def __repr__(self):
        return f"<AuditLog {self.action_type} by {self.user_email} at {self.timestamp}>"
class OneTimeCode(Base):
    __tablename__ = "one_time_codes"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), nullable=False, index=True)
    code_hash = Column(String(255), nullable=False)
    used = Column(Boolean, default=False)
    expires_at = Column(TIMESTAMP, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
