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

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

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

    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte de Medicación - Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 8, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(8)

    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Medicamentos Asignados", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
    pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)

    if medicaciones:
        for medicacion in medicaciones:
            producto = medicacion.inventario.nombre
            fecha = medicacion.fecha_asignacion.strftime('%Y-%m-%d')
            cantidad = f"{medicacion.cantidad_asignada} {medicacion.inventario.unidad}"
            obs = medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'

            line_height = 7
            col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            max_lines = max(n_lines_obs, n_lines_producto, n_lines_fecha, n_lines_cantidad)
            row_height = line_height * max_lines

            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(60, 7, "Producto", 1, 0, "C", True)
                pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
                pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
                pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)

            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='L')
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros de medicación.", 1, 1, "C")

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