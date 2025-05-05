from flask import Blueprint

# Importar el nuevo blueprint
from .dashboard_lotes_empleado import dashboard_lotes_empleado_bp

# Crear el Blueprint principal para lotes
lotes_dashboard_empleado_bp = Blueprint('lotes', __name__, template_folder='../../templates/lotes')

# Registrar el nuevo blueprint
lotes_dashboard_empleado_bp.register_blueprint(dashboard_lotes_empleado_bp, url_prefix='/lotes/empleado')