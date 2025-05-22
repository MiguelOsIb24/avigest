# Avigest - Sistema de Gestión Avícola

Avigest es un sistema de gestión avícola completo desarrollado con Flask. Permite administrar lotes de aves, inventario, medicamentos, alimentación y generar reportes.

## Despliegue en Render

Este proyecto está configurado para ser desplegado en Render con una base de datos PostgreSQL.

### Requisitos previos

1. Una cuenta en [Render](https://render.com/)
2. Un repositorio Git con el código del proyecto

### Pasos para el despliegue

1. **Crear una base de datos PostgreSQL en Render**:
   - En el dashboard de Render, selecciona "New +" → "PostgreSQL"
   - Configura la base de datos:
     - **Name**: avigest-postgres (o el nombre que prefieras)
     - **Database/User**: Deja los valores predeterminados
     - **Region**: Elige la misma región donde desplegarás tu aplicación
     - **Plan**: Free (para pruebas) o un plan pagado para producción
   - Haz clic en "Create Database"

2. **Crear un servicio web para la aplicación**:
   - En el dashboard de Render, selecciona "New +" → "Web Service"
   - Conecta tu repositorio Git
   - Configura el servicio:
     - **Name**: avigest
     - **Runtime**: Python 3
     - **Build Command**: `./build.sh`
     - **Start Command**: `gunicorn -c gunicorn_config.py wsgi:app`
     - **Plan**: Free (para pruebas) o un plan pagado para producción
   - En la sección "Advanced" → "Health Check Path", ingresa: `/healthz`

3. **Configurar las variables de entorno**:
   - Render conectará automáticamente la base de datos y la aplicación
   - Asegúrate de configurar las siguientes variables:
     - `SECRET_KEY`: Una clave secreta para tu aplicación
     - `SENDGRID_API_KEY`: Tu API key de SendGrid (si usas SendGrid para correos)
     - `MAIL_FROM_EMAIL`: La dirección de correo para enviar notificaciones

4. **Iniciar el despliegue**:
   - Haz clic en "Create Web Service"
   - Render desplegará automáticamente tu aplicación

### Estructura de archivos importantes

- `build.sh`: Script que se ejecuta durante el despliegue para instalar dependencias y configurar la base de datos
- `pg_setup.py`: Script que crea las tablas en PostgreSQL y un usuario administrador inicial
- `gunicorn_config.py`: Configuración del servidor Gunicorn
- `wsgi.py`: Punto de entrada para el servidor web
- `Procfile`: Define el comando para iniciar la aplicación

## Desarrollo local

Para ejecutar el proyecto localmente:

1. Clona el repositorio
2. Crea un entorno virtual: `python -m venv venv`
3. Activa el entorno virtual:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Instala las dependencias: `pip install -r requirements.txt`
5. Configura las variables de entorno en un archivo `.env`
6. Inicia la aplicación: `python run.py`

## Acceso inicial

Después del despliegue, se crea un usuario administrador por defecto:
- **Usuario**: admin
- **Contraseña**: admin123

**¡Importante!** Cambia la contraseña inmediatamente después del primer inicio de sesión.

## Soporte

Para preguntas o problemas, contacta al equipo de desarrollo.
