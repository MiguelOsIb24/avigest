from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.extensions import db
from avigest.models import Inventario
from avigest.utils import role_required

alimentacion_bp = Blueprint('alimentacion', __name__)

@alimentacion_bp.route('/', methods=['GET'])
@login_required
@role_required('administrador')
def gestion_alimentacion():
    query = request.args.get('query', '')  # Obtener el término de búsqueda desde los parámetros
    if query:
        # Filtrar productos de alimentación que coincidan con el término de búsqueda
        productos = Inventario.query.filter(
            Inventario.tipo == 'alimentacion',
            Inventario.nombre.ilike(f"%{query}%")
        ).all()
    else:
        # Si no hay búsqueda, mostrar todos los productos
        productos = Inventario.query.filter_by(tipo='alimentacion').all()

    return render_template('inventario/alimentacion_inventario.html', productos=productos, query=query)

@alimentacion_bp.route('/crear', methods=['POST'])
@login_required
@role_required('administrador')
def crear_producto():
    nombre = request.form.get('nombre')
    unidad = request.form.get('unidad')
    cantidad_disponible = request.form.get('cantidad_disponible')
    fecha_ingreso = request.form.get('fecha_ingreso')
    observaciones = request.form.get('observaciones')

    if not nombre or not unidad or not cantidad_disponible or int(cantidad_disponible) <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad mayor a 0.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

    nuevo_producto = Inventario(
        nombre=nombre,
        unidad=unidad,
        tipo='alimentacion',
        cantidad_disponible=int(cantidad_disponible),
        fecha_ingreso=fecha_ingreso,
        observaciones=observaciones
    )
    db.session.add(nuevo_producto)
    db.session.commit()
    flash('Producto creado exitosamente.', 'success')
    return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

@alimentacion_bp.route('/editar/<int:producto_id>', methods=['POST'])
@login_required
@role_required('administrador')
def editar_producto(producto_id):
    producto = Inventario.query.get_or_404(producto_id)
    producto.nombre = request.form.get('nombre')
    producto.unidad = request.form.get('unidad')
    producto.cantidad_disponible = request.form.get('cantidad_disponible')
    producto.observaciones = request.form.get('observaciones')

    if not producto.nombre or not producto.unidad or not producto.cantidad_disponible or int(producto.cantidad_disponible) <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad mayor a 0.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

    db.session.commit()
    flash('Producto actualizado exitosamente.', 'success')
    return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))


@alimentacion_bp.route('/eliminar/<int:producto_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_producto(producto_id):
    producto = Inventario.query.get_or_404(producto_id)
    db.session.delete(producto)
    db.session.commit()
    flash('Producto eliminado exitosamente.', 'success')
    return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))


## Inactivar producto
@alimentacion_bp.route('/inactivar/<int:producto_id>', methods=['POST'])
@login_required
@role_required('administrador')
def inactivar_producto(producto_id):
    producto = Inventario.query.get_or_404(producto_id)
    producto.activo = not producto.activo  # Cambiar el estado
    db.session.commit()
    flash(f'Producto {"activado" if producto.activo else "inactivado"} exitosamente.', 'success')
    return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))