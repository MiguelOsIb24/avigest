from flask import Blueprint, render_template, request, redirect, url_for, flash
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
                return render_template('login.html')
            if usuario.check_password(contraseña):
                login_user(usuario)
                flash('Inicio de sesión exitoso', 'success')
                if usuario.rol == 'administrador':
                    return redirect(url_for('admin.dashboard'))
                else:
                    return redirect(url_for('empleado.dashboard'))
        flash('Nombre de usuario o contraseña incorrectos', 'danger')

    return render_template('login.html')


# @auth.route('/register', methods=['GET', 'POST'])
# @login_required  # Asegura que solo los usuarios autenticados puedan acceder
# def register():
#     # Restringir registro a administradores
#     if current_user.rol != 'administrador':
#         flash('Acceso denegado: Solo los administradores pueden registrar usuarios.', 'danger')
#         return redirect(url_for('auth.login'))
    
#     if request.method == 'POST':
#         nombre_usuario = request.form.get('nombre_usuario')
#         contraseña = request.form.get('contraseña')
#         rol = request.form.get('rol')

#         usuario_existente = Usuario.query.filter_by(nombre_usuario=nombre_usuario).first()
#         if usuario_existente:
#             flash('El nombre de usuario ya existe', 'warning')
#         else:
#             try:
#                 nuevo_usuario = Usuario(
#                     nombre_usuario=nombre_usuario,
#                     rol=rol
#                 )
#                 nuevo_usuario.set_password(contraseña)
#                 db.session.add(nuevo_usuario)
#                 db.session.commit()
#                 flash('Usuario registrado exitosamente', 'success')
#                 return redirect(url_for('auth.login'))
#             except Exception as e:
#                 db.session.rollback()
#                 flash(f'Error al registrar usuario: {e}', 'danger')

#     return render_template('register.html')

@auth.route('/logout')
@login_required  # Asegura que solo se pueda cerrar sesión si hay un usuario autenticado
def logout():
    logout_user()  # Usamos Flask-Login para cerrar la sesión
    flash('Has cerrado sesión exitosamente', 'success')
    return redirect(url_for('auth.login'))
