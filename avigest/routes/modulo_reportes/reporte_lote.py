from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario, Mortalidad, PesoPromedio, Enfermedades
from avigest.routes.modulo_reportes.reporte_mortalidad import calcular_porcentaje_mortalidad

class PDFReporteBase(FPDF):
    def header(self):
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)

reporte_lote_bp = Blueprint('reporte_lote', __name__, url_prefix='/lote')

@reporte_lote_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_detalle(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = PDFReporteBase()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte del Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Cantidad de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(8)

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Medicación", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
    pdf.ln(2)

    # Alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Alimentación", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if alimentaciones:
        for alimento in alimentaciones:
            producto = alimento.inventario.nombre
            fecha = alimento.fecha_asignacion.strftime('%Y-%m-%d')
            cantidad = f"{alimento.cantidad_asignada} {alimento.inventario.unidad}"
            obs = alimento.observaciones if alimento.observaciones else 'No hay observaciones'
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
        pdf.cell(0, 7, "No hay registros de alimentación.", 1, 1, "C")
    pdf.ln(2)

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Suministros", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
    pdf.ln(2)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_lote_{lote_id}.pdf'
    return response

@reporte_lote_bp.route('/completo/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_completo(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = PDFReporteBase()
    pdf.add_page()

    # Título principal estético
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte Completo de Lote", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)

    # Tabla de datos generales del lote
    pdf.set_font("Arial", "B", 14)
    pdf.set_fill_color(230, 230, 250)
    pdf.cell(0, 10, f"Lote: {lote.nombre} (ID: {lote.id})", ln=True, align="C", fill=True)
    pdf.ln(2)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(35, 7, "Código", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha Ingreso", 1, 0, "C", True)
    pdf.cell(35, 7, "Cantidad Aves", 1, 0, "C", True)
    pdf.cell(0, 7, "Descripción", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    pdf.cell(35, 7, str(lote.codigo), 1)
    pdf.cell(35, 7, str(lote.fecha_ingreso), 1)
    pdf.cell(35, 7, str(lote.cantidad_aves), 1)
    pdf.cell(0, 7, str(lote.descripcion or 'N/A'), 1, 1)
    pdf.ln(2)

    # Medicación (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Medicación", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
    pdf.ln(2)

    # Alimentación (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Alimentación", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if alimentaciones:
        for alimento in alimentaciones:
            producto = alimento.inventario.nombre
            fecha = alimento.fecha_asignacion.strftime('%Y-%m-%d')
            cantidad = f"{alimento.cantidad_asignada} {alimento.inventario.unidad}"
            obs = alimento.observaciones if alimento.observaciones else 'No hay observaciones'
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
        pdf.cell(0, 7, "No hay registros de alimentación.", 1, 1, "C")
    pdf.ln(2)

    # Suministros (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Suministros", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(60, 7, "Producto", 1, 0, "C", True)
    pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if suministros:
        for item in suministros:
            producto = item.inventario.nombre
            fecha = item.fecha_asignacion.strftime('%Y-%m-%d')
            cantidad = f"{item.cantidad_asignada} {item.inventario.unidad}"
            obs = item.observaciones if item.observaciones else 'No hay observaciones'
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
                pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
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
    pdf.ln(2)

    # Peso promedio (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Peso Promedio", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Peso", 1, 0, "C", True)
    pdf.cell(0, 7, "Responsable", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if peso_promedio:
        for registro in peso_promedio:
            fecha = registro.fecha_registro.strftime('%Y-%m-%d')
            peso = f"{registro.peso_promedio} kg"
            responsable = registro.responsable or 'No especificado'
            line_height = 7
            col_widths = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[1] - 2)) + 1)
            n_lines_resp = max(1, int(pdf.get_string_width(responsable) / (col_widths[2] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_peso, n_lines_resp)
            row_height = line_height * max_lines
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
                pdf.cell(30, 7, "Peso", 1, 0, "C", True)
                pdf.cell(0, 7, "Responsable", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_peso, peso, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_resp, responsable, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros de peso promedio.", 1, 1, "C")
    pdf.ln(2)

    # Mortalidad (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Mortalidad", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)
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
            obs = registro.observaciones or 'No hay observaciones'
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
        pdf.cell(0, 7, "No hay registros de mortalidad.", 1, 1, "C")
    pdf.ln(2)

    # Enfermedades (tabla)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Enfermedades", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).all()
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
        pdf.cell(0, 7, "No hay registros de enfermedades.", 1, 1, "C")

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_completo_lote_{lote_id}.pdf'
    return response

@reporte_lote_bp.route('/gestion/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_gestion(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = PDFReporteBase()
    pdf.add_page()
    # Título principal
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, f"Reporte de Gestión del Lote: {lote.nombre}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 8, f"Cantidad Total de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(8)

    # Mortalidad (tabla)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote.id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, f"Mortalidad (Porcentaje: {porcentaje_mortalidad:.2f}%)", ln=True, align="L")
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
            obs = registro.observaciones or 'No hay observaciones'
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
        pdf.cell(0, 7, "No hay registros de mortalidad.", 1, 1, "C")
    pdf.ln(2)

    # Peso Promedio (tabla)
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Peso Promedio", ln=True, align="L")
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(220, 220, 220)
    pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
    pdf.cell(30, 7, "Peso", 1, 0, "C", True)
    pdf.cell(0, 7, "Responsable", 1, 1, "C", True)
    pdf.set_font("Arial", "", 9)
    if peso_promedio:
        for registro in peso_promedio:
            fecha = registro.fecha_registro.strftime('%Y-%m-%d')
            peso = f"{registro.peso_promedio} kg"
            responsable = registro.responsable or 'No especificado'
            line_height = 7
            col_widths = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[1] - 2)) + 1)
            n_lines_resp = max(1, int(pdf.get_string_width(responsable) / (col_widths[2] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_peso, n_lines_resp)
            row_height = line_height * max_lines
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                pdf.set_font("Arial", "B", 10)
                pdf.set_fill_color(220, 220, 220)
                pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
                pdf.cell(30, 7, "Peso", 1, 0, "C", True)
                pdf.cell(0, 7, "Responsable", 1, 1, "C", True)
                pdf.set_font("Arial", "", 9)
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='L')
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_peso, peso, border=1, align='L')
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_resp, responsable, border=1, align='L')
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        pdf.cell(0, 7, "No hay registros de peso promedio.", 1, 1, "C")
    pdf.ln(2)

    # Enfermedades (tabla)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).all()
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(0, 102, 204)
    pdf.cell(0, 9, "Enfermedades", ln=True, align="L")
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
        pdf.cell(0, 7, "No hay registros de enfermedades.", 1, 1, "C")

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_gestion_lote_{lote_id}.pdf'
    return response