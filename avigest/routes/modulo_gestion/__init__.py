from flask import Blueprint

# Crear el blueprint para el módulo de gestión
modulo_gestion_bp = Blueprint('modulo_gestion', __name__, url_prefix='/gestion')

# Importar las rutas del módulo
from . import dashboard_gestion
from .mortalidad_gestion import mortalidad_gestion_bp
from .peso_promedio_gestion import peso_promedio_bp
from .enfermedades import enfermedades_bp  # Importar el blueprint de Enfermedades

# Registrar los blueprints de los submódulos
modulo_gestion_bp.register_blueprint(mortalidad_gestion_bp)
modulo_gestion_bp.register_blueprint(peso_promedio_bp)
modulo_gestion_bp.register_blueprint(enfermedades_bp)  # Registrar el blueprint de Enfermedades