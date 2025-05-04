from flask import render_template, session, redirect, url_for, flash
from flask_login import login_required, current_user
from avigest.models import Lote
from . import modulo_operativo_bp


@modulo_operativo_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    if current_user.rol == 'empleado':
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
        
        return render_template('modulo_operativo/dashboard_modulo_operativo_empleado.html')
    else:
        # Redirigir al dashboard del administrador
        lotes = Lote.query.all()  # Obtener todos los lotes registrados
        return render_template('modulo_operativo/dashboard_modulo_operativo.html', lotes=lotes)


@modulo_operativo_bp.route('/gestion/<int:lote_id>/<string:tipo>', methods=['GET'])
@login_required
def gestion(lote_id, tipo):
    """
    Vista para gestionar asignaciones de un lote específico y tipo (medicación, alimentación, suministros).
    """
    # Aquí puedes cargar los datos necesarios para la vista
    return render_template('modulo_operativo/gestion_modulo_operativo.html', lote_id=lote_id, tipo=tipo)