from flask_login import current_user
from functools import wraps
from flask import abort

def role_required(role):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Verificar si el usuario tiene el rol requerido
            if not current_user.is_authenticated or current_user.rol != role:
                abort(403)  # Retorna un error 403 (Acceso prohibido)
            return func(*args, **kwargs)
        return wrapper
    return decorator
