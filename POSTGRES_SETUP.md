# Guía para configurar PostgreSQL en Render

Este documento explica cómo adaptar Avigest para usar PostgreSQL en Render, en lugar de MySQL.

## 1. Crear una base de datos PostgreSQL en Render

1. En tu dashboard de Render, selecciona "New +" y luego "PostgreSQL"
2. Configura los siguientes campos:
   - **Name**: avigest-postgres (o el nombre que prefieras)
   - **Database**: avigest (opcional, puedes dejar el valor generado automáticamente)
   - **User**: (dejar generado automáticamente)
   - **Region**: Selecciona "Oregon (US West)" para estar en la misma región que tu aplicación
   - **PostgreSQL Version**: 16
   - **Instance Type**: Free (para pruebas) o Basic (para más rendimiento)
3. Haz clic en "Create Database"

## 2. Configurar la variable de entorno para la conexión

Una vez creada la base de datos, Render te proporcionará información de conexión. Necesitas:

1. En tu servicio web Avigest, ve a "Environment" en el menú lateral
2. Busca la variable `SQLALCHEMY_DATABASE_URI`
3. Actualiza su valor con la cadena de conexión de PostgreSQL:
   ```
   postgresql://usuario:contraseña@host:puerto/nombre_db
   ```
   
   Render proporciona una variable llamada `DATABASE_URL` con la URL de conexión completa. 
   Puedes copiar esta variable directamente o usar:
   ```
   ${DATABASE_URL}
   ```

## 3. Ejecutar la migración de datos

Después de configurar la conexión:

1. Actualiza tu repositorio con los cambios que hemos hecho
2. Render ejecutará automáticamente el script `pg_setup.py` durante el despliegue, que creará todas las tablas

## 4. Posibles diferencias entre MySQL y PostgreSQL

Ten en cuenta que existen algunas diferencias entre MySQL y PostgreSQL:

1. **Tipos de datos**: Pueden haber pequeñas diferencias en los tipos de datos
2. **AUTO_INCREMENT**: En PostgreSQL se usa SERIAL o IDENTITY en lugar de AUTO_INCREMENT
3. **Comillas**: PostgreSQL usa comillas dobles para nombres de tabla/columna, mientras que MySQL usa comillas invertidas
4. **Funciones**: Algunas funciones pueden tener nombres diferentes

Si encuentras problemas específicos, es posible que necesites ajustar algunas consultas SQL en tu código.

## 5. Ventajas de usar PostgreSQL en Render

- Integración directa con tu aplicación
- Respaldos automáticos
- Escala según tus necesidades
- Estadísticas de rendimiento
- Panel de administración integrado
