"""
Gestión de Mortalidad.

Este archivo contiene las rutas necesarias para registrar, listar, editar y eliminar eventos de mortalidad
en los lotes. También actualiza las estadísticas de mortalidad de los lotes.

Rutas:
- /registrar: Registra un nuevo evento de mortalidad.
- /listar: Lista todos los eventos de mortalidad.
- /listar/<int:lote_id>: Lista los eventos de mortalidad de un lote específico.
- /editar/<int:id>: Edita un evento de mortalidad existente.
- /eliminar/<int:id>: Elimina un evento de mortalidad.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash
from avigest.models import Lote, Mortalidad, LogModificaciones
from avigest.extensions import db
from flask_login import login_required, current_user

# Crear el blueprint para el submódulo de mortalidad
mortalidad_gestion_bp = Blueprint('mortalidad_gestion', __name__, url_prefix='/mortalidad')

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

@mortalidad_gestion_bp.route('/registrar', methods=['POST'])
@login_required
def registrar_mortalidad():
    """
    Registrar un nuevo evento de mortalidad desde el modal.
    """
    print(request.form)
    lote_id = request.form.get('lote_id')
    fecha = request.form.get('fecha')
    numero_decesos = int(request.form.get('numero_decesos'))
    peso_promedio = request.form.get('peso_promedio')
    observaciones = request.form.get('observaciones')

    # Validar que el lote exista
    lote = Lote.query.get_or_404(lote_id)

    # Validar que no se registren más decesos que las aves vivas
    aves_vivas = lote.cantidad_aves - lote.numero_de_decesos
    if numero_decesos > aves_vivas:
        flash(f"No puedes registrar más decesos ({numero_decesos}) que las aves vivas ({aves_vivas}).", "danger")
        return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_mortalidad_por_lote', lote_id=lote.id))

    # Registrar el evento de mortalidad
    mortalidad = Mortalidad(
        lote_id=lote_id,
        fecha=fecha,
        numero_decesos=numero_decesos,
        peso_promedio=peso_promedio,
        observaciones=observaciones
    )
    db.session.add(mortalidad)

    # Actualizar el número de decesos y el porcentaje de mortalidad en el lote
    lote.numero_de_decesos += numero_decesos
    lote.tasa_mortalidad = (lote.numero_de_decesos / lote.cantidad_aves) * 100
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Mortalidad',
        accion='Registrar',
        descripcion=f'Registro de mortalidad agregado para el lote {lote.nombre} con {numero_decesos} decesos.'
    )

    flash("Registro de mortalidad agregado correctamente.", "success")
    return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_mortalidad_por_lote', lote_id=lote.id))


@mortalidad_gestion_bp.route('/listar', methods=['GET'])
@login_required
def listar_todas_mortalidades():
    """
    Listar todos los registros de mortalidad.
    """
    lotes = Lote.query.all()
    mortalidad = Mortalidad.query.join(Lote).add_columns(
        Mortalidad.id, Mortalidad.fecha, Mortalidad.numero_decesos,
        Mortalidad.peso_promedio, Mortalidad.observaciones,
        Lote.nombre.label('lote_nombre'), Lote.cantidad_aves, Lote.tasa_mortalidad
    ).all()

    return render_template('modulo_gestion/mortalidad/mortalidad_gestion.html', mortalidad=mortalidad, lotes=lotes)


@mortalidad_gestion_bp.route('/listar/<int:lote_id>', methods=['GET'])
@login_required
def listar_mortalidad_por_lote(lote_id):
    """
    Listar los registros de mortalidad para un lote específico.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()

    # Calcular el total de aves fallecidas y el promedio de mortalidad
    total_decesos = sum([registro.numero_decesos for registro in mortalidad])
    promedio_mortalidad = (total_decesos / lote.cantidad_aves) * 100 if lote.cantidad_aves > 0 else 0

    return render_template(
        'modulo_gestion/mortalidad/mortalidad_gestion.html',
        mortalidad=mortalidad,
        lote=lote,
        cantidad_aves=lote.cantidad_aves,
        total_decesos=total_decesos,
        promedio_mortalidad=round(promedio_mortalidad, 2)
    )


@mortalidad_gestion_bp.route('/editar/<int:id>', methods=['POST'])
@login_required
def editar_mortalidad(id):
    """
    Editar un registro de mortalidad desde el modal.
    """
    print(request.form)
    mortalidad = Mortalidad.query.get_or_404(id)
    lote = Lote.query.get_or_404(mortalidad.lote_id)

    # Obtener datos del formulario
    fecha = request.form.get('fecha')
    numero_decesos = int(request.form.get('numero_decesos'))
    peso_promedio = request.form.get('peso_promedio')
    observaciones = request.form.get('observaciones')

    # Validar que no se registren más decesos que las aves vivas
    aves_vivas = lote.cantidad_aves - (lote.numero_de_decesos - mortalidad.numero_decesos)
    if numero_decesos > aves_vivas:
        flash(f"No puedes registrar más decesos ({numero_decesos}) que las aves vivas ({aves_vivas}).", "danger")
        return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_mortalidad_por_lote', lote_id=lote.id))

    # Actualizar el registro de mortalidad
    lote.numero_de_decesos -= mortalidad.numero_decesos  # Revertir el conteo anterior
    lote.numero_de_decesos += numero_decesos  # Agregar el nuevo conteo
    lote.tasa_mortalidad = (lote.numero_de_decesos / lote.cantidad_aves) * 100

    mortalidad.fecha = fecha
    mortalidad.numero_decesos = numero_decesos
    mortalidad.peso_promedio = peso_promedio
    mortalidad.observaciones = observaciones

    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Mortalidad',
        accion='Editar',
        descripcion=f'Registro de mortalidad actualizado para el lote {lote.nombre}. Nuevos decesos: {numero_decesos}.'
    )

    flash("Registro de mortalidad actualizado correctamente.", "success")
    return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_mortalidad_por_lote', lote_id=lote.id))


@mortalidad_gestion_bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar_mortalidad(id):
    """
    Eliminar un registro de mortalidad.
    """
    print(request.form)
    mortalidad = Mortalidad.query.get_or_404(id)
    lote = Lote.query.get_or_404(mortalidad.lote_id)

    # Revertir los datos del lote
    lote.numero_de_decesos -= mortalidad.numero_decesos
    lote.tasa_mortalidad = (lote.numero_de_decesos / lote.cantidad_aves) * 100 if lote.cantidad_aves > 0 else 0

    # Eliminar el registro de mortalidad
    db.session.delete(mortalidad)
    db.session.commit()

    registrar_log(
        usuario_id=current_user.id,
        modulo='Gestión',
        submodulo='Mortalidad',
        accion='Eliminar',
        descripcion=f'Registro de mortalidad eliminado para el lote {lote.nombre}.'
    )

    flash("Registro de mortalidad eliminado correctamente.", "success")
    # Redirigir a la lista de mortalidades del lote
    return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_mortalidad_por_lote', lote_id=lote.id))





