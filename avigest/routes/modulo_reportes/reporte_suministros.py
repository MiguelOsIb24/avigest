"""
Módulo de generación de reportes de suministros en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los suministros asignados a un lote específico. Utiliza Flask
para manejar las rutas y ReportLab para la generación de los documentos PDF.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

# Definición del Blueprint para las rutas de reportes de suministros
reporte_suministros_bp = Blueprint('reporte_suministros', __name__, url_prefix='/reportes/suministros')

@reporte_suministros_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_suministros(lote_id):
    """
    Generar un reporte en PDF de los suministros asignados a un lote específico.

    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información básica del lote (nombre, fecha de ingreso, cantidad de aves).
        - Lista los suministros asignados al lote, incluyendo detalles como el nombre del producto,
          fecha de asignación, cantidad asignada y observaciones.
        - Si no hay suministros registrados, se indica en el reporte.
    """
    # Obtener el lote y los suministros asociados
    lote = Lote.query.get_or_404(lote_id)
    suministros = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'suministros').all()

    # Crear el buffer para el PDF
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Suministros - Lote {lote.nombre}")

    # Encabezado del reporte
    pdf.drawString(50, 750, f"Reporte de Suministros - Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}")
    pdf.drawString(50, 710, f"No. de Aves: {lote.cantidad_aves}")

    y = 690
    if suministros:
        # Iterar sobre los suministros y agregarlos al reporte
        for suministro in suministros:
            pdf.drawString(70, y, f"- Producto: {suministro.inventario.nombre}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {suministro.fecha_asignacion.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad asignada: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}")
            y -= 20
    else:
        # Indicar que no hay registros si no existen suministros
        pdf.drawString(70, y, "No hay registros de suministros.")
        y -= 20

    # Guardar y devolver el PDF
    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_suministros_lote_{lote_id}.pdf'
    return response