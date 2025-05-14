from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Mortalidad

def calcular_porcentaje_mortalidad(lote_id):
    """
    Calcular el porcentaje de mortalidad para un lote específico.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = (total_decesos / lote.cantidad_aves) * 100 if lote.cantidad_aves > 0 else 0
    return porcentaje_mortalidad

reporte_mortalidad_bp = Blueprint('reporte_mortalidad', __name__)

@reporte_mortalidad_bp.route('/mortalidad/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_mortalidad(lote_id):
    """
    Generar un reporte en PDF de la mortalidad para un lote específico usando FPDF.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()

    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Mortalidad - Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Cantidad Total de Aves: {lote.cantidad_aves}", ln=True)
    pdf.cell(0, 10, f"Total de Decesos: {total_decesos}", ln=True)
    pdf.cell(0, 10, f"Porcentaje de Mortalidad: {porcentaje_mortalidad:.2f}%", ln=True)
    pdf.ln(5)

    if mortalidad:
        pdf.cell(0, 10, "Registros de Mortalidad:", ln=True)
        pdf.ln(2)
        for registro in mortalidad:
            pdf.cell(0, 10, f"Fecha: {registro.fecha}", ln=True)
            pdf.cell(0, 10, f"  Decesos: {registro.numero_decesos}", ln=True)
            pdf.cell(0, 10, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%", ln=True)
            pdf.cell(0, 10, f"  Peso Promedio de aves muertas: {registro.peso_promedio or 'N/A'} kg", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {registro.observaciones or 'N/A'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de mortalidad para este lote.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_mortalidad_lote_{lote_id}.pdf'
    return response