"""
Módulo de Gestión de Alimentación.

Este módulo contiene las rutas necesarias para gestionar las asignaciones de alimentación
para un lote específico, incluyendo la creación, edición y eliminación de asignaciones.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario, LogModificaciones
from avigest.utils import role_required
from . import modulo_operativo_bp
from avigest.extensions import db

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

@modulo_operativo_bp.route('/gestion/<int:lote_id>/alimentacion', methods=['GET'])
@login_required
def listar_asignaciones_alimentacion(lote_id):
    """
    Ruta para listar las asignaciones de alimentación de un lote específico.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.

    Retorna:
        - Una plantilla HTML con las asignaciones de alimentación y el inventario disponible.
    """
    lote = Lote.query.get_or_404(lote_id)
    asignaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    inventario = Inventario.query.filter_by(tipo='alimentacion', activo=True).filter(Inventario.cantidad_disponible > 0).all()
    return render_template('modulo_operativo/gestion_alimentacion.html', lote=lote, asignaciones=asignaciones, inventario=inventario)

@modulo_operativo_bp.route('/gestion/<int:lote_id>/alimentacion/crear', methods=['POST'])
@login_required
def crear_asignacion_alimentacion(lote_id):
    """
    Ruta para crear una nueva asignación de alimentación.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.

    Valida la cantidad disponible en el inventario antes de crear la asignación.
    """
    inventario_id = request.form.get('inventario_id')
    cantidad_asignada = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que el producto exista y tenga suficiente cantidad disponible
    producto = Inventario.query.get_or_404(inventario_id)
    if producto.cantidad_disponible < cantidad_asignada:
        flash('La cantidad asignada excede la cantidad disponible.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))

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
    registrar_log(
        usuario_id=current_user.id,
        modulo='Operativo',
        submodulo='Alimentación',
        accion='Crear',
        descripcion=f'Asignación creada para el lote {lote_id} con {cantidad_asignada} unidades de {producto.nombre}.'
    )
    flash('Asignación creada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))

@modulo_operativo_bp.route('/gestion/<int:lote_id>/alimentacion/editar/<int:asignacion_id>', methods=['POST'])
@login_required
def editar_asignacion_alimentacion(lote_id, asignacion_id):
    """
    Ruta para editar una asignación de alimentación existente.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.
        - asignacion_id (int): ID de la asignación a editar.

    Valida la nueva cantidad asignada y actualiza el inventario.
    """
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    nueva_cantidad = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que la nueva cantidad no sea negativa
    if nueva_cantidad <= 0:
        flash('La cantidad asignada debe ser mayor a 0.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))

    # Validar que la nueva cantidad no exceda la cantidad disponible
    diferencia = nueva_cantidad - asignacion.cantidad_asignada
    if diferencia > 0 and producto.cantidad_disponible < diferencia:
        flash('La cantidad asignada excede la cantidad disponible en el inventario.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))

    # Actualizar la asignación y el inventario
    producto.cantidad_disponible -= diferencia
    asignacion.cantidad_asignada = nueva_cantidad
    asignacion.observaciones = observaciones
    db.session.commit()
    registrar_log(
        usuario_id=current_user.id,
        modulo='Operativo',
        submodulo='Alimentación',
        accion='Editar',
        descripcion=f'Asignación editada para el lote {lote_id}. Nueva cantidad: {nueva_cantidad} unidades.'
    )
    flash('Asignación actualizada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))

@modulo_operativo_bp.route('/gestion/<int:lote_id>/alimentacion/eliminar/<int:asignacion_id>', methods=['POST'])
@login_required
def eliminar_asignacion_alimentacion(lote_id, asignacion_id):
    """
    Ruta para eliminar una asignación de alimentación.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.
        - asignacion_id (int): ID de la asignación a eliminar.

    Devuelve la cantidad asignada al inventario y elimina el registro.
    """
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Devolver la cantidad asignada al inventario
    producto.cantidad_disponible += asignacion.cantidad_asignada
    db.session.delete(asignacion)
    db.session.commit()
    registrar_log(
        usuario_id=current_user.id,
        modulo='Operativo',
        submodulo='Alimentación',
        accion='Eliminar',
        descripcion=f'Asignación eliminada para el lote {lote_id}.'
    )
    flash('Asignación eliminada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_alimentacion', lote_id=lote_id))