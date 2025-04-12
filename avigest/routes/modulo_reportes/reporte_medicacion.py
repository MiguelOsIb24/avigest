from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario

def verificar_margen(pdf, y):
    """
    Verifica si el margen inferior se ha alcanzado y realiza un salto de página si es necesario.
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
    Generar un reporte específico de inventario de medicación.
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