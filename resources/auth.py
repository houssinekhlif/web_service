# resources/auth.py
from flask import request
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from schemas import UserSchema
from models.user import UserModel
from models.token_blocklist import TokenBlocklistModel
from db import db
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
    JWTManager,
)
import os

blp = Blueprint("auth", "auth", description="User authentication")

@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserSchema)
    @blp.response(201, UserSchema)
    def post(self, user_data):
        username = user_data.get("username")
        password = user_data.get("password")
        secret_code = user_data.get("secret_code", None)

        if UserModel.query.filter_by(username=username).first():
            abort(400, message="Username already exists.")

        # Decide role based on secret_code. Configure these in environment in production.
        role = "user"
        # Example secret codes (for demo) — move to env/config in production
        ADMIN_SECRET = os.getenv("ADMIN_SECRET", "admin-secret-code")
        MOD_SECRET = os.getenv("MOD_SECRET", "mod-secret-code")
        if secret_code and secret_code == ADMIN_SECRET:
            role = "admin"
        elif secret_code and secret_code == MOD_SECRET:
            role = "mod"

        user = UserModel(username=username, type=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        # Don't return password
        return {"id": user.id, "username": user.username, "type": user.type}


@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserSchema)
    def post(self, login_data):
        username = login_data.get("username")
        password = login_data.get("password")
        user = UserModel.query.filter_by(username=username).first()
        if not user or not user.check_password(password):
            abort(401, message="Invalid credentials.")

        # create tokens. identity will be user.id
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        return {"access_token": access_token, "refresh_token": refresh_token}


@blp.route("/refresh")
class TokenRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        identity = get_jwt_identity()
        access_token = create_access_token(identity=identity)
        return {"access_token": access_token}


@blp.route("/logout_access")
class LogoutAccess(MethodView):
    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        user_id = get_jwt_identity()
        tb = TokenBlocklistModel(jti=jti, token_type="access", user_id=user_id)
        db.session.add(tb)
        db.session.commit()
        return {"message": "Access token revoked"}


@blp.route("/logout_refresh")
class LogoutRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        jti = get_jwt()["jti"]
        user_id = get_jwt_identity()
        tb = TokenBlocklistModel(jti=jti, token_type="refresh", user_id=user_id)
        db.session.add(tb)
        db.session.commit()
        return {"message": "Refresh token revoked"}
