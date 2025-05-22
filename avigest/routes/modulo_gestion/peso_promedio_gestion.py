"""
Gestión de Peso Promedio.

Este archivo contiene las rutas necesarias para registrar, listar, editar y eliminar registros de peso promedio
de las aves en los lotes. Permite calcular promedios y almacenar pesos individuales.

Rutas:
- /<int:lote_id>/registrar: Registra un nuevo peso promedio para un lote.
- /<int:lote_id>: Lista los registros de peso promedio de un lote.
- /editar/<int:id>: Edita un registro de peso promedio existente.
- /eliminar/<int:id>: Elimina un registro de peso promedio.
- /eliminar_peso/<int:id>: Elimina un peso individual de una ave.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from avigest.models import Lote, PesoPromedio, PesoAve, LogModificaciones
from avigest.extensions import db
from flask_login import login_required, current_user

# Crear el blueprint para el submódulo de peso promedio
peso_promedio_bp = Blueprint('peso_promedio_gestion', __name__, url_prefix='/peso_promedio')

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

@peso_promedio_bp.route('/<int:lote_id>/registrar', methods=['POST'])
@login_required
def registrar_peso_promedio(lote_id):
    """
    Registrar un nuevo peso promedio para un lote específico.
    """
    # Obtener el lote
    lote = Lote.query.get_or_404(lote_id)

    # Obtener los datos del formulario
    fecha_registro = request.form.get('fecha_registro')
    pesos_aves = request.form.getlist('pesos_aves[]')  # Obtener los pesos como lista

    # Validar que se hayan ingresado los pesos
    if not pesos_aves or len(pesos_aves) < 5:
        flash("Debe ingresar al menos 5 pesos para calcular el promedio.", "danger")
        return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=lote_id))

    # Procesar los pesos ingresados
    try:
        pesos = [float(p) for p in pesos_aves]
    except ValueError:
        flash("Todos los pesos deben ser números válidos.", "danger")
        return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=lote_id))

    # Calcular el promedio
    peso_promedio = sum(pesos) / len(pesos)

    # Validar que el peso promedio esté dentro de los rangos
    if peso_promedio < 2.0:
        flash("El peso promedio está por debajo del rango permitido.", "danger")
        return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=lote_id))

    # Registrar el peso promedio con el usuario actual como responsable
    nuevo_peso = PesoPromedio(
        lote_id=lote_id,
        fecha_registro=fecha_registro,
        peso_promedio=peso_promedio,
        responsable=current_user.nombre_usuario  # Usar el nombre del usuario autenticado
    )
    db.session.add(nuevo_peso)
    db.session.commit()

    # Guardar los pesos individuales
    for peso in pesos:
        nuevo_peso_ave = PesoAve(peso_promedio_id=nuevo_peso.id, peso=peso)
        db.session.add(nuevo_peso_ave)

    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Peso Promedio',
        accion='Registrar',
        descripcion=f'Peso promedio registrado para el lote {lote.nombre} con peso {peso_promedio}.'
    )

    flash("Peso promedio registrado correctamente.", "success")
    return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=lote_id))


@peso_promedio_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def listar_peso_promedio(lote_id):
    """
    Listar los registros de peso promedio para un lote específico.
    """
    # Obtener el lote
    lote = Lote.query.get_or_404(lote_id)

    # Filtrar los registros de peso promedio por lote
    registros = PesoPromedio.query.filter_by(lote_id=lote_id).all()

    # Calcular el peso promedio actual del lote (último registro o promedio de todos)
    if registros:
        # Puedes elegir el último registro o el promedio de todos
        # Opción 1: último registro
        lote.peso_promedio_actual = registros[-1].peso_promedio
        # Opción 2: promedio de todos los registros
        # lote.peso_promedio_actual = round(sum(r.peso_promedio for r in registros) / len(registros), 2)
    else:
        lote.peso_promedio_actual = None

    return render_template('modulo_gestion/peso_promedio/listar_peso_promedio.html', registros=registros, lote=lote)


@peso_promedio_bp.route('/editar/<int:id>', methods=['POST'])
@login_required
def editar_peso_promedio(id):
    """
    Editar un registro de peso promedio.
    """
    peso_promedio = PesoPromedio.query.get_or_404(id)

    # Obtener datos del formulario
    fecha_registro = request.form.get('fecha_registro')
    peso_ave_ids = request.form.getlist('peso_ave_ids[]')  # IDs de los pesos existentes
    pesos_aves = request.form.getlist('pesos_aves[]')  # Nuevos valores de los pesos
    pesos_eliminados = request.form.get('pesos_eliminados', '').split(',')  # IDs de los pesos eliminados

    # Eliminar los pesos marcados como eliminados
    for peso_id in pesos_eliminados:
        if peso_id:
            peso_a_eliminar = PesoAve.query.get(peso_id)
            if peso_a_eliminar:
                db.session.delete(peso_a_eliminar)

    # Validar que se hayan ingresado al menos 5 pesos
    if len(pesos_aves) < 5:
        flash("Debe ingresar al menos 5 pesos para calcular el promedio.", "danger")
        return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=peso_promedio.lote_id))

    # Procesar los pesos ingresados
    try:
        pesos = [float(p) for p in pesos_aves]
    except ValueError:
        flash("Todos los pesos deben ser números válidos.", "danger")
        return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=peso_promedio.lote_id))

    # Calcular el promedio
    peso_promedio.peso_promedio = sum(pesos) / len(pesos)
    peso_promedio.fecha_registro = fecha_registro

    # Actualizar los pesos individuales existentes
    for i, peso_id in enumerate(peso_ave_ids):
        peso_ave = PesoAve.query.get(peso_id)
        if peso_ave:
            peso_ave.peso = pesos[i]

    # Añadir nuevos pesos si hay más campos que IDs
    if len(pesos) > len(peso_ave_ids):
        nuevos_pesos = pesos[len(peso_ave_ids):]
        for peso in nuevos_pesos:
            nuevo_peso_ave = PesoAve(peso_promedio_id=id, peso=peso)
            db.session.add(nuevo_peso_ave)

    # Guardar los cambios
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Peso Promedio',
        accion='Editar',
        descripcion=f'Peso promedio actualizado para el lote {lote.nombre}. Nuevo peso: {peso_promedio}.'
    )

    flash("Registro de peso promedio actualizado correctamente.", "success")
    return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=peso_promedio.lote_id))


@peso_promedio_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_peso_promedio(id):
    """
    Eliminar un registro de peso promedio.
    """
    peso = PesoPromedio.query.get_or_404(id)
    lote = Lote.query.get_or_404(peso.lote_id)  # Retrieve the associated Lote object
    db.session.delete(peso)
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Peso Promedio',
        accion='Eliminar',
        descripcion=f'Peso promedio eliminado para el lote {lote.nombre}.'  # Use the retrieved Lote object
    )

    flash("Registro de peso promedio eliminado correctamente.", "success")
    return redirect(url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=peso.lote_id))


@peso_promedio_bp.route('/eliminar_peso/<int:id>', methods=['POST'])
@login_required
def eliminar_peso(id):
    """
    Eliminar un peso individual de una ave.
    """
    peso_ave = PesoAve.query.get_or_404(id)
    db.session.delete(peso_ave)
    db.session.commit()
    flash("Peso eliminado correctamente.", "success")
    return redirect(request.referrer or url_for('modulo_gestion.peso_promedio_gestion.listar_peso_promedio', lote_id=peso_ave.peso_promedio.lote_id))