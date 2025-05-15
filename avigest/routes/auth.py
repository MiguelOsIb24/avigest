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
from avigest.models import Usuario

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
        nombre_usuario = request.form.get('nombre_usuario')
        contraseña = request.form.get('contraseña')

        usuario = Usuario.query.filter_by(nombre_usuario=nombre_usuario).first()
        if usuario:
            if usuario.estado != 1:  # Verificar si el usuario está activo
                flash('Tu cuenta está desactivada. Por favor, contacta al administrador.', 'danger')
                return render_template('auth/login.html')
            if usuario.check_password(contraseña):
                login_user(usuario)
                flash('Inicio de sesión exitoso', 'success')
                if getattr(usuario, 'temporal', False):  # Redirigir si tiene contraseña temporal
                    return redirect(url_for('auth.cambiar_contraseña'))
                if usuario.rol == 'administrador':
                    return redirect(url_for('admin.dashboard'))
                else:
                    return redirect(url_for('empleado.dashboard'))
        flash('Nombre de usuario o contraseña incorrectos', 'danger')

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
                from_email='avigestgerencia@gmail.com',
                to_emails=correo,
                subject='Recuperación de contraseña',
                html_content=f'<strong>Tu contraseña temporal es: {temp_password}</strong>'
            )
            try:
                sg = SendGridAPIClient(api_key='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')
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
    logout_user()  # Usamos Flask-Login para cerrar la sesión
    flash('Has cerrado sesión exitosamente', 'success')
    return redirect(url_for('auth.login'))
