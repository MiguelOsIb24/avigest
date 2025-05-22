from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required
import io
import json
import base64
from cryptography.fernet import Fernet
import os
from avigest.extensions import db
from avigest.models import Usuario, Lote, Inventario, Asignaciones, Mortalidad, PesoPromedio, PesoAve, Enfermedades
from avigest.utils import role_required
import hashlib

admin = Blueprint('admin', __name__)

def get_export_fernet():
    key = os.environ.get('EXPORT_SECRET_KEY')
    if not key:
        raise RuntimeError("EXPORT_SECRET_KEY no está configurada en el entorno.")
    if isinstance(key, str):
        key = key.encode()

    # Asegurarse de que sea una clave válida para Fernet
    try:
        # Verificar si ya está correctamente codificada
        decoded_key = base64.urlsafe_b64decode(key)
        if len(decoded_key) != 32:
            raise ValueError
    except Exception:
        # Si no es válida, se genera a partir de un hash
        key = base64.urlsafe_b64encode(hashlib.sha256(key).digest())
    
    return Fernet(key)

@admin.route('admin/dashboard')
@login_required
@role_required('administrador')
def dashboard():
    lotes = Lote.query.all()  # Consulta para obtener todos los lotes
    return render_template('admin/dashboard.html', lotes=lotes)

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

