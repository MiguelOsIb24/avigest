from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario, LogModificaciones
from avigest.utils import role_required
from . import modulo_operativo_bp
from avigest import db

# Ruta para listar las asignaciones de suministros de un lote específico
@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros', methods=['GET'])
@login_required
def listar_asignaciones_suministros(lote_id):
    """
    Muestra las asignaciones de suministros y el inventario disponible para un lote.
    """
    # Obtener el lote y las asignaciones relacionadas
    lote = Lote.query.get_or_404(lote_id)
    asignaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    # Obtener el inventario disponible de suministros
    inventario = Inventario.query.filter_by(tipo='suministros', activo=True).filter(Inventario.cantidad_disponible > 0).all()
    return render_template('modulo_operativo/gestion_suministros.html', lote=lote, asignaciones=asignaciones, inventario=inventario)

# Ruta para crear una nueva asignación de suministros
@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/crear', methods=['POST'])
@login_required
def crear_asignacion_suministros(lote_id):
    """
    Permite crear una nueva asignación de suministros para un lote.
    """
    # Obtener datos del formulario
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

    # Crear la asignación y actualizar el inventario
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
        submodulo='Suministros',
        accion='Crear',
        descripcion=f'Asignación creada para el lote {lote_id} con {cantidad_asignada} unidades de {producto.nombre}.'
    )

    flash('Asignación creada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

# Ruta para editar una asignación existente
@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/editar/<int:asignacion_id>', methods=['POST'])
@login_required
def editar_asignacion_suministros(lote_id, asignacion_id):
    """
    Permite editar una asignación de suministros existente.
    """
    # Obtener la asignación y el producto relacionado
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Obtener nueva cantidad y observaciones del formulario
    nueva_cantidad = int(request.form.get('cantidad_asignada'))
    observaciones = request.form.get('observaciones')

    # Validar que la nueva cantidad sea válida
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

    registrar_log(
        usuario_id=current_user.id,
        modulo='Operativo',
        submodulo='Suministros',
        accion='Editar',
        descripcion=f'Asignación editada para el lote {lote_id}. Nueva cantidad: {nueva_cantidad} unidades.'
    )

    flash('Asignación actualizada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

# Ruta para eliminar una asignación existente
@modulo_operativo_bp.route('/gestion/<int:lote_id>/suministros/eliminar/<int:asignacion_id>', methods=['POST'])
@login_required
def eliminar_asignacion_suministros(lote_id, asignacion_id):
    """
    Permite eliminar una asignación de suministros.
    """
    # Obtener la asignación y el producto relacionado
    asignacion = Asignaciones.query.get_or_404(asignacion_id)
    producto = Inventario.query.get_or_404(asignacion.inventario_id)

    # Devolver la cantidad asignada al inventario
    producto.cantidad_disponible += asignacion.cantidad_asignada
    db.session.delete(asignacion)
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Operativo',
        submodulo='Suministros',
        accion='Eliminar',
        descripcion=f'Asignación eliminada para el lote {lote_id}.'
    )

    flash('Asignación eliminada exitosamente.', 'success')
    return redirect(url_for('modulo_operativo.listar_asignaciones_suministros', lote_id=lote_id))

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