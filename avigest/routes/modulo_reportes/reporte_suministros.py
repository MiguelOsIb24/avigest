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
from fpdf import FPDF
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

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Suministros - Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 10, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    if suministros:
        # Iterar sobre los suministros y agregarlos al reporte
        for suministro in suministros:
            pdf.cell(0, 10, f"- Producto: {suministro.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {suministro.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {suministro.cantidad_asignada} {suministro.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:

        pdf.cell(0, 10, "No hay registros de suministros.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_suministros_lote_{lote_id}.pdf'
    return response