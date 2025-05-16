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

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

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

    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte de Mortalidad - Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Cantidad Total de Aves: {lote.cantidad_aves}", ln=True)
    pdf.cell(0, 8, f"Total de Decesos: {total_decesos}", ln=True)
    pdf.cell(0, 8, f"Porcentaje de Mortalidad: {porcentaje_mortalidad:.2f}%", ln=True)
    pdf.ln(8)

    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Registros de Mortalidad", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Decesos", 1, 0, "C", True)
    pdf.cell(30, 7, "Peso Promedio", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)

    if mortalidad:
        for registro in mortalidad:
            fecha = str(registro.fecha)
            decesos = str(registro.numero_decesos)
            peso = str(registro.peso_promedio or 'N/A') + " kg"
            obs = registro.observaciones or 'N/A'

            line_height = 7
            col_widths = [30, 30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30 - 30]
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
            n_lines_decesos = max(1, int(pdf.get_string_width(decesos) / (col_widths[1] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_decesos, n_lines_peso, n_lines_obs)
            row_height = line_height * max_lines

            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
                pdf.cell(30, 7, "Decesos", 1, 0, "C", True)
                pdf.cell(30, 7, "Peso Promedio", 1, 0, "C", True)
                pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)

            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_decesos, decesos, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_peso, peso, border=1, align='L')
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros de mortalidad para este lote.", 1, 1, "C")

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_mortalidad_lote_{lote_id}.pdf'
    return response