from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required
from avigest.extensions import db
from avigest.models import Usuario
from avigest.models import Lote
from avigest.models import LogModificaciones  # Import the log model
from avigest.models import RegistroConexiones  # Import the connection log model
from avigest.models import Inventario  # Import the inventory model
from avigest.utils import role_required
admin = Blueprint('admin', __name__)

@admin.route('/admin/dashboard')
@login_required
@role_required('administrador')
def dashboard():
    usuarios = Usuario.query.all()
    lotes = Lote.query.all()
    logs = LogModificaciones.query.order_by(LogModificaciones.fecha.desc()).limit(10).all()
    usuarios_en_linea = Usuario.query.filter_by(estado_en_linea=True).all()

    # Procesar datos de los lotes
    lotes_data = []
    for lote in lotes:
        total_aves = lote.cantidad_aves or 0
        numero_de_decesos = sum(m.numero_decesos for m in lote.mortalidad)  # Sumar todas las mortalidades del lote
        mortalidad_porcentaje = (numero_de_decesos / total_aves * 100) if total_aves > 0 else 0

        lotes_data.append({
            "id": lote.id,
            "nombre": lote.nombre,
            "fecha_ingreso": lote.fecha_ingreso.strftime('%Y-%m-%d') if lote.fecha_ingreso else "No registrada",
            "mortalidad": numero_de_decesos,
            "mortalidad_porcentaje": round(mortalidad_porcentaje, 2),
            "total_aves": total_aves,
            "ultima_enfermedad": lote.enfermedades[-1].enfermedad if lote.enfermedades else "No registrada",
            "peso_promedio": [peso.peso_promedio for peso in lote.peso_promedio],
            "ultimo_medicamento": lote.asignaciones[-1].producto_asignaciones.nombre if lote.asignaciones else "No registrado"
        })

    # Umbral de inventario bajo (porcentaje)
    umbral = 0.33  # 33%
    medicamentos_bajos = Inventario.query.filter_by(tipo='medicamentos').filter(
        (Inventario.cantidad_disponible / Inventario.cantidad_inicial) <= umbral).all()
    alimentacion_baja = Inventario.query.filter_by(tipo='alimentacion').filter(
        (Inventario.cantidad_disponible / Inventario.cantidad_inicial) <= umbral).all()
    suministros_bajos = Inventario.query.filter_by(tipo='suministros').filter(
        (Inventario.cantidad_disponible / Inventario.cantidad_inicial) <= umbral).all()

    return render_template(
        'admin/dashboard.html',
        usuarios=usuarios,
        lotes=lotes,
        logs=logs,
        usuarios_en_linea=usuarios_en_linea,
        medicamentos_bajos=medicamentos_bajos[:5],
        alimentacion_baja=alimentacion_baja[:5],
        suministros_bajos=suministros_bajos[:5],
        alertas={
            'medicamentos': len(medicamentos_bajos) > 5,
            'alimentacion': len(alimentacion_baja) > 5,
            'suministros': len(suministros_bajos) > 5
        }
    )

@admin.route('/admin/logs', methods=['GET'])
@login_required
@role_required('administrador')
def ver_logs():
    logs = LogModificaciones.query.order_by(LogModificaciones.fecha.desc()).all()  # Fetch all logs
    return render_template('admin/ver_logs.html', logs=logs)

# Listar Usuarios
@admin.route('/admin/usuarios', methods=['GET'])
@login_required
@role_required('administrador')
def gestion_usuarios():
    query = request.args.get('query')
    if query:
        usuarios = Usuario.query.filter(Usuario.nombre_usuario.like(f"%{query}%")).all()
    else:
        usuarios = Usuario.query.all()

    return render_template('admin/gestion_usuarios.html', usuarios=usuarios, correo=[usuario.correo for usuario in usuarios])

