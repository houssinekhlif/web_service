# models/token_blocklist.py
from db import db
from datetime import datetime

class TokenBlocklistModel(db.Model):
    __tablename__ = "token_blocklist"

    id = db.Column(db.Integer, primary_key=True)
    jti = db.Column(db.String(36), nullable=False, index=True, unique=True)  # JWT ID
    token_type = db.Column(db.String(10), nullable=False)  # access or refresh
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, nullable=True)
