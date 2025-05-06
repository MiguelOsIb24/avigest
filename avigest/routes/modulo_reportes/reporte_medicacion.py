"""
Módulo de generación de reportes de medicación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la medicación asignada a lotes específicos o al inventario general.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

def verificar_margen(pdf, y):
    """
    Verifica si el margen inferior de la página ha sido alcanzado y realiza un salto de página si es necesario.

    Parámetros:
        pdf (Canvas): Objeto Canvas de ReportLab para la generación del PDF.
        y (int): Posición vertical actual en la página.

    Retorna:
        int: Nueva posición vertical después de verificar el margen.
    """
    if y < 50:
        pdf.showPage()
        y = 750  # Reiniciar la posición Y al inicio de la página
    return y

reporte_medicacion_bp = Blueprint('reporte_medicacion', __name__, url_prefix='/reportes/medicacion')
reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/reportes/general')

@reporte_medicacion_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_medicacion(lote_id):
    """
    Generar un reporte en PDF de la medicación asignada a un lote específico.

    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información básica del lote y una lista de los medicamentos asignados.
        - Cada medicamento incluye detalles como nombre, fecha de asignación, cantidad y observaciones.
        - Si no hay registros de medicación, se indica en el reporte.
    """
    lote = Lote.query.get_or_404(lote_id)
    medicaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Medicación - Lote {lote.nombre}")

    y = 750
    pdf.drawString(50, y, f"Reporte de Medicación - {lote.nombre}")
    y -= 20
    pdf.drawString(50, y, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}")
    y -= 20
    pdf.drawString(50, y, f"No. de Aves: {lote.cantidad_aves}")
    y -= 20
    if medicaciones:
            for medicacion in medicaciones:
                pdf.drawString(70, y, f"- Producto: {medicacion.inventario.nombre}")
                y -= 20
                pdf.drawString(90, y, f"Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}")  
                y -= 20
                pdf.drawString(90, y, f"Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                y -= 20
                pdf.drawString(90, y, f"Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}")
                y -= 20             
                # Salto de página si el espacio es insuficiente
                y = verificar_margen(pdf, y)
            else:
                pdf.drawString(90, y, "No hay registros de medicación.")
                y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_medicacion_lote_{lote_id}.pdf'
    return response

@reporte_general_bp.route('/inventario_medicacion', methods=['GET'])
@login_required
def generar_reporte_inventario_medicacion():
    """
    Generar un reporte en PDF del inventario de medicación.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye una lista de todos los medicamentos en el inventario.
        - Cada medicamento incluye detalles como nombre, cantidad disponible, unidad y observaciones.
        - Si no hay registros de medicación, se indica en el reporte.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Inventario de Medicación")

    pdf.drawString(50, 750, "Reporte de Inventario de Medicación")
    y = 730

    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad} {item.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response