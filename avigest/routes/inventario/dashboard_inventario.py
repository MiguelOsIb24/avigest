from flask import Blueprint, render_template
from flask_login import login_required
from avigest.utils import role_required

# Crear el Blueprint para el dashboard de inventario
dashboard_inventario_bp = Blueprint('dashboard_inventario', __name__)

@dashboard_inventario_bp.route('/dashboard')
@login_required
@role_required('administrador')
def dashboard():
    """
    Renderiza el panel principal del inventario.
    """
    return render_template('inventario/dashboard_inventario.html')
