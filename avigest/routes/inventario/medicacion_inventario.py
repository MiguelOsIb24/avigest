from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from avigest.extensions import db
from avigest.models import Inventario
from avigest.utils import role_required
from uuid import uuid4

medicacion_bp = Blueprint('medicacion', __name__)

@medicacion_bp.route('/', methods=['GET'])
@login_required
@role_required('administrador')
def gestion_medicacion():
    query = request.args.get('query', '')  # Obtener el término de búsqueda desde los parámetros
    if query:
        # Filtrar medicamentos que coincidan con el término de búsqueda
        medicamentos = Inventario.query.filter(
            Inventario.tipo == 'medicamentos',
            Inventario.nombre.ilike(f"%{query}%")
        ).all()
    else:
        # Si no hay búsqueda, mostrar todos los medicamentos
        medicamentos = Inventario.query.filter_by(tipo='medicamentos').all()

    return render_template('inventario/medicacion_inventario.html', medicamentos=medicamentos, query=query)

@medicacion_bp.route('/crear', methods=['POST'])
@login_required
@role_required('administrador')
def crear_medicamento():
    nombre = request.form.get('nombre')
    unidad = request.form.get('unidad')
    cantidad_inicial = request.form.get('cantidad_disponible')  # Usamos el valor ingresado como cantidad inicial
    fecha_ingreso = request.form.get('fecha_ingreso')
    descripcion = request.form.get('descripcion')

    # Validaciones
    if not nombre or not unidad or not cantidad_inicial or not fecha_ingreso:
        flash('Por favor, completa todos los campos obligatorios.', 'danger')
        return redirect(url_for('inventario.medicacion.gestion_medicacion'))

    nuevo_medicamento = Inventario(
        nombre=nombre,
        unidad=unidad,
        tipo='medicamentos',
        cantidad_inicial=int(cantidad_inicial),  # Registrar cantidad inicial
        cantidad_disponible=int(cantidad_inicial),  # Inicialmente igual a la cantidad inicial
        fecha_ingreso=fecha_ingreso,
        observaciones=descripcion
    )
    db.session.add(nuevo_medicamento)
    db.session.commit()
    flash('Medicamento creado exitosamente.', 'success')
    return redirect(url_for('inventario.medicacion.gestion_medicacion'))

@medicacion_bp.route('/editar/<int:medicamento_id>', methods=['POST'])
@login_required
@role_required('administrador')
def editar_medicamento(medicamento_id):
    medicamento = Inventario.query.get_or_404(medicamento_id)
    medicamento.nombre = request.form.get('nombre')
    medicamento.unidad = request.form.get('unidad')
    nueva_cantidad_inicial = int(request.form.get('cantidad_inicial'))  # Actualizar cantidad inicial
    medicamento.observaciones = request.form.get('descripcion')

    # Validar que la nueva cantidad inicial no sea menor que la cantidad gastada
    if nueva_cantidad_inicial < (medicamento.cantidad_inicial - medicamento.cantidad_disponible):
        flash('La cantidad inicial no puede ser menor que la cantidad ya utilizada.', 'danger')
        return redirect(url_for('inventario.medicacion.gestion_medicacion'))

    medicamento.cantidad_disponible += (nueva_cantidad_inicial - medicamento.cantidad_inicial)  # Ajustar cantidad disponible
    medicamento.cantidad_inicial = nueva_cantidad_inicial
    medicamento.fecha_ingreso = request.form.get('fecha_ingreso')

    db.session.commit()
    flash('Medicamento actualizado exitosamente.', 'success')
    return redirect(url_for('inventario.medicacion.gestion_medicacion'))

@medicacion_bp.route('/inactivar/<int:medicamento_id>', methods=['POST'])
@login_required
@role_required('administrador')
def inactivar_medicamento(medicamento_id):
    medicamento = Inventario.query.get_or_404(medicamento_id)
    medicamento.activo = not medicamento.activo
    db.session.commit()
    flash(f'Medicamento {"activado" if medicamento.activo else "inactivado"} exitosamente.', 'success')
    return redirect(url_for('inventario.medicacion.gestion_medicacion'))

@medicacion_bp.route('/eliminar/<int:medicamento_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_medicamento(medicamento_id):
    medicamento = Inventario.query.get_or_404(medicamento_id)

    # Verificar si hay asignaciones relacionadas
    if medicamento.asignaciones:
        flash('No se puede eliminar el medicamento porque tiene asignaciones relacionadas.', 'danger')
        return redirect(url_for('inventario.medicacion.gestion_medicacion'))

    db.session.delete(medicamento)
    db.session.commit()
    flash('Medicamento eliminado exitosamente.', 'success')
    return redirect(url_for('inventario.medicacion.gestion_medicacion'))