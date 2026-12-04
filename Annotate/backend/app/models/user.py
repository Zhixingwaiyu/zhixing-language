from ..extension import db
from werkzeug.security import generate_password_hash, check_password_hash
import time


class User(db.Model):
    __tablename__ = "user"

    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email         = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    auth_provider = db.Column(db.String(20), nullable=False, default="local")  # local / wechat / ...
    is_active     = db.Column(db.Boolean, nullable=False, default=True)
    create_time   = db.Column(db.Float, index=True, default=time.time)
    last_login    = db.Column(db.Float)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id":           self.id,
            "username":     self.username,
            "email":        self.email,
            "auth_provider": self.auth_provider,
            "create_time":  self.create_time,
            "last_login":   self.last_login,
        }
