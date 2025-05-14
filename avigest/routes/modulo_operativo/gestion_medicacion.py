"""
Módulo de Gestión de Medicación.

Este módulo contiene las rutas necesarias para gestionar las asignaciones de medicación
para un lote específico, incluyendo la creación, edición y eliminación de asignaciones.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario
from avigest.utils import role_required
from . import modulo_operativo_bp
from avigest import db

@modulo_operativo_bp.route('/gestion/<int:lote_id>/medicacion', methods=['GET'])
@login_required
@role_required('admin', 'operativo')
def listar_asignaciones_medicacion(lote_id):
    """
    Ruta para listar las asignaciones de medicación de un lote específico.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.

    Retorna:
        - Una plantilla HTML con las asignaciones de medicación y el inventario disponible.
    """
    # Obtener el lote y las asignaciones relacionadas
    lote = Lote.query.get_or_404(lote_id)
    asignaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    # Obtener el inventario de medicamentos disponibles
    inventario = Inventario.query.filter_by(tipo='medicamentos', activo=True).filter(Inventario.cantidad_disponible > 0).all()
    # Renderizar la plantilla con los datos
    return render_template('modulo_operativo/gestion_medicacion.html', lote_nombre=lote.nombre, lote=lote, asignaciones=asignaciones, inventario=inventario)

@modulo_operativo_bp.route('/gestion/<int:lote_id>/medicacion/crear', methods=['POST'])
@login_required
@role_required('admin', 'operativo')
def crear_asignacion_medicacion(lote_id):
    """
    Ruta para crear una nueva asignación de medicación.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.

    Valida la cantidad disponible en el inventario antes de crear la asignación.
    """
    # Obtener datos del formulario
    inventario_id = request.form.get('inventario_id')
    cantidad_asignada = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que el producto exista y tenga suficiente cantidad disponible
    producto = Inventario.query.get_or_404(inventario_id)
    if cantidad_asignada <= 0:
        flash('La cantidad asignada debe ser mayor a 0.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

    if producto.cantidad_disponible < cantidad_asignada:
        flash('La cantidad asignada excede la cantidad disponible en el inventario.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

    # Crear la nueva asignación y actualizar el inventario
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
    return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

@modulo_operativo_bp.route('/gestion/<int:lote_id>/medicacion/editar/<int:asignacion_id>', methods=['POST'])
@login_required
@role_required('admin', 'operativo')
def editar_asignacion_medicacion(lote_id, asignacion_id):
    """
    Ruta para editar una asignación de medicación existente.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.
        - asignacion_id (int): ID de la asignación a editar.

    Valida la nueva cantidad asignada y actualiza el inventario.
    """
    # Obtener la asignación y el producto relacionado
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Obtener los nuevos datos del formulario
    nueva_cantidad = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que la nueva cantidad sea válida
    if nueva_cantidad <= 0:
        flash('La cantidad asignada debe ser mayor a 0.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

    # Validar que la nueva cantidad no exceda la cantidad disponible
    diferencia = nueva_cantidad - asignacion.cantidad_asignada
    if diferencia > 0 and producto.cantidad_disponible < diferencia:
        flash('La cantidad asignada excede la cantidad disponible en el inventario.', 'danger')
        return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

    # Actualizar la asignación y el inventario
    producto.cantidad_disponible -= diferencia
    asignacion.cantidad_asignada = nueva_cantidad
    asignacion.observaciones = observaciones
    db.session.commit()

    flash('Asignación actualizada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))

@modulo_operativo_bp.route('/gestion/<int:lote_id>/medicacion/eliminar/<int:asignacion_id>', methods=['POST'])
@login_required
@role_required('admin', 'operativo')
def eliminar_asignacion_medicacion(lote_id, asignacion_id):
    """
    Ruta para eliminar una asignación de medicación.

    Parámetros:
        - lote_id (int): ID del lote seleccionado.
        - asignacion_id (int): ID de la asignación a eliminar.

    Devuelve la cantidad asignada al inventario y elimina el registro.
    """
    # Obtener la asignación y el producto relacionado
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Devolver la cantidad asignada al inventario
    producto.cantidad_disponible += asignacion.cantidad_asignada
    db.session.delete(asignacion)
    db.session.commit()
    flash('Asignación eliminada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_medicacion', lote_id=lote_id))