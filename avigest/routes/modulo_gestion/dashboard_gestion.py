from flask import flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required
from avigest.models import Lote, Mortalidad
from . import modulo_gestion_bp

@modulo_gestion_bp.route('/')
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
        
        return render_template('modulo_gestion/dashboard_modulo_gestion_empleado.html', lote=lote)
    else:
        # Redirigir al dashboard del administrador
        lotes = Lote.query.all()  # Obtener todos los lotes registrados
        return render_template('modulo_gestion/dashboard.html', lotes=lotes)


@modulo_gestion_bp.route('/<int:lote_id>')
@login_required
def dashboard_lote(lote_id):
    """
    Mostrar información específica de un lote.
    """
    lote = Lote.query.get_or_404(lote_id)
    return render_template('modulo_gestion/dashboard.html', lote=lote)

# @modulo_gestion_bp.route('/mortalidad/<int:lote_id>')
# @login_required
# def gestionar_mortalidad(lote_id):
#     """
#     Mostrar la gestión de mortalidad para un lote específico.
#     """
#     lote = Lote.query.get_or_404(lote_id)
#     registros = Mortalidad.query.filter_by(lote_id=lote_id).all()
#     cantidad_aves = lote.cantidad_aves
#     numero_decesos = sum([registro.numero_decesos for registro in registros])
#     porcentaje_mortalidad = (numero_decesos / cantidad_aves) * 100 if cantidad_aves > 0 else 0

#     return render_template(
#         'modulo_gestion/mortalidad/mortalidad_gestion.html',
#         lote=lote,
#         registros=registros,
#         cantidad_aves=cantidad_aves,
#         numero_decesos=numero_decesos,
#         porcentaje_mortalidad=porcentaje_mortalidad
#     )