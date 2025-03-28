from flask import Blueprint

# Definir el Blueprint
modulo_operativo_bp = Blueprint('modulo_operativo', __name__, template_folder='../../templates/modulo_operativo')

# Importar las rutas que usan el Blueprint
from . import dashboard_modulo_operativo
from . import gestion_alimentacion
from . import gestion_medicacion
from . import gestion_suministros


