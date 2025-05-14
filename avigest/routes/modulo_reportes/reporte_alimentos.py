"""
Módulo de generación de reportes de alimentación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la alimentación asignada a un lote específico.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

reporte_alimentos_bp = Blueprint('reporte_alimentos', __name__, url_prefix='/reportes/alimentos')

def verificar_margen(pdf, y):
    """
    Verifica si el margen inferior de la página ha sido alcanzado y realiza un salto de página si es necesario.

    Parámetros:
        pdf (Canvas): Objeto Canvas de ReportLab para la generación del PDF.
        y (int): Posición vertical actual en la página.

    Retorna:
        int: Nueva posición vertical después de verificar el margen.
    """
    if y < 50:  # Si el espacio es insuficiente
        pdf.showPage()  # Salto de página
        pdf.drawString(50, 750, "Reporte General de Inventario (Continuación)")
        return 730  # Reiniciar la posición vertical
    return y

@reporte_alimentos_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_alimentos(lote_id):
    """
    Generar un reporte en PDF de la alimentación asignada a un lote específico.

    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información básica del lote y una lista de los alimentos asignados.
        - Cada alimento incluye detalles como nombre, fecha de asignación, cantidad y observaciones.
        - Si no hay registros de alimentación, se indica en el reporte.
    """
    lote = Lote.query.get_or_404(lote_id)
    alimentos = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Alimentación - Lote {lote.nombre}")

    pdf.drawString(50, 750, f"Reporte de Alimentación - Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}")
    pdf.drawString(50, 710, f"No. de Aves: {lote.cantidad_aves}")

    y = 690
    if alimentos:
                for alimento in alimentos:
                    pdf.drawString(70, y, f"- Producto: {alimento.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
                    y -= 20
                    y = verificar_margen(pdf, y)
    else:
        pdf.drawString(90, y, "No hay registros de alimentación.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_alimentos_lote_{lote_id}.pdf'
    return response