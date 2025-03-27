from flask import Blueprint

# Importar los Blueprints de los submódulos
from .dashboard_inventario import dashboard_inventario_bp
from .alimentacion_inventario import alimentacion_bp
from .medicacion_inventario import medicacion_bp
from .suministros_inventario import suministros_bp  # Importar el nuevo Blueprint

# Crear un Blueprint principal para inventario
inventario_bp = Blueprint('inventario', __name__)

# Registrar los Blueprints de los submódulos
inventario_bp.register_blueprint(dashboard_inventario_bp, url_prefix='/dashboard')
inventario_bp.register_blueprint(alimentacion_bp, url_prefix='/alimentacion')
inventario_bp.register_blueprint(medicacion_bp, url_prefix='/medicacion')
inventario_bp.register_blueprint(suministros_bp, url_prefix='/suministros')  # Registrar el nuevo Blueprint