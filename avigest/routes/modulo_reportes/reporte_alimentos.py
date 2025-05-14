"""
Módulo de generación de reportes de alimentación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la alimentación asignada a un lote específico.

"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

reporte_alimentos_bp = Blueprint('reporte_alimentos', __name__, url_prefix='/reportes/alimentos')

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

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Alimentación - Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 10, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    if alimentos:
        for alimento in alimentos:
            pdf.cell(0, 10, f"- Producto: {alimento.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de alimentación.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_alimentos_lote_{lote_id}.pdf'
    return response