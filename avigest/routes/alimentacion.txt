from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required

from avigest.extensions import db
from datetime import datetime
from avigest.models import  Alimentacion, Lote
from avigest.utils import role_required

alimentacion_bp = Blueprint('alimentacion', __name__, template_folder='../templates/alimentacion')
@login_required
@role_required('administrador')

# Listar alimentaciones de alimentación para un lote específico
@alimentacion_bp.route('/lotes/<int:lote_id>/alimentacion', methods=['GET'])
@login_required
@role_required('administrador')
def listar_alimentacion(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    alimentaciones = Alimentacion.query.filter_by(lote_id=lote_id).order_by(Alimentacion.fecha).all()
    return render_template('listar_alimentacion.html', lote=lote, alimentaciones=alimentaciones)

# Crear un nuevo registro de alimentación
@alimentacion_bp.route('/lotes/<int:lote_id>/alimentacion/nuevo', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def registrar_alimentacion(lote_id):
    lote = Lote.query.get_or_404(lote_id)  # Obtener el lote correspondiente

    if request.method == 'POST':
        fecha = request.form.get('fecha')
        cantidad_alimento = float(request.form.get('cantidad_alimento'))
        tipo = request.form.get('tipo', '')
        observaciones = request.form.get('observaciones', '')

        # Validaciones
        if cantidad_alimento <= 0:
            flash('La cantidad de alimento debe ser mayor a cero.', 'danger')
        else:
            # Crear un nuevo registro de alimentación
            nuevo_registro = Alimentacion(
                lote_id=lote_id,
                fecha=datetime.strptime(fecha, '%Y-%m-%d'),
                cantidad_alimento=cantidad_alimento,
                tipo=tipo,
                observaciones=observaciones
            )
            try:
                db.session.add(nuevo_registro)
                db.session.commit()
                flash('Registro de alimentación añadido correctamente.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error al guardar el registro: {e}', 'danger')

        return redirect(url_for('alimentacion.listar_alimentacion', lote_id=lote_id))

    return render_template('registrar_alimentacion.html', lote=lote)

@alimentacion_bp.route('/alimentacion/editar/<int:id>', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def editar_alimentacion(id):
    registro = Alimentacion.query.get_or_404(id)

    if request.method == 'POST':
        # Capturar datos del formulario
        registro.fecha = request.form['fecha']
        registro.cantidad_alimento = request.form['cantidad_alimento']
        registro.tipo = request.form.get('tipo', None)
        registro.observaciones = request.form.get('observaciones', None)

        # Guardar cambios en la base de datos
        db.session.commit()
        flash('Registro de alimentación actualizado correctamente.', 'success')
        return redirect(url_for('alimentacion.listar_alimentacion', lote_id=registro.lote_id))

    # Pasar 'registro' al contexto para renderizar correctamente en la plantilla
    return render_template('editar_alimentacion.html', registro=registro)


# Eliminar un registro
@alimentacion_bp.route('/alimentacion/eliminar/<int:id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_alimentacion(id):
    registro = Alimentacion.query.get_or_404(id)
    lote_id = registro.lote_id
    db.session.delete(registro)
    db.session.commit()
    flash('Registro de alimentación eliminado.', 'success')
    return redirect(url_for('alimentacion.listar_alimentacion', lote_id=lote_id))

@alimentacion_bp.route('/seleccionar', methods=['GET']) 
@login_required
@role_required('administrador')
def seleccionar_lote():
    lotes = Lote.query.all()  # Recupera todos los lotes de la base de datos
    return render_template('alimentacion/seleccionar_lote.html', lotes=lotes)

