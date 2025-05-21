"""
Gestión de Enfermedades.

Este archivo contiene las rutas necesarias para registrar, listar, editar y eliminar enfermedades
detectadas en los lotes. Permite llevar un control de las enfermedades y las acciones correctivas tomadas.

Rutas:
- /listar/<int:lote_id>: Lista las enfermedades de un lote específico.
- /registrar: Registra una nueva enfermedad.
- /editar/<int:id>: Edita una enfermedad existente.
- /eliminar/<int:id>: Elimina una enfermedad.

"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from avigest.models import Lote, Enfermedades, LogModificaciones
from avigest.extensions import db
from flask_login import login_required, current_user

enfermedades_bp = Blueprint('enfermedades', __name__, url_prefix='/enfermedades')

def registrar_log(usuario_id, modulo, submodulo, accion, descripcion):
    log = LogModificaciones(
        usuario_id=usuario_id,
        modulo=modulo,
        submodulo=submodulo,
        accion=accion,
        descripcion=descripcion
    )
    db.session.add(log)
    db.session.commit()

@enfermedades_bp.route('/listar/<int:lote_id>', methods=['GET'])
@login_required
def listar_enfermedades(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote_id).all()
    return render_template('modulo_gestion/enfermedades/gestion_enfermedades.html', lote=lote, enfermedades=enfermedades)

@enfermedades_bp.route('/registrar', methods=['POST'])
@login_required
def registrar_enfermedad():
    lote_id = request.form.get('lote_id')
    enfermedad = request.form.get('enfermedad')
    sintomas = request.form.get('sintomas')
    acciones_correctivas = request.form.get('acciones_correctivas')
    fecha = request.form.get('fecha')

    enfermedad_registro = Enfermedades(
        lote_id=lote_id,
        enfermedad=enfermedad,
        sintomas=sintomas,
        acciones_correctivas=acciones_correctivas,
        fecha=fecha
    )
    db.session.add(enfermedad_registro)
    db.session.commit()

    lote = Lote.query.get(lote_id)

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Enfermedades',
        accion='Registrar',
        descripcion=f'Enfermedad {enfermedad} registrada para el lote {lote.nombre}.'
    )

    flash("Enfermedad registrada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=lote_id))

@enfermedades_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_enfermedad(id):
    """
    Eliminar una enfermedad registrada para un lote.
    """
    enfermedad = Enfermedades.query.get_or_404(id)
    lote = Lote.query.get_or_404(enfermedad.lote_id)  # Retrieve the associated Lote object
    db.session.delete(enfermedad)
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Enfermedades',
        accion='Eliminar',
        descripcion=f'Enfermedad {enfermedad.enfermedad} eliminada para el lote {lote.nombre}.'  # Use the retrieved Lote object
    )

    flash("Enfermedad eliminada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=lote.id))

@enfermedades_bp.route('/editar/<int:id>', methods=['POST'])
@login_required
def editar_enfermedad(id):
    """
    Editar una enfermedad registrada para un lote.
    """
    enfermedad = Enfermedades.query.get_or_404(id)
    lote = Lote.query.get_or_404(enfermedad.lote_id)  # Retrieve the associated Lote object
    enfermedad.enfermedad = request.form.get('enfermedad')
    enfermedad.sintomas = request.form.get('sintomas')
    enfermedad.acciones_correctivas = request.form.get('acciones_correctivas')
    enfermedad.fecha = request.form.get('fecha')

    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Enfermedades',
        accion='Editar',
        descripcion=f'Enfermedad {enfermedad.enfermedad} actualizada para el lote {lote.nombre}.'  # Use the retrieved Lote object
    )

    flash("Enfermedad actualizada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=lote.id))