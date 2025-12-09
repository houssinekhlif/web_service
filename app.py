# app.py (replace create_app with the following)
from flask import Flask
import os
from db import db
from flask_smorest import Api
from resources.course_item import blp as CourseItemBlueprint
from resources.auth import blp as UserAuthBlueprint
from resources.specialization import blp as SpecializationBlueprint
from flask_jwt_extended import JWTManager
from models.user import UserModel
from models.token_blocklist import TokenBlocklistModel

def create_app(db_url=None):
    app = Flask(__name__)
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY", "super-secret-key")
    app.config["PROPAGATE_EXCEPTIONS"] = True
    app.config["API_TITLE"] = "Specialization REST API"
    app.config["API_VERSION"] = "v1"
    app.config["OPENAPI_VERSION"] = "3.0.3"
    app.config["OPENAPI_URL_PREFIX"] = "/"
    app.config["OPENAPI_SWAGGER_UI_PATH"] = "/swagger-ui/"
    app.config["OPENAPI_SWAGGER_UI_URL"] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist@4/"
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url or os.getenv("DATABASE_URL", "sqlite:///data.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    jwt = JWTManager(app)

    api = Api(app)

    @app.before_request
    def create_tables():
        db.create_all()

    # Register blueprints
    api.register_blueprint(CourseItemBlueprint)
    api.register_blueprint(SpecializationBlueprint)
    api.register_blueprint(UserAuthBlueprint)

    # Add claims to access token (so we can store roles inside tokens)
    @jwt.additional_claims_loader
    def add_claims_to_access_token(identity):
        user = UserModel.query.get(int(identity))
        if not user:
            return {}
        return {"type": user.type}

    # Check if token is revoked (logout support)
    @jwt.token_in_blocklist_loader
    def check_if_token_revoked(jwt_header, jwt_payload):
        jti = jwt_payload.get("jti")
        if not jti:
            return True
        from models.token_blocklist import TokenBlocklistModel
        return TokenBlocklistModel.query.filter_by(jti=jti).first() is not None

    # Optional: customize responses when token errors happen
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return {"msg": "Token has been revoked"}, 401

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return {"msg": "Token has expired"}, 401

    @jwt.invalid_token_loader
    def invalid_token_callback(err):
        return {"msg": "Invalid token"}, 422

    @jwt.unauthorized_loader
    def missing_token_callback(err):
        return {"msg": "Missing token"}, 401

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=5000, debug=True)
