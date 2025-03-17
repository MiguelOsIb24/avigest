from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.extensions import db
from avigest.models import Mortalidad, Lote
from datetime import datetime

mortalidad_bp = Blueprint('mortalidad', __name__, template_folder='../templates/mortalidad')
@login_required

@mortalidad_bp.route('/lotes/<int:lote_id>/mortalidad', methods=['GET'])
@login_required
def listar_mortalidad(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    mortalidades = Mortalidad.query.filter_by(lote_id=lote_id).all()
    return render_template('listar_mortalidad.html', lote=lote, mortalidades=mortalidades)

@mortalidad_bp.route('/lotes/<int:lote_id>/mortalidad/nuevo', methods=['GET', 'POST'])
@login_required
def registrar_mortalidad(lote_id):
    lote = Lote.query.get_or_404(lote_id)  # Obtener el lote correspondiente

    if request.method == 'POST':
        # Obtener datos del formulario
        fecha = request.form.get('fecha')
        cantidad = request.form.get('cantidad')
        observaciones = request.form.get('observaciones')

        # Validaciones
        if not fecha or not cantidad or int(cantidad) <= 0:
            flash('Por favor, ingresa una fecha válida y una cantidad mayor a 0.', 'danger')
        elif int(cantidad) > lote.cantidad_aves:  # Validar que la mortalidad no exceda el número de aves
            flash('La cantidad de decesos no puede exceder el número de aves en el lote.', 'danger')
        elif datetime.strptime(fecha, '%Y-%m-%d').date() < lote.fecha_ingreso:  # Validar la fecha mínima
            flash('La fecha no puede ser anterior a la fecha de ingreso del lote.', 'danger')
        else:
            # # Calcular el total acumulado y porcentaje de mortalidad
            # mortalidades_previas = Mortalidad.query.filter_by(lote_id=lote_id).all()
            # total_acumulado = sum(m.cantidad for m in mortalidades_previas) + int(cantidad)
            # porcentaje_mortalidad = (total_acumulado / lote.cantidad_aves) * 100

            # Crear un nuevo registro de mortalidad
            nuevo_registro = Mortalidad(
                lote_id=lote_id,
                fecha=datetime.strptime(fecha, '%Y-%m-%d'),
                cantidad=int(cantidad),
                observaciones=observaciones,
                # total_acumulado=total_acumulado,
                # porcentaje_mortalidad=porcentaje_mortalidad
            )
            try:
                db.session.add(nuevo_registro)
                db.session.commit()
                flash('Registro de mortalidad añadido correctamente.', 'success')
                return redirect(url_for('mortalidad.listar_mortalidad', lote_id=lote_id))
            except Exception as e:
                db.session.rollback()
                flash(f'Error al guardar el registro: {e}', 'danger')

    return render_template('registrar_mortalidad.html', lote=lote)




@mortalidad_bp.route('/mortalidad/editar/<int:mortalidad_id>', methods=['GET', 'POST'])
@login_required
def editar_mortalidad(mortalidad_id):
    mortalidad = Mortalidad.query.get_or_404(mortalidad_id)
    lote = mortalidad.lote  # Obtener el lote asociado

    if request.method == 'POST':
        # Obtener datos del formulario
        fecha = request.form.get('fecha')
        cantidad = int(request.form.get('cantidad'))
        observaciones = request.form.get('observaciones')

        # Validaciones
        if cantidad > lote.cantidad_aves:
            flash('La cantidad de decesos no puede exceder el número de aves en el lote.', 'danger')
        else:
            # Actualizar datos del registro
            mortalidad.fecha = datetime.strptime(fecha, '%Y-%m-%d')
            mortalidad.cantidad = cantidad
            mortalidad.observaciones = observaciones

            # Recalcular total acumulado y porcentaje
            mortalidades = Mortalidad.query.filter_by(lote_id=lote.id).all()
            total_acumulado = sum(m.cantidad for m in mortalidades)
            porcentaje_mortalidad = (total_acumulado / lote.cantidad_aves) * 100

            mortalidad.total_acumulado = total_acumulado
            mortalidad.porcentaje_mortalidad = porcentaje_mortalidad

            try:
                db.session.commit()
                flash('Registro actualizado correctamente.', 'success')
                return redirect(url_for('mortalidad.listar_mortalidad', lote_id=lote.id))
            except Exception as e:
                db.session.rollback()
                flash(f'Error al actualizar el registro: {e}', 'danger')

    return render_template('editar_mortalidad.html', mortalidad=mortalidad, lote=lote)


@mortalidad_bp.route('/mortalidad/eliminar/<int:mortalidad_id>', methods=['POST'])
@login_required
def eliminar_mortalidad(mortalidad_id):
    mortalidad = Mortalidad.query.get_or_404(mortalidad_id)
    lote = mortalidad.lote  # Obtener el lote asociado

    try:
        db.session.delete(mortalidad)
        db.session.commit()

        # Recalcular total acumulado y porcentaje
        mortalidades = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_acumulado = sum(m.cantidad for m in mortalidades)
        porcentaje_mortalidad = (total_acumulado / lote.cantidad_aves) * 100

        lote.numero_de_decesos = total_acumulado
        lote.tasa_mortalidad = porcentaje_mortalidad

        db.session.commit()
        flash('Registro eliminado correctamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar el registro: {e}', 'danger')

    return redirect(url_for('mortalidad.listar_mortalidad', lote_id=mortalidad.lote_id))

    
@mortalidad_bp.route('/', methods=['GET'])
def seleccionar_lote():
    lotes = Lote.query.all()
    return render_template('mortalidad/seleccionar_lote.html', lotes=lotes)
