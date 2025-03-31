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
    cantidad_inicial = request.form.get('cantidad_disponible')  # Usamos el valor ingresado como cantidad inicial
    fecha_ingreso = request.form.get('fecha_ingreso')
    observaciones = request.form.get('observaciones')

    if not nombre or not unidad or not cantidad_inicial or int(cantidad_inicial) <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad mayor a 0.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

    nuevo_producto = Inventario(
        nombre=nombre,
        unidad=unidad,
        tipo='alimentacion',
        cantidad_inicial=int(cantidad_inicial),  # Registrar cantidad inicial
        cantidad_disponible=int(cantidad_inicial),  # Inicialmente igual a la cantidad inicial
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
    nueva_cantidad_inicial = int(request.form.get('cantidad_inicial'))  # Actualizar cantidad inicial
    producto.observaciones = request.form.get('observaciones')

    # Validar que la nueva cantidad inicial no sea menor que la cantidad gastada
    if nueva_cantidad_inicial < (producto.cantidad_inicial - producto.cantidad_disponible):
        flash('La cantidad inicial no puede ser menor que la cantidad ya utilizada.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

    producto.cantidad_disponible += (nueva_cantidad_inicial - producto.cantidad_inicial)  # Ajustar cantidad disponible
    producto.cantidad_inicial = nueva_cantidad_inicial

    if not producto.nombre or not producto.unidad or producto.cantidad_inicial <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad inicial mayor a 0.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

    db.session.commit()
    flash('Producto actualizado exitosamente.', 'success')
    return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))


@alimentacion_bp.route('/eliminar/<int:producto_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_producto(producto_id):
    producto = Inventario.query.get_or_404(producto_id)

    # Verificar si hay asignaciones relacionadas
    if producto.asignaciones:
        flash('No se puede eliminar el producto porque tiene asignaciones relacionadas.', 'danger')
        return redirect(url_for('inventario.alimentacion.gestion_alimentacion'))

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