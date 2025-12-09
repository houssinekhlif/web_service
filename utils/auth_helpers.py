# utils/auth_helpers.py
from flask_jwt_extended import get_jwt
from functools import wraps
from flask_smorest import abort

def requires_role(role):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            claims = get_jwt()
            user_type = claims.get("type")
            if not user_type:
                abort(403, message="Missing role claim")
            allowed = False
            # you can compare hierarchy or equality. Example: admin > mod > user
            hierarchy = {"user": 1, "mod": 2, "admin": 3}
            if hierarchy.get(user_type, 0) >= hierarchy.get(role, 0):
                allowed = True
            if not allowed:
                abort(403, message="Insufficient privileges")
            return fn(*args, **kwargs)
        return decorator
    return wrapper
