from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario
from avigest.utils import role_required
from . import modulo_operativo_bp
from avigest import db


@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros', methods=['GET'])
@login_required
@role_required('administrador')
def listar_asignaciones_suministros(lote_id):
    """
    Vista para gestionar las asignaciones de suministros para un lote específico.
    """
    lote = Lote.query.get_or_404(lote_id)
    asignaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    inventario = Inventario.query.filter_by(tipo='suministros', activo=True).filter(Inventario.cantidad_disponible > 0).all()
    return render_template('modulo_operativo/gestion_suministros.html', lote=lote, asignaciones=asignaciones, inventario=inventario)


@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/crear', methods=['POST'])
@login_required
@role_required('administrador')
def crear_asignacion_suministros(lote_id):
    """
    Crear una nueva asignación de suministros para un lote.
    """
    inventario_id = request.form.get('inventario_id')
    cantidad_asignada = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que el producto exista y tenga suficiente cantidad disponible
    producto = Inventario.query.get_or_404(inventario_id)
    if cantidad_asignada <= 0:
        flash('La cantidad asignada debe ser mayor a 0.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

    if producto.cantidad_disponible < cantidad_asignada:
        flash('La cantidad asignada excede la cantidad disponible en el inventario.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

    # Crear la asignación
    nueva_asignacion = Asignaciones(
        lote_id=lote_id,
        inventario_id=inventario_id,
        cantidad_asignada=cantidad_asignada,
        fecha_asignacion=request.form.get('fecha_asignacion'),
        observaciones=observaciones
    )
    producto.cantidad_disponible -= cantidad_asignada
    db.session.add(nueva_asignacion)
    db.session.commit()
    flash('Asignación creada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))


@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/editar/<int:asignacion_id>', methods=['POST'])
@login_required
@role_required('administrador')
def editar_asignacion_suministros(lote_id, asignacion_id):
    """
    Editar una asignación de suministros.
    """
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    nueva_cantidad = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que la nueva cantidad no sea negativa
    if nueva_cantidad <= 0:
        flash('La cantidad asignada debe ser mayor a 0.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

    # Validar que la nueva cantidad no exceda la cantidad disponible
    diferencia = nueva_cantidad - asignacion.cantidad_asignada
    if diferencia > 0 and producto.cantidad_disponible < diferencia:
        flash('La cantidad asignada excede la cantidad disponible en el inventario.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

    # Actualizar la asignación y el inventario
    producto.cantidad_disponible -= diferencia
    asignacion.cantidad_asignada = nueva_cantidad
    asignacion.observaciones = observaciones
    db.session.commit()

    flash('Asignación actualizada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))


@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/eliminar/<int:asignacion_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_asignacion_suministros(lote_id, asignacion_id):
    """
    Eliminar una asignación de suministros.
    """
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Devolver la cantidad asignada al inventario
    producto.cantidad_disponible += asignacion.cantidad_asignada
    db.session.delete(asignacion)
    db.session.commit()
    flash('Asignación eliminada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))