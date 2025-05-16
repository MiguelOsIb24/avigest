"""
Módulo de generación de reportes de empleados en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los usuarios registrados en el sistema.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Usuario

reporte_empleados_bp = Blueprint('reporte_empleados', __name__, url_prefix='/reportes/empleados')

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

@reporte_empleados_bp.route('/todos', methods=['GET'])
@login_required
def generar_reporte_usuarios():
    usuarios = Usuario.query.all()
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte de Usuarios Registrados", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(15, 7, "ID", 1, 0, "C", True)
    pdf.cell(30, 7, "Documento", 1, 0, "C", True)
    pdf.cell(40, 7, "Usuario", 1, 0, "C", True)
    pdf.cell(30, 7, "Rol", 1, 0, "C", True)
    pdf.cell(40, 7, "Correo", 1, 0, "C", True)
    pdf.cell(0, 7, "Estado", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if usuarios:
        for usuario in usuarios:
            id_ = str(usuario.id)
            documento = str(usuario.documento)
            nombre = usuario.nombre_usuario
            rol = usuario.rol
            correo = usuario.correo
            estado = 'Activo' if usuario.estado == 1 else 'Inactivo'
            line_height = 7
            col_widths = [15, 30, 40, 30, 40, pdf.w - pdf.l_margin - pdf.r_margin - 15 - 30 - 40 - 30 - 40]
            n_lines_id = max(1, int(pdf.get_string_width(id_) / (col_widths[0] - 2)) + 1)
            n_lines_documento = max(1, int(pdf.get_string_width(documento) / (col_widths[1] - 2)) + 1)
            n_lines_nombre = max(1, int(pdf.get_string_width(nombre) / (col_widths[2] - 2)) + 1)
            n_lines_rol = max(1, int(pdf.get_string_width(rol) / (col_widths[3] - 2)) + 1)
            n_lines_correo = max(1, int(pdf.get_string_width(correo) / (col_widths[4] - 2)) + 1)
            n_lines_estado = max(1, int(pdf.get_string_width(estado) / (col_widths[5] - 2)) + 1)
            max_lines = max(n_lines_id, n_lines_documento, n_lines_nombre, n_lines_rol, n_lines_correo, n_lines_estado)
            row_height = line_height * max_lines
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(15, 7, "ID", 1, 0, "C", True)
                pdf.cell(30, 7, "Documento", 1, 0, "C", True)
                pdf.cell(40, 7, "Usuario", 1, 0, "C", True)
                pdf.cell(30, 7, "Rol", 1, 0, "C", True)
                pdf.cell(40, 7, "Correo", 1, 0, "C", True)
                pdf.cell(0, 7, "Estado", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_id, id_, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_documento, documento, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_nombre, nombre, border=1, align='L')
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_rol, rol, border=1, align='L')
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[4], row_height / n_lines_correo, correo, border=1, align='L')
            x_new += col_widths[4]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[5], row_height / n_lines_estado, estado, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay usuarios registrados.", 1, 1, "C")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_usuarios.pdf'
    return response