"""
Script para configurar la base de datos PostgreSQL para Avigest
Este script crea las tablas en PostgreSQL basándose en el modelo SQLAlchemy
y opcionalmente crea un usuario administrador inicial.
"""

from avigest import create_app
from avigest.extensions import db
from avigest.models import Usuario, Lote, Inventario, Asignaciones, Mortalidad, PesoPromedio
from avigest.models import PesoAve, Enfermedades, LogModificaciones, RegistroConexiones
import os
import sys

def setup_database():
    try:
        # Crear la aplicación y contexto
        app = create_app()
        with app.app_context():
            # Crear todas las tablas
            print("Creando tablas en PostgreSQL...")
            db.create_all()
            
            # Verificar si necesitamos crear un usuario administrador inicial
            create_admin = os.environ.get('CREATE_ADMIN_USER', 'true').lower() == 'true'
            
            if create_admin and Usuario.query.filter_by(rol='administrador').count() == 0:
                print("Creando usuario administrador inicial...")
                admin = Usuario(
                    documento='admin123',
                    nombre_usuario='admin',
                    correo=os.environ.get('MAIL_FROM_EMAIL'),
                    rol='administrador',
                    estado=1
                )
                admin.set_password('admin123')  # ¡Cambiar esto en producción!
                
                db.session.add(admin)
                db.session.commit()
                print("✅ Usuario administrador creado con éxito")
            
            print("✅ Configuración de base de datos completada exitosamente")
            return True
    except Exception as e:
        print(f"❌ Error al configurar la base de datos: {e}")
        return False

if __name__ == "__main__":
    success = setup_database()
    if not success:
        sys.exit(1)  # Salir con error para que Render muestre que hubo un problema