# Eliminar Usuario
@admin.route('/admin/usuarios/eliminar/<int:usuario_id>', methods=['POST'])
@login_required
@role_required('administrador')
def eliminar_usuario(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)
    try:
        db.session.delete(usuario)
        db.session.commit()
        flash('Usuario eliminado exitosamente', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al eliminar usuario: {e}', 'danger')

    return redirect(url_for('admin.gestion_usuarios'))

@admin.route('/admin/usuarios/crear', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def crear_usuario():
    if request.method == 'POST':
        documento = request.form.get('documento')  # Capturar el número de documento
        nombre_usuario = request.form.get('nombre_usuario')
        correo = request.form.get('correo')  # Capturar el correo
        contraseña = request.form.get('contraseña')
        rol = request.form.get('rol')

        # Validar si el usuario ya existe
        usuario_existente = Usuario.query.filter((Usuario.documento == documento) | (Usuario.correo == correo)).first()
        if usuario_existente:
            flash('El número de documento o correo ya está registrado', 'warning')
        else:
            try:
                nuevo_usuario = Usuario(
                    documento=documento,
                    nombre_usuario=nombre_usuario,
                    correo=correo,  # Asignar el correo
                    rol=rol
                )
                nuevo_usuario.set_password(contraseña)  # Hashear la contraseña
                db.session.add(nuevo_usuario)
                db.session.commit()
                flash('Usuario creado exitosamente', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error al crear usuario: {e}', 'danger')

        return redirect(url_for('admin.gestion_usuarios'))
    
    return render_template('admin/crear_usuario.html')

@admin.route('/admin/usuarios/cambiar_estado/<int:usuario_id>', methods=['POST'])
@login_required
@role_required('administrador')
def cambiar_estado_usuario(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)
    nuevo_estado = 0 if usuario.estado == 1 else 1
    usuario.estado = nuevo_estado

    try:
        db.session.commit()
        estado_texto = "activo" if nuevo_estado == 1 else "inactivo"
        flash(f'El usuario {usuario.nombre_usuario} ha sido cambiado a estado {estado_texto}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error al cambiar estado del usuario: {e}', 'danger')

    return redirect(url_for('admin.gestion_usuarios'))

@admin.route('/admin/usuarios/editar/<int:usuario_id>', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def editar_usuario(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)

    if request.method == 'POST':
        documento = request.form.get('documento')
        nombre_usuario = request.form.get('nombre_usuario')
        correo = request.form.get('correo')  # Capturar el correo
        rol = request.form.get('rol')

        # Validar si el número de documento o correo ya existe para otro usuario
        usuario_existente = Usuario.query.filter(
            (Usuario.documento == documento) | (Usuario.correo == correo)
        ).filter(Usuario.id != usuario.id).first()
        if usuario_existente:
            flash('El número de documento o correo ya está registrado para otro usuario.', 'warning')
            return redirect(url_for('admin.gestion_usuarios'))

        usuario.documento = documento
        usuario.nombre_usuario = nombre_usuario
        usuario.correo = correo  # Actualizar el correo
        usuario.rol = rol

        try:
            db.session.commit()
            flash('Usuario actualizado exitosamente', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al actualizar usuario: {e}', 'danger')

        return redirect(url_for('admin.gestion_usuarios'))

    return render_template('admin/editar_usuario.html', usuario=usuario)

@admin.route('/admin/usuarios/cambiar_contraseña/<int:usuario_id>', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def cambiar_contraseña(usuario_id):
    usuario = Usuario.query.get_or_404(usuario_id)

    if request.method == 'POST':
        nueva_contraseña = request.form.get('contraseña')
        confirmar_contraseña = request.form.get('confirmar_contraseña')

        # Validar que ambas contraseñas coincidan
        if nueva_contraseña != confirmar_contraseña:
            flash('Las contraseñas no coinciden. Por favor, inténtelo de nuevo.', 'danger')

        # Cambiar la contraseña del usuario
        usuario.set_password(nueva_contraseña)
        try:
            db.session.commit()
            flash('Contraseña cambiada exitosamente.', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error al cambiar la contraseña: {e}', 'danger')

        return redirect(url_for('admin.gestion_usuarios'))

    return render_template('admin/cambiar_contraseña.html', usuario=usuario)

@admin.route('/admin/registro_conexiones', methods=['GET'])
@login_required
@role_required('administrador')
def ver_registro_conexiones():
    usuario_id = request.args.get('usuario_id')
    if usuario_id:
        registros = RegistroConexiones.query.filter_by(usuario_id=usuario_id).order_by(RegistroConexiones.fecha.desc()).all()
    else:
        registros = RegistroConexiones.query.order_by(RegistroConexiones.fecha.desc()).all()
    return render_template('admin/registro_conexiones.html', registros=registros)

@admin.route('/admin/registros', methods=['GET'])
@login_required
@role_required('administrador')
def registros():
    return render_template('admin/registros.html')

@admin.route('/admin/seleccionar_lote/<int:lote_id>', methods=['GET'])
@login_required
@role_required('administrador')
def seleccionar_lote(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    session['lote_id'] = lote.id  # Guardar el ID del lote en la sesión
    session['lote_nombre'] = lote.nombre  # Guardar el nombre del lote en la sesión
    flash(f'Lote "{lote.nombre}" seleccionado correctamente.', 'success')
    return redirect(url_for('dashboard_lotes_empleado.dashboard'))  # Redirigir al dashboard del lote



