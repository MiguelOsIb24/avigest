from flask import Blueprint
from .reporte_mortalidad import reporte_mortalidad_bp
from .reporte_suministros import reporte_suministros_bp
from .reporte_alimentos import reporte_alimentos_bp
from .reporte_medicacion import reporte_medicacion_bp
from .reporte_general import reporte_general_bp
from .reporte_empleados import reporte_empleados_bp  # Nuevo módulo

modulo_reportes_bp = Blueprint('modulo_reportes', __name__, url_prefix='/reportes')

modulo_reportes_bp.register_blueprint(reporte_mortalidad_bp)
modulo_reportes_bp.register_blueprint(reporte_suministros_bp)
modulo_reportes_bp.register_blueprint(reporte_alimentos_bp)
modulo_reportes_bp.register_blueprint(reporte_medicacion_bp)
modulo_reportes_bp.register_blueprint(reporte_general_bp)
modulo_reportes_bp.register_blueprint(reporte_empleados_bp)  # Registrar el nuevo blueprint