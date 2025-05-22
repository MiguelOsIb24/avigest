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
from avigest.models import Lote, Enfermedades
from avigest.extensions import db
from flask_login import login_required

enfermedades_bp = Blueprint('enfermedades', __name__, url_prefix='/enfermedades')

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

    flash("Enfermedad registrada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=lote_id))

@enfermedades_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_enfermedad(id):
    enfermedad = Enfermedades.query.get_or_404(id)
    lote_id = enfermedad.lote_id
    db.session.delete(enfermedad)
    db.session.commit()

    flash("Enfermedad eliminada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=lote_id))


@enfermedades_bp.route('/editar/<int:id>', methods=['POST'])
@login_required
def editar_enfermedad(id):
    enfermedad = Enfermedades.query.get_or_404(id)
    enfermedad.enfermedad = request.form.get('enfermedad')
    enfermedad.sintomas = request.form.get('sintomas')
    enfermedad.acciones_correctivas = request.form.get('acciones_correctivas')
    enfermedad.fecha = request.form.get('fecha')

    db.session.commit()

    flash("Enfermedad actualizada correctamente.", "success")
    return redirect(url_for('modulo_gestion.enfermedades.listar_enfermedades', lote_id=enfermedad.lote_id))