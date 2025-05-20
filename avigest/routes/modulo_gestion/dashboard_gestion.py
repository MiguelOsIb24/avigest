from flask import flash, redirect, render_template, session, url_for
from flask_login import login_required
from avigest.models import Lote
from . import modulo_gestion_bp

@modulo_gestion_bp.route('/')
@login_required
def dashboard():
    # Verificar si el lote está seleccionado
    if 'lote_id' not in session:
        flash('Por favor selecciona un lote primero.', 'warning')
        return redirect(url_for('empleado.dashboard'))  # Redirigir al dashboard principal del empleado
    
    # Obtener el nombre del lote seleccionado
    lote = Lote.query.get(session['lote_id'])
    if lote:
        session['lote_nombre'] = lote.nombre  # Aseguramos que el nombre del lote esté en la sesión
    else:
        flash('El lote seleccionado no existe.', 'danger')
        return redirect(url_for('empleado.dashboard'))  # Redirigir si el lote no es válido
    
    # Reutilizar la plantilla del módulo operativo
    return render_template('modulo_operativo/dashboard_modulo_operativo_empleado.html', lote=lote)


@modulo_gestion_bp.route('/<int:lote_id>')
@login_required
def dashboard_lote(lote_id):
    """
    Mostrar información específica de un lote.
    """
    lote = Lote.query.get_or_404(lote_id)
    return render_template('modulo_gestion/dashboard_modulo_gestion_empleado.html', lote=lote)
