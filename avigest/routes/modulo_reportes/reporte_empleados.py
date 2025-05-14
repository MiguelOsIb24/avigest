"""
Módulo de generación de reportes de empleados en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los usuarios registrados en el sistema.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Usuario

reporte_empleados_bp = Blueprint('reporte_empleados', __name__, url_prefix='/reportes/empleados')

@reporte_empleados_bp.route('/todos', methods=['GET'])
@login_required
def generar_reporte_usuarios():
    usuarios = Usuario.query.all()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte de Usuarios Registrados", ln=True)
    pdf.cell(0, 10, "---------------------------------", ln=True)
    pdf.ln(5)

    if usuarios:
        for usuario in usuarios:
            pdf.cell(0, 10, f"ID: {usuario.id}", ln=True)
            pdf.cell(0, 10, f"  Nombre de Usuario: {usuario.nombre_usuario}", ln=True)
            pdf.cell(0, 10, f"  Rol: {usuario.rol}", ln=True)
            pdf.cell(0, 10, f"  Estado: {'Activo' if usuario.estado == 1 else 'Inactivo'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay usuarios registrados.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_usuarios.pdf'
    return response