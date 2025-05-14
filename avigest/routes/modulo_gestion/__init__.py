"""
Este archivo inicializa el módulo de gestión en la aplicación Flask.

- Se crea un blueprint llamado 'modulo_gestion' con el prefijo de URL '/gestion'.
- Se importan y registran los blueprints de los submódulos:
  - dashboard_gestion: Contiene las rutas principales del módulo.
  - mortalidad_gestion: Maneja las rutas relacionadas con la gestión de mortalidad.
  - peso_promedio_gestion: Gestiona las rutas para el cálculo del peso promedio.
  - enfermedades: Administra las rutas relacionadas con enfermedades.
"""

from flask import Blueprint

# Crear el blueprint para el módulo de gestión
modulo_gestion_bp = Blueprint('modulo_gestion', __name__, url_prefix='/gestion')

# Importar las rutas del módulo
from . import dashboard_gestion
from .mortalidad_gestion import mortalidad_gestion_bp
from .peso_promedio_gestion import peso_promedio_bp  # Importar el nuevo submódulo
from .enfermedades import enfermedades_bp 

# Registrar los blueprints de los submódulos
modulo_gestion_bp.register_blueprint(mortalidad_gestion_bp)
modulo_gestion_bp.register_blueprint(peso_promedio_bp)  # Registrar el nuevo submódulo
modulo_gestion_bp.register_blueprint(enfermedades_bp)