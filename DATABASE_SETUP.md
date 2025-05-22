# Guía para la configuración de Base de Datos en Render

Este documento explica cómo configurar una base de datos MySQL externa para usar con Avigest en Render.

## Opciones de proveedores de MySQL

1. **PlanetScale** (recomendado para desarrollo)
   - Ofrece un plan gratuito
   - Sitio web: https://planetscale.com/
   - Muy fácil de configurar y tiene un rendimiento excelente

2. **Clever Cloud**
   - Sitio web: https://www.clever-cloud.com/
   - Tiene opciones gratuitas para desarrollo

3. **Railway**
   - Sitio web: https://railway.app/
   - Buena opción con plan gratuito

4. **AWS RDS**
   - Para entornos de producción
   - Opción más robusta pero pagada

## Pasos para configurar una base de datos MySQL en PlanetScale

1. Crea una cuenta en PlanetScale
2. Crea una nueva base de datos llamada "avigest"
3. Crea una contraseña de base de datos (esto te dará las credenciales)
4. En la configuración de la conexión, selecciona "Connect with": MySQL
5. Copia la cadena de conexión proporcionada

## Configurar Render para usar la base de datos externa

1. Ve a tu servicio web en Render
2. Haz clic en "Environment" en el menú lateral
3. Encuentra la variable `SQLALCHEMY_DATABASE_URI`
4. Actualiza su valor con la cadena de conexión de tu base de datos externa
   - Formato: `mysql+pymysql://usuario:contraseña@host:puerto/avigest`

## Importar la estructura y datos iniciales

Una vez configurada la conexión, necesitarás crear las tablas en tu nueva base de datos:

1. Conéctate a tu base de datos usando MySQL Workbench, DBeaver u otra herramienta
2. Importa el archivo `avigest.sql` para crear todas las tablas y datos iniciales

Alternativamente, el script `build.sh` incluye un comando para crear las tablas usando SQLAlchemy.

## Posibles problemas y soluciones

- **Error de conexión**: Asegúrate de que las credenciales son correctas y que tu base de datos permite conexiones desde IPs externas
- **Problemas de latencia**: Si la aplicación se siente lenta, considera usar un proveedor de bases de datos en la misma región que tu aplicación Render
- **Límites del plan gratuito**: Revisa las limitaciones de tu plan de base de datos (conexiones simultáneas, almacenamiento)
