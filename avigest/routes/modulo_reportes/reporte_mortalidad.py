from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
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
    Generar un reporte en PDF de la mortalidad para un lote específico.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()

    # Calcular el total de decesos y el porcentaje de mortalidad
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Mortalidad - Lote {lote.nombre}")

    # Encabezado del reporte
    pdf.drawString(50, 750, f"Reporte de Mortalidad - Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Cantidad Total de Aves: {lote.cantidad_aves}")
    pdf.drawString(50, 710, f"Total de Decesos: {total_decesos}")
    y = 690

    # Detalle de los registros de mortalidad
    if mortalidad:
        pdf.drawString(50, y, "Registros de Mortalidad:")
        y -= 20
        for registro in mortalidad:
            pdf.drawString(90, y, f"  Fecha: {registro.fecha}")
            y -= 15
            pdf.drawString(90, y, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%")
            y -= 15
            pdf.drawString(90, y, f"  Peso Promedio de aves muertas: {registro.peso_promedio or 'N/A'} kg")
            y -= 15
            pdf.drawString(90, y, f"  Observaciones: {registro.observaciones or 'N/A'}")
            y -= 20

            # Salto de página si el espacio es insuficiente
            if y < 50:
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(90, y, "No hay registros de mortalidad para este lote.")

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_mortalidad_lote_{lote_id}.pdf'
    return response