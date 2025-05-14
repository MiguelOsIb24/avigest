"""
Módulo de generación de reportes de medicación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la medicación asignada a lotes específicos o al inventario general.

"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario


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

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Medicación - {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 10, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    if medicaciones:
        for medicacion in medicaciones:
            pdf.cell(0, 10, f"- Producto: {medicacion.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de medicación.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_medicacion_lote_{lote_id}.pdf'
    return response

@reporte_general_bp.route('/inventario_medicacion', methods=['GET'])
@login_required
def generar_reporte_inventario_medicacion():
    buffer = BytesIO()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte de Inventario de Medicación", ln=True)
    pdf.ln(5)

    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.cell(0, 10, f"- {item.nombre}: {item.cantidad} {item.unidad}", ln=True)
    else:
        pdf.cell(0, 10, "No hay registros de medicación.", ln=True)

    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response