@admin.route('/admin/exportar_datos', methods=['GET', 'POST'])
@login_required
@role_required('administrador')
def exportar_datos():
    if request.method == 'POST':
        archivo = request.files.get('archivo')
        if not archivo or not archivo.filename.endswith('.json'):
            flash('Por favor, selecciona un archivo JSON válido.', 'danger')
            return redirect(url_for('admin.exportar_datos'))
        try:
            contenido = archivo.read()
            try:
                # Intentar descifrar (si está cifrado)
                fernet = get_export_fernet()
                contenido = fernet.decrypt(contenido)
            except Exception:
                # Si falla el descifrado, intentar cargar como JSON plano
                pass
            data = json.loads(contenido)
            
            # Limpiar tablas antes de importar (opcional, depende del caso de uso)
            # db.session.query(Asignaciones).delete()
            # db.session.query(Inventario).delete()
            # db.session.query(Lote).delete()
            # db.session.query(Usuario).delete()
            # db.session.commit()
            
            # Importar usuarios
            for u in data.get('usuarios', []):
                if not Usuario.query.filter_by(documento=u['documento']).first():
                    usuario = Usuario(
                        documento=u['documento'],
                        nombre_usuario=u['nombre_usuario'],
                        correo=u['correo'],
                        estado=u['estado'],
                        rol=u['rol'],
                        temporal=u.get('temporal', False)
                    )
                    usuario.contraseña = u['contraseña']
                    db.session.add(usuario)
            
            # Importar lotes
            lotes_importados = {}  # Para rastrear la correspondencia entre IDs importados y existentes
            for l in data.get('lotes', []):
                lote_existente = Lote.query.filter_by(codigo=l['codigo']).first()
                if not lote_existente:
                    lote = Lote(
                        codigo=l['codigo'],
                        nombre=l['nombre'],
                        descripcion=l['descripcion'],
                        fecha_ingreso=l['fecha_ingreso'],
                        cantidad_aves=l['cantidad_aves'],
                        fecha_egreso=l.get('fecha_egreso'),
                        numero_de_decesos=l.get('numero_de_decesos', 0),
                        tasa_mortalidad=l.get('tasa_mortalidad')
                    )
                    db.session.add(lote)
                    db.session.flush()  # Para obtener el ID asignado
                    lotes_importados[l['id']] = lote.id
                else:
                    lotes_importados[l['id']] = lote_existente.id
            
            # Importar inventario
            inventario_importado = {}  # Para rastrear la correspondencia entre IDs importados y existentes
            for i in data.get('inventario', []):
                inv_existente = Inventario.query.filter_by(nombre=i['nombre'], tipo=i['tipo']).first()
                if not inv_existente:
                    inventario = Inventario(
                        nombre=i['nombre'],
                        unidad=i['unidad'],
                        tipo=i['tipo'],
                        cantidad_inicial=i['cantidad_inicial'],
                        cantidad_disponible=i['cantidad_disponible'],
                        fecha_ingreso=i['fecha_ingreso'],
                        observaciones=i.get('observaciones'),
                        activo=i.get('activo', True)
                    )
                    db.session.add(inventario)
                    db.session.flush()  # Para obtener el ID asignado
                    inventario_importado[i['id']] = inventario.id
                else:
                    inventario_importado[i['id']] = inv_existente.id
            
            # Importar asignaciones con validación de llaves foráneas
            for a in data.get('asignaciones', []):
                # Mapear IDs importados a IDs existentes en la base de datos
                lote_id_mapeado = lotes_importados.get(a['lote_id'])
                inventario_id_mapeado = inventario_importado.get(a['inventario_id'])
                
                # Verificar que tanto lote como inventario existan
                if not lote_id_mapeado:
                    flash(f"El lote con ID {a['lote_id']} no existe. Asignación omitida.", 'warning')
                    continue
                if not inventario_id_mapeado:
                    flash(f"El inventario con ID {a['inventario_id']} no existe. Asignación omitida.", 'warning')
                    continue
                
                # Crear el registro solo si ambas referencias existen
                asignacion = Asignaciones(
                    lote_id=lote_id_mapeado,
                    inventario_id=inventario_id_mapeado,
                    cantidad_asignada=a['cantidad_asignada'],
                    fecha_asignacion=a['fecha_asignacion'],
                    observaciones=a.get('observaciones')
                )
                db.session.add(asignacion)
            
            # Importar mortalidad con validación de llaves foráneas
            for m in data.get('mortalidad', []):
                lote_id_mapeado = lotes_importados.get(m['lote_id'])
                if not lote_id_mapeado:
                    flash(f"El lote con ID {m['lote_id']} no existe. Registro de mortalidad omitido.", 'warning')
                    continue
                mortalidad = Mortalidad(
                    lote_id=lote_id_mapeado,
                    fecha=m['fecha'],
                    numero_decesos=m['numero_decesos'],
                    peso_promedio=m.get('peso_promedio'),
                    observaciones=m.get('observaciones')
                )
                db.session.add(mortalidad)
            
            # Importar peso promedio con validación de llaves foráneas
            peso_promedio_importado = {}
            for p in data.get('peso_promedio', []):
                lote_id_mapeado = lotes_importados.get(p['lote_id'])
                if not lote_id_mapeado:
                    flash(f"El lote con ID {p['lote_id']} no existe. Registro de peso promedio omitido.", 'warning')
                    continue
                peso = PesoPromedio(
                    lote_id=lote_id_mapeado,
                    fecha_registro=p['fecha_registro'],
                    peso_promedio=p['peso_promedio'],
                    responsable=p['responsable']
                )
                db.session.add(peso)
                db.session.flush()
                peso_promedio_importado[p['id']] = peso.id
            
            # Importar pesos de aves con validación de llaves foráneas
            for pa in data.get('pesos_aves', []):
                peso_promedio_id_mapeado = peso_promedio_importado.get(pa['peso_promedio_id'])
                if not peso_promedio_id_mapeado:
                    flash(f"El registro de peso promedio con ID {pa['peso_promedio_id']} no existe. Peso de ave omitido.", 'warning')
                    continue
                peso_ave = PesoAve(
                    peso_promedio_id=peso_promedio_id_mapeado,
                    peso=pa['peso']
                )
                db.session.add(peso_ave)
            
            # Importar enfermedades con validación de llaves foráneas
            for e in data.get('enfermedades', []):
                lote_id_mapeado = lotes_importados.get(e['lote_id'])
                if not lote_id_mapeado:
                    flash(f"El lote con ID {e['lote_id']} no existe. Registro de enfermedad omitido.", 'warning')
                    continue
                enfermedad = Enfermedades(
                    lote_id=lote_id_mapeado,
                    enfermedad=e['enfermedad'],
                    sintomas=e['sintomas'],
                    acciones_correctivas=e.get('acciones_correctivas'),
                    fecha=e['fecha'],
                    created_at=e.get('created_at')
                )
                db.session.add(enfermedad)
            
            # Usar commit() dentro de un bloque try para manejar posibles errores
            try:
                db.session.commit()
                flash('Datos importados exitosamente.', 'success')
            except Exception as e:
                db.session.rollback()
                flash(f'Error durante la importación: {e}', 'danger')
                
        except Exception as ex:
            db.session.rollback()
            flash(f'Error al importar datos: {ex}', 'danger')
            
        return redirect(url_for('admin.exportar_datos'))

    if request.args.get('descargar') == '1':
        # Serializar todos los datos
        usuarios = [dict(
            id=u.id, documento=u.documento, nombre_usuario=u.nombre_usuario, contraseña=u.contraseña,
            correo=u.correo, estado=u.estado, rol=u.rol, temporal=u.temporal
        ) for u in Usuario.query.all()]
        lotes = [dict(
            id=l.id, codigo=l.codigo, nombre=l.nombre, descripcion=l.descripcion, fecha_ingreso=str(l.fecha_ingreso),
            cantidad_aves=l.cantidad_aves, fecha_egreso=str(l.fecha_egreso) if l.fecha_egreso else None,
            numero_de_decesos=l.numero_de_decesos, tasa_mortalidad=l.tasa_mortalidad
        ) for l in Lote.query.all()]
        inventario = [dict(
            id=i.id, nombre=i.nombre, unidad=i.unidad, tipo=i.tipo, cantidad_inicial=i.cantidad_inicial,
            cantidad_disponible=i.cantidad_disponible, fecha_ingreso=str(i.fecha_ingreso),
            observaciones=i.observaciones, activo=i.activo
        ) for i in Inventario.query.all()]
        asignaciones = [dict(
            id=a.id, lote_id=a.lote_id, inventario_id=a.inventario_id, cantidad_asignada=a.cantidad_asignada,
            fecha_asignacion=str(a.fecha_asignacion), observaciones=a.observaciones
        ) for a in Asignaciones.query.all()]
        mortalidad = [dict(
            id=m.id, lote_id=m.lote_id, fecha=str(m.fecha), numero_decesos=m.numero_decesos,
            peso_promedio=m.peso_promedio, observaciones=m.observaciones
        ) for m in Mortalidad.query.all()]
        peso_promedio = [dict(
            id=p.id, lote_id=p.lote_id, fecha_registro=str(p.fecha_registro), peso_promedio=p.peso_promedio,
            responsable=p.responsable
        ) for p in PesoPromedio.query.all()]
        pesos_aves = [dict(
            id=pa.id, peso_promedio_id=pa.peso_promedio_id, peso=pa.peso
        ) for pa in PesoAve.query.all()]
        enfermedades = [dict(
            id=e.id, lote_id=e.lote_id, enfermedad=e.enfermedad, sintomas=e.sintomas,
            acciones_correctivas=e.acciones_correctivas, fecha=str(e.fecha), created_at=str(e.created_at)
        ) for e in Enfermedades.query.all()]
        data = {
            "usuarios": usuarios,
            "lotes": lotes,
            "inventario": inventario,
            "asignaciones": asignaciones,
            "mortalidad": mortalidad,
            "peso_promedio": peso_promedio,
            "pesos_aves": pesos_aves,
            "enfermedades": enfermedades
        }
        # Serializar y cifrar
        json_bytes = json.dumps(data, indent=2, default=str).encode('utf-8')
        fernet = get_export_fernet()
        encrypted = fernet.encrypt(json_bytes)
        buf = io.BytesIO()
        buf.write(encrypted)
        buf.seek(0)
        return send_file(
            buf,
            mimetype='application/octet-stream',
            as_attachment=True,
            download_name='backup_datos_avigest.json'
        )
    return render_template('admin/exportar_datos.html')