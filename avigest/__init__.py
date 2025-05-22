import os
from dotenv import load_dotenv
from flask import Flask, render_template
from flask_login import LoginManager  # Importar LoginManager
from avigest.extensions import db  # Importar db desde extensions
from avigest.routes.modulo_reportes import modulo_reportes_bp
from avigest.routes.modulo_reportes.reporte_general import reporte_general_bp
from avigest.routes.modulo_reportes.reporte_mortalidad import reporte_mortalidad_bp

# Registrar Blueprints
from avigest.routes.main import main
from avigest.routes.auth import auth
from avigest.routes.admin import admin
from avigest.routes.empleado import empleado
from avigest.routes.lotes import lotes_bp
from avigest.routes.lotes_empleado import dashboard_lotes_empleado_bp
from avigest.models import Usuario  # Importar el modelo Usuario
from avigest.routes.inventario import inventario_bp  # Importar el Blueprint principal de inventario
from avigest.routes.modulo_operativo import modulo_operativo_bp
from avigest.routes.modulo_gestion import modulo_gestion_bp

def create_app():
    load_dotenv()  # Cargar variables de entorno desde .env

    app = Flask(__name__)

    # Configuración de la aplicación usando variables de entorno
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default_secret')
    
    # Priorizar DATABASE_URL para Render, con fallback a SQLALCHEMY_DATABASE_URI
    database_url = os.environ.get('DATABASE_URL')
    if database_url and database_url.startswith("postgres://"):
        # Render usa postgres://, pero SQLAlchemy requiere postgresql://
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url or os.environ.get('SQLALCHEMY_DATABASE_URI')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializar extensiones
    db.init_app(app)

    # Configuración de Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)  # Asociar Flask-Login con la app
    login_manager.login_view = 'auth.login'  # Ruta de login para usuarios no autenticados
    login_manager.login_message = "Por favor, inicia sesión para acceder a esta página."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        """Cargar el usuario desde la base de datos por ID."""
        return Usuario.query.get(int(user_id))
    # Registrar Blueprints
    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(admin, url_prefix='/admin')
    app.register_blueprint(empleado, url_prefix='/empleado')
    app.register_blueprint(lotes_bp, url_prefix='/lotes')
    app.register_blueprint(inventario_bp, url_prefix='/inventario')  # Registrar inventario
    app.register_blueprint(modulo_operativo_bp, url_prefix='/modulo_operativo')
    app.register_blueprint(modulo_gestion_bp)
    app.register_blueprint(modulo_reportes_bp)
    app.register_blueprint(reporte_general_bp, url_prefix='/modulo_reportes/reporte_general')
    app.register_blueprint(reporte_mortalidad_bp, url_prefix='/modulo_reportes/reporte_mortalidad')
    app.register_blueprint(dashboard_lotes_empleado_bp, url_prefix='/lotes')
    @app.errorhandler(403)
    def forbidden_error(e):
        return render_template('errors/403.html'), 403

    return app
