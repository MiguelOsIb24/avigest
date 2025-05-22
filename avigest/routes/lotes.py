from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from avigest.extensions import db
from avigest.models import Lote, LogModificaciones
from datetime import datetime

from avigest.utils import role_required



lotes_bp = Blueprint('lotes', __name__, template_folder='templates/lotes')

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

@login_required
@lotes_bp.route('/lotes/crear', methods=['GET', 'POST'])
@role_required('administrador')
def crear_lote():
    if request.method == 'POST':
        # Obtener los datos del formulario
        codigo = request.form.get('codigo')
        nombre = request.form.get('nombre')
        descripcion = request.form.get('descripcion')
        fecha_ingreso = request.form.get('fecha_ingreso')
        cantidad_aves = request.form.get('cantidad_aves')

        # Validaciones básicas
        if not codigo or not nombre or not fecha_ingreso or not cantidad_aves:
            flash('Todos los campos obligatorios deben ser completados.', 'danger')
            return render_template('lotes/crear_lote.html')

        if Lote.query.filter_by(codigo=codigo).first():
            flash('El código del lote ya existe. Por favor, usa uno diferente.', 'warning')
            return render_template('lotes/crear_lote.html')

        # Crear y guardar el lote
        nuevo_lote = Lote(
            codigo=codigo,
            nombre=nombre,
            descripcion=descripcion,
            fecha_ingreso=datetime.strptime(fecha_ingreso, '%Y-%m-%d'),
            cantidad_aves=int(cantidad_aves)
        )
        try:
            db.session.add(nuevo_lote)
            db.session.commit()
            registrar_log(current_user.id, 'Lotes', 'Lote', 'Crear', f'Lote {nombre} creado.')
            flash('Lote creado exitosamente.', 'success')
            return redirect(url_for('lotes.listar_lotes'))  # Redirigir a la lista de lotes
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear el lote: {e}', 'danger')

    return render_template('lotes/crear_lote.html')

@lotes_bp.route('/lotes', methods=['GET'])
@login_required
@role_required('administrador')
def listar_lotes():
    query = request.args.get('query', '')  # Obtener el término de búsqueda desde los parámetros
    if query:
        # Filtrar lotes activos que coincidan con el término de búsqueda
        lotes = Lote.query.filter(
            ((Lote.codigo.ilike(f"%{query}%")) | (Lote.nombre.ilike(f"%{query}%"))) &
            (Lote.activo == True)
        ).all()
    else:
        # Si no hay búsqueda, mostrar solo los lotes activos
        lotes = Lote.query.filter_by(activo=True).all()

    return render_template('lotes/listar_lotes.html', lotes=lotes, query=query)



@lotes_bp.route('/lotes/editar/<int:lote_id>', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def editar_lote(lote_id):
    # Consultar el lote por su ID
    lote = Lote.query.get_or_404(lote_id)

    if request.method == 'POST':
        # Obtener los datos del formulario
        lote.codigo = request.form.get('codigo')
        lote.nombre = request.form.get('nombre')
        lote.descripcion = request.form.get('descripcion')
        lote.fecha_ingreso = datetime.strptime(request.form.get('fecha_ingreso'), '%Y-%m-%d')
        lote.cantidad_aves = int(request.form.get('cantidad_aves'))

        # Validaciones básicas
        if not lote.codigo or not lote.nombre or not lote.fecha_ingreso or lote.cantidad_aves is None:
            flash('Todos los campos obligatorios deben ser completados.', 'danger')
        else:
            try:
                db.session.commit()
                flash('Lote actualizado exitosamente.', 'success')
                return redirect(url_for('lotes.listar_lotes'))
            except Exception as e:
                db.session.rollback()
                flash(f'Error al actualizar el lote: {e}', 'danger')

    # Renderizar el formulario precargado
    return render_template('lotes/editar_lote.html', lote=lote)

@lotes_bp.route('/lotes/eliminar/<int:lote_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_lote(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    try:
        nombre = lote.nombre
        db.session.delete(lote)
        db.session.commit()
        registrar_log(current_user.id, 'Lotes', 'Lote', 'Eliminar', f'Lote {nombre} eliminado.')
        flash('Lote eliminado exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar el lote: {e}', 'danger')
    return redirect(url_for('lotes.listar_lotes'))

@lotes_bp.route('/lotes/dashboard/<int:lote_id>')
@login_required
def dashboard_lote_empleado(lote_id):
    lote = Lote.query.get_or_404(lote_id)

    # Calcular el total de decesos
    total_decesos = sum(m.numero_decesos for m in lote.mortalidad)

    # Calcular el porcentaje de mortalidad
    if lote.cantidad_aves and total_decesos is not None:
        porcentaje_mortalidad = round((total_decesos / lote.cantidad_aves) * 100, 2)
    else:
        porcentaje_mortalidad = 0

    # Obtener el último peso promedio registrado
    ultimo_peso = lote.peso_promedio[-1].peso_promedio if lote.peso_promedio else None

    # Obtener las últimas enfermedades registradas
    enfermedades = lote.enfermedades[-5:] if lote.enfermedades else []

    return render_template(
        'lotes/dashboard_lotes_empleado.html',
        lote=lote,
        total_decesos=total_decesos,
        porcentaje_mortalidad=porcentaje_mortalidad,
        peso_promedio_actual=ultimo_peso,
        enfermedades=enfermedades
    )

@lotes_bp.route('/lotes/completar/<int:lote_id>', methods=['POST'])
@login_required
@role_required('administrador')
def marcar_completado(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    lote.activo = False
    db.session.commit()
    registrar_log(current_user.id, 'Lotes', 'Lote', 'Completar', f'Lote {lote.nombre} marcado como completado.')
    flash('Lote marcado como completado (inactivo).', 'success')
    return redirect(url_for('lotes.listar_lotes'))

@lotes_bp.route('/lotes/activar/<int:lote_id>', methods=['POST'])
@login_required
@role_required('administrador')
def activar_lote(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    lote.activo = True
    db.session.commit()
    registrar_log(current_user.id, 'Lotes', 'Lote', 'Activar', f'Lote {lote.nombre} activado.')
    flash('Lote activado.', 'success')
    return redirect(url_for('lotes.listar_lotes'))

@lotes_bp.route('/lotes/inactivos', methods=['GET'])
@login_required

def listar_lotes_inactivos():
    # Permitimos el acceso a todos los usuarios autenticados (administradores y empleados)
    # pero en la plantilla mostramos opciones diferentes según el rol
    
    # Si hay una búsqueda, filtrar los resultados
    query = request.args.get('query', '')
    if query:
        lotes = Lote.query.filter(
            ((Lote.codigo.ilike(f"%{query}%")) | (Lote.nombre.ilike(f"%{query}%"))) &
            (Lote.activo == False)
        ).all()
    else:
        lotes = Lote.query.filter_by(activo=False).all()
        
    return render_template('lotes/listar_lotes_inactivos.html', lotes=lotes)



