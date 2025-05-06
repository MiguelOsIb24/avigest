from flask import Blueprint

# Definir el Blueprint
modulo_operativo_bp = Blueprint('modulo_operativo', __name__, template_folder='../../templates/modulo_operativo')

# Importar las rutas que usan el Blueprint
from . import dashboard_modulo_operativo  # Rutas relacionadas con el dashboard del módulo operativo
from . import gestion_alimentacion  # Rutas para gestionar asignaciones de alimentación
from . import gestion_medicacion  # Rutas para gestionar asignaciones de medicación
from . import gestion_suministros  # Rutas para gestionar asignaciones de suministros


