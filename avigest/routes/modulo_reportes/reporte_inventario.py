from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Inventario

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

def render_tabla_inventario(pdf, items, titulo):
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, titulo, ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(35, 7, "Producto", 1, 0, "C", True)
    pdf.cell(20, 7, "Estado", 1, 0, "C", True)
    pdf.cell(30, 7, "Fecha Ingreso", 1, 0, "C", True)
    pdf.cell(25, 7, "Inicial", 1, 0, "C", True)
    pdf.cell(25, 7, "Disponible", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if items:
        for item in items:
            producto = item.nombre
            estado = 'Activo' if item.activo else 'Inactivo'
            fecha = item.fecha_ingreso.strftime('%Y-%m-%d')
            inicial = f"{item.cantidad_inicial} {item.unidad}"
            disponible = f"{item.cantidad_disponible} {item.unidad}"
            obs = item.observaciones if item.observaciones else 'No hay observaciones'
            line_height = 7
            col_widths = [35, 20, 30, 25, 25, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 20 - 30 - 25 - 25]
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[5] - 2)) + 1)
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_estado = max(1, int(pdf.get_string_width(estado) / (col_widths[1] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[2] - 2)) + 1)
            n_lines_inicial = max(1, int(pdf.get_string_width(inicial) / (col_widths[3] - 2)) + 1)
            n_lines_disponible = max(1, int(pdf.get_string_width(disponible) / (col_widths[4] - 2)) + 1)
            max_lines = max(n_lines_obs, n_lines_producto, n_lines_estado, n_lines_fecha, n_lines_inicial, n_lines_disponible)
            row_height = line_height * max_lines
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(35, 7, "Producto", 1, 0, "C", True)
                pdf.cell(20, 7, "Estado", 1, 0, "C", True)
                pdf.cell(30, 7, "Fecha Ingreso", 1, 0, "C", True)
                pdf.cell(25, 7, "Inicial", 1, 0, "C", True)
                pdf.cell(25, 7, "Disponible", 1, 0, "C", True)
                pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_estado, estado, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_fecha, fecha, border=1, align='L')
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_inicial, inicial, border=1, align='L')
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[4], row_height / n_lines_disponible, disponible, border=1, align='L')
            x_new += col_widths[4]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[5], row_height / n_lines_obs, obs, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros.", 1, 1, "C")
    pdf.ln(2)

reporte_inventario_bp = Blueprint('reporte_inventario', __name__, url_prefix='/inventario')

@reporte_inventario_bp.route('/alimentos', methods=['GET'])
@login_required
def reporte_inventario_alimentos():
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte de Inventario de Alimentos", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='alimentacion').all(), "Alimentos")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_alimentos.pdf'
    return response

@reporte_inventario_bp.route('/medicacion', methods=['GET'])
@login_required
def reporte_inventario_medicacion():
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte de Inventario de Medicación", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='medicamentos').all(), "Medicamentos")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response

@reporte_inventario_bp.route('/suministros', methods=['GET'])
@login_required
def reporte_inventario_suministros():
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte de Inventario de Suministros", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='suministros').all(), "Suministros")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_suministros.pdf'
    return response