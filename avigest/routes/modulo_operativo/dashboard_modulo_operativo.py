"""
Módulo de Dashboard del Módulo Operativo.

Este módulo contiene las rutas necesarias para gestionar el dashboard del módulo operativo,
permitiendo a los usuarios visualizar y gestionar asignaciones de alimentación, medicación y suministros.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import render_template, session, redirect, url_for, flash
from flask_login import login_required
from avigest.models import Lote
from . import modulo_operativo_bp

@modulo_operativo_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    """
    Ruta para mostrar el dashboard del módulo operativo.

    - Verifica si hay un lote seleccionado en la sesión.
    - Muestra el dashboard del módulo operativo para el lote seleccionado.

    Retorna:
        - Una plantilla HTML con el dashboard del módulo operativo.
    """
    # Verificar si el lote está seleccionado
    if 'lote_id' not in session:
        flash('Por favor selecciona un lote primero.', 'warning')
        return redirect(url_for('empleado.dashboard'))  # Redirigir al dashboard principal del empleado

    # Obtener el lote seleccionado
    lote = Lote.query.get(session['lote_id'])
    if lote:
        session['lote_nombre'] = lote.nombre  # Asegurar que el nombre del lote esté en la sesión
    else:
        flash('El lote seleccionado no existe.', 'danger')
        return redirect(url_for('empleado.dashboard'))  # Redirigir si el lote no es válido

    # Renderizar el dashboard del módulo operativo
    return render_template('modulo_operativo/dashboard_modulo_operativo_empleado.html', lote=lote)


@modulo_operativo_bp.route('/gestion/<int:lote_id>/<string:tipo>', methods=['GET'])
@login_required
def gestion(lote_id, tipo):
    """
    Ruta para gestionar asignaciones de un lote específico según el tipo.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.
        - tipo (str): Tipo de asignación (medicación, alimentación, suministros).

    Retorna:
        - Una plantilla HTML para gestionar las asignaciones del tipo especificado.
    """
    return render_template('modulo_operativo/gestion_modulo_operativo.html', lote_id=lote_id, tipo=tipo)