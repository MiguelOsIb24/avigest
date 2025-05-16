from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Enfermedades

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

reporte_enfermedades_bp = Blueprint('reporte_enfermedades', __name__, url_prefix='/r/reportes/enfermedades')

@reporte_enfermedades_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_enfermedades(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote_id).all()
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte de Enfermedades - Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Cantidad de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(8)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Registros de Enfermedades", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(35, 7, "Enfermedad", 1, 0, "C", True)
    pdf.cell(45, 7, "Síntomas", 1, 0, "C", True)
    pdf.cell(60, 7, "Acciones Correctivas", 1, 0, "C", True)
    pdf.cell(0, 7, "Fecha", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if enfermedades:
        for enf in enfermedades:
            enfermedad = enf.enfermedad
            sintomas = enf.sintomas
            acciones = enf.acciones_correctivas or 'N/A'
            fecha = str(enf.fecha)
            line_height = 7
            col_widths = [35, 45, 60, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 45 - 60]
            n_lines_enfermedad = max(1, int(pdf.get_string_width(enfermedad) / (col_widths[0] - 2)) + 1)
            n_lines_sintomas = max(1, int(pdf.get_string_width(sintomas) / (col_widths[1] - 2)) + 1)
            n_lines_acciones = max(1, int(pdf.get_string_width(acciones) / (col_widths[2] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_enfermedad, n_lines_sintomas, n_lines_acciones, n_lines_fecha)
            row_height = line_height * max_lines
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(35, 7, "Enfermedad", 1, 0, "C", True)
                pdf.cell(45, 7, "Síntomas", 1, 0, "C", True)
                pdf.cell(60, 7, "Acciones Correctivas", 1, 0, "C", True)
                pdf.cell(0, 7, "Fecha", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_enfermedad, enfermedad, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_sintomas, sintomas, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_acciones, acciones, border=1, align='L')
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_fecha, fecha, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros de enfermedades para este lote.", 1, 1, "C")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_enfermedades_lote_{lote_id}.pdf'
    return response
