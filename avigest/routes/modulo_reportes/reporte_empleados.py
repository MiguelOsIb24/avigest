"""
Módulo de generación de reportes de empleados en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los usuarios registrados en el sistema.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Usuario

reporte_empleados_bp = Blueprint('reporte_empleados', __name__, url_prefix='/reportes/empleados')

@reporte_empleados_bp.route('/todos', methods=['GET'])
@login_required
def generar_reporte_usuarios():
    """
    Generar un reporte en PDF con la lista de todos los usuarios registrados.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información como ID, nombre de usuario, rol y estado de cada usuario.
        - Si no hay usuarios registrados, se indica en el reporte.
    """
    usuarios = Usuario.query.all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Usuarios")

    # Encabezado del reporte
    pdf.drawString(50, 750, "Reporte de Usuarios Registrados")
    pdf.drawString(50, 730, "---------------------------------")
    y = 710

    if usuarios:
        for usuario in usuarios:
            pdf.drawString(50, y, f"ID: {usuario.id}")
            pdf.drawString(150, y, f"Nombre de Usuario: {usuario.nombre_usuario}")
            pdf.drawString(350, y, f"Rol: {usuario.rol}")
            pdf.drawString(450, y, f"Estado: {'Activo' if usuario.estado == '1' else 'Inactivo'}")
            y -= 20

            # Salto de página si el espacio es insuficiente
            if y < 50:
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(50, y, "No hay usuarios registrados.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_usuarios.pdf'
    return response