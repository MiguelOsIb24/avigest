from flask import Blueprint, render_template, session, redirect, url_for, flash
from flask_login import login_required
from avigest.models import Lote

# Crear el Blueprint
dashboard_lotes_empleado_bp = Blueprint('dashboard_lotes_empleado', __name__, template_folder='../../templates/lotes')

@dashboard_lotes_empleado_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    # Obtener el ID del lote seleccionado desde la sesión
    lote_id = session.get('lote_id')
    if not lote_id:
        flash('Por favor selecciona un lote primero.', 'warning')
        return redirect(url_for('empleado.dashboard'))  # Redirigir al dashboard principal si no hay lote seleccionado

    # Consultar el lote en la base de datos
    lote = Lote.query.get_or_404(lote_id)

    # Renderizar la plantilla con la información del lote
    return render_template('lotes/dashboard_lotes_empleado.html', lote=lote)