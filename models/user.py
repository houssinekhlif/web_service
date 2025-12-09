# models/user.py
from db import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class UserModel(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)  # hashed
    type = db.Column(db.String(20), nullable=False, default="user")  # e.g. user, mod, admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password) -> bool:
        return check_password_hash(self.password, raw_password)

    def save_to_db(self):
        db.session.add(self)
        db.session.commit()
