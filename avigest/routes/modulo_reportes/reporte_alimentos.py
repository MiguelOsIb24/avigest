from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

reporte_alimentos_bp = Blueprint('reporte_alimentos', __name__, url_prefix='/reportes/alimentos')

@reporte_alimentos_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_alimentos(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    alimentos = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Alimentación - Lote {lote.nombre}")

    pdf.drawString(50, 750, f"Reporte de Alimentación - Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}")
    pdf.drawString(50, 710, f"No. de Aves: {lote.cantidad_aves}")

    y = 690
    for alimento in alimentos:
        pdf.drawString(50, y, f"- {alimento.inventario.nombre}: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_alimentos_lote_{lote_id}.pdf'
    return response