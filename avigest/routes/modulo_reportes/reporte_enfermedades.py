from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Enfermedades

reporte_enfermedades_bp = Blueprint('reporte_enfermedades', __name__, url_prefix='/reportes/enfermedades')

@reporte_enfermedades_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_enfermedades(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote_id).all()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Enfermedades - Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 10, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    if enfermedades:
        for enf in enfermedades:
            pdf.cell(0, 10, f"- Enfermedad: {enf.enfermedad}", ln=True)
            pdf.cell(0, 10, f"  Síntomas: {enf.sintomas}", ln=True)
            pdf.cell(0, 10, f"  Acciones Correctivas: {enf.acciones_correctivas or 'N/A'}", ln=True)
            pdf.cell(0, 10, f"  Fecha: {enf.fecha}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de enfermedades para este lote.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_enfermedades_lote_{lote_id}.pdf'
    return response
