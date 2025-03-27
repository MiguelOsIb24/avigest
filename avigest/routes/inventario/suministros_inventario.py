from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.extensions import db
from avigest.models import Inventario
from avigest.utils import role_required

suministros_bp = Blueprint('suministros', __name__)

@suministros_bp.route('/', methods=['GET'])
@login_required
@role_required('administrador')
def gestion_suministros():
    query = request.args.get('query', '')  # Obtener el término de búsqueda desde los parámetros
    if query:
        # Filtrar suministros que coincidan con el término de búsqueda
        suministros = Inventario.query.filter(
            Inventario.tipo == 'suministros',
            Inventario.nombre.ilike(f"%{query}%")
        ).all()
    else:
        # Si no hay búsqueda, mostrar todos los suministros
        suministros = Inventario.query.filter_by(tipo='suministros').all()

    return render_template('inventario/suministros_inventario.html', suministros=suministros, query=query)

@suministros_bp.route('/crear', methods=['POST'])
@login_required
@role_required('administrador')
def crear_suministro():
    nombre = request.form.get('nombre')
    unidad = request.form.get('unidad')
    cantidad_disponible = request.form.get('cantidad_disponible')
    fecha_ingreso = request.form.get('fecha_ingreso')
    observaciones = request.form.get('observaciones')

    if not nombre or not unidad or not cantidad_disponible or int(cantidad_disponible) <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad mayor a 0.', 'danger')
        return redirect(url_for('inventario.suministros.gestion_suministros'))

    nuevo_suministro = Inventario(
        nombre=nombre,
        unidad=unidad,
        tipo='suministros',
        cantidad_disponible=int(cantidad_disponible),
        fecha_ingreso=fecha_ingreso,
        observaciones=observaciones
    )
    db.session.add(nuevo_suministro)
    db.session.commit()
    flash('Suministro creado exitosamente.', 'success')
    return redirect(url_for('inventario.suministros.gestion_suministros'))

@suministros_bp.route('/editar/<int:suministro_id>', methods=['POST'])
@login_required
@role_required('administrador')
def editar_suministro(suministro_id):
    suministro = Inventario.query.get_or_404(suministro_id)
    suministro.nombre = request.form.get('nombre')
    suministro.unidad = request.form.get('unidad')
    suministro.cantidad_disponible = request.form.get('cantidad_disponible')
    suministro.observaciones = request.form.get('observaciones')

    if not suministro.nombre or not suministro.unidad or not suministro.cantidad_disponible or int(suministro.cantidad_disponible) <= 0:
        flash('Por favor, ingresa un nombre, una unidad válida y una cantidad mayor a 0.', 'danger')
        return redirect(url_for('inventario.suministros.gestion_suministros'))

    db.session.commit()
    flash('Suministro actualizado exitosamente.', 'success')
    return redirect(url_for('inventario.suministros.gestion_suministros'))

@suministros_bp.route('/eliminar/<int:suministro_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_suministro(suministro_id):
    suministro = Inventario.query.get_or_404(suministro_id)
    db.session.delete(suministro)
    db.session.commit()
    flash('Suministro eliminado exitosamente.', 'success')
    return redirect(url_for('inventario.suministros.gestion_suministros'))

@suministros_bp.route('/inactivar/<int:suministro_id>', methods=['POST'])
@login_required
@role_required('administrador')
def inactivar_suministro(suministro_id):
    suministro = Inventario.query.get_or_404(suministro_id)
    suministro.activo = not suministro.activo  # Cambiar el estado
    db.session.commit()
    flash(f'Suministro {"activado" if suministro.activo else "inactivado"} exitosamente.', 'success')
    return redirect(url_for('inventario.suministros.gestion_suministros'))
