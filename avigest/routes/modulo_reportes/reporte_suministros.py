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

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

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

    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte de Suministros - Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 8, f"No. de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(8)

    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Suministros Asignados", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
    pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)

    if suministros:
        for suministro in suministros:
            producto = suministro.inventario.nombre
            fecha = suministro.fecha_asignacion.strftime('%Y-%m-%d')
            cantidad = f"{suministro.cantidad_asignada} {suministro.inventario.unidad}"
            obs = suministro.observaciones if suministro.observaciones else 'No hay observaciones'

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
        pdf.cell(0, 7, "No hay registros de suministros.", 1, 1, "C")

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_suministros_lote_{lote_id}.pdf'
    return response