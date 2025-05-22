import os
import ssl
import random
import string
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from avigest.extensions import db
from avigest.models import Usuario, RegistroConexiones  # Importar el modelo de registro de conexiones
from datetime import datetime

auth = Blueprint('auth', __name__)



@auth.route('/login', methods=['GET', 'POST'])
def login():
    # Verificar si el usuario ya está autenticado
    if current_user.is_authenticated:
        if current_user.rol == 'administrador':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('empleado.dashboard'))

    # Procesar el formulario de inicio de sesión
    if request.method == 'POST':
        documento = request.form.get('documento')
        contraseña = request.form.get('contraseña')
        
        usuario = Usuario.query.filter_by(documento=documento).first()
        if usuario:
            if usuario.estado != 1:  # Verificar si el usuario está activo
                flash('Tu cuenta está desactivada. Por favor, contacta al administrador.', 'danger')
                return render_template('auth/login.html')
                
            if usuario.check_password(contraseña):
                login_user(usuario)
                usuario.estado_en_linea = True  # Marcar usuario como en línea
                usuario.ultima_conexion = datetime.now()  # Actualizar última conexión
                
                # Limpiar datos del lote en la sesión al iniciar sesión
                if 'lote_id' in session:
                    session.pop('lote_id')
                if 'lote_nombre' in session:
                    session.pop('lote_nombre')
                
                # Registrar el inicio de sesión
                registro = RegistroConexiones(usuario_id=usuario.id, accion='inicio_sesion')
                db.session.add(registro)
                db.session.commit()
                flash('Inicio de sesión exitoso', 'success')
                if getattr(usuario, 'temporal', False):  # Redirigir si tiene contraseña temporal
                    return redirect(url_for('auth.cambiar_contraseña'))
                if usuario.rol == 'administrador':
                    return redirect(url_for('admin.dashboard'))
                else:
                    return redirect(url_for('empleado.dashboard'))
        flash('Número de documento o contraseña incorrectos', 'danger')

    return render_template('auth/login.html')


@auth.route('/recuperar', methods=['GET', 'POST'])
def recuperar():
    if request.method == 'POST':
        correo = request.form.get('correo')
        usuario = Usuario.query.filter_by(correo=correo).first()
        if usuario:
            # Generar contraseña temporal
            temp_password = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
            usuario.set_password(temp_password)
            usuario.temporal = True  # Debes agregar este campo en tu modelo Usuario (bool)
            db.session.commit()
            if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
            getattr(ssl, '_create_unverified_context', None)):
                ssl._create_default_https_context = ssl._create_unverified_context
            # Enviar correo
            message = Mail(
                from_email=os.environ.get('MAIL_FROM_EMAIL'),
                to_emails=correo,
                subject='Recuperación de contraseña',
                html_content=f"""
                <div style="font-family: Arial, sans-serif; background: #f8f9fa; padding: 30px; border-radius: 10px; color: #222;">
                    <h2 style="color: #3F448D;">Recuperación de Contraseña - Avigest</h2>
                    <p>Hola <b>{usuario.nombre_usuario}</b>,</p>
                    <p>Hemos recibido una solicitud para restablecer tu contraseña. Utiliza la siguiente contraseña temporal para acceder al sistema:</p>
                    <div style="background: #e9ecef; border-radius: 8px; padding: 15px; margin: 20px 0; text-align: center;">
                        <span style="font-size: 1.5em; font-weight: bold; color: #198754;">{temp_password}</span>
                    </div>
                    <p><b>Recomendación:</b> Cambia tu contraseña temporal por una definitiva después de iniciar sesión.</p>
                    <hr>
                    <p style="font-size: 0.9em; color: #888;">Si no solicitaste este cambio, puedes ignorar este correo.</p>
                    <p style="font-size: 0.9em; color: #888;">Equipo Avigest</p>
                </div>
                """
            )
            try:
                sg = SendGridAPIClient(api_key=os.environ.get('SENDGRID_API_KEY'))
                sg.send(message)
                # Redirigir al login con mensaje especial
                flash('Ingresa tu usuario y la contraseña temporal que llegó a tu correo.', 'success')
                return redirect(url_for('auth.login'))
            except Exception as e:
                flash('Error enviando el correo: ' + str(e), 'danger')
        else:
            flash('Correo no registrado.', 'danger')
    return render_template('auth/recuperar.html')


@auth.route('/cambiar_contraseña', methods=['GET', 'POST'])
@login_required
def cambiar_contraseña():
    if request.method == 'POST':
        nueva = request.form.get('nueva')
        confirmar = request.form.get('confirmar')
        if nueva != confirmar:
            flash('Las contraseñas no coinciden.', 'danger')
        else:
            current_user.set_password(nueva)
            current_user.temporal = False
            db.session.commit()
            flash('Contraseña cambiada exitosamente.', 'success')
            if current_user.rol == 'administrador':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('empleado.dashboard'))
    return render_template('auth/cambiar_contraseña.html')


@auth.route('/logout')
@login_required  # Asegura que solo se pueda cerrar sesión si hay un usuario autenticado
def logout():
    current_user.estado_en_linea = False  # Marcar usuario como fuera de línea
    # Registrar el cierre de sesión
    registro = RegistroConexiones(usuario_id=current_user.id, accion='cierre_sesion')
    db.session.add(registro)
    db.session.commit()
    
    # Limpiar datos del lote en la sesión
    if 'lote_id' in session:
        session.pop('lote_id')
    if 'lote_nombre' in session:
        session.pop('lote_nombre')
        
    logout_user()  # Usamos Flask-Login para cerrar la sesión
    flash('Has cerrado sesión exitosamente', 'success')
    return redirect(url_for('auth.login'))
