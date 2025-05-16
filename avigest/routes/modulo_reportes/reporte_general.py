from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Inventario, Mortalidad, PesoPromedio, Enfermedades

reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/general')

# Subclase FPDF para marca de agua consistente en todas las páginas
class PDFConMarcaAgua(FPDF):
    def header(self):
        # Marca de agua en el fondo, igual en todas las páginas
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        # Siempre las mismas coordenadas y tamaño para todas las páginas
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)
        # No texto de encabezado

def render_tabla_inventario(pdf, items, titulo):
    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 10, titulo, ln=True, align="C")
    pdf.ln(5)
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

def reset_margins(pdf):
    """Restablece los márgenes y la posición X/Y después de un salto de página."""
    pdf.set_left_margin(10)
    pdf.set_right_margin(10)
    pdf.set_top_margin(10)
    pdf.set_auto_page_break(auto=False, margin=15)
    pdf.set_xy(pdf.l_margin, pdf.get_y())

@reporte_general_bp.route('/inventario', methods=['GET'])
@login_required
def reporte_general_inventario():
    pdf = PDFConMarcaAgua()
    pdf.add_page()
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='alimentacion').all(), "Alimentos")
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='medicamentos').all(), "Medicamentos")
    render_tabla_inventario(pdf, Inventario.query.filter_by(tipo='suministros').all(), "Suministros")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_inventario.pdf'
    return response

@reporte_general_bp.route('/gestion', methods=['GET'])
@login_required
def reporte_general_modulo_gestion():
    lotes = Lote.query.all()
    pdf = PDFConMarcaAgua()
    pdf.set_left_margin(10)
    pdf.set_right_margin(10)
    pdf.set_top_margin(10)
    pdf.set_auto_page_break(auto=False, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte General del Módulo de Gestión", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    for lote in lotes:
        pdf.set_font("Arial", "B", 14)
        pdf.set_fill_color(230, 230, 250)
        pdf.cell(0, 10, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})", ln=True, align="C", fill=True)
        pdf.ln(2)

        # Mortalidad (tabla)
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_decesos = sum(registro.numero_decesos for registro in mortalidad)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, f"Mortalidad (Total decesos: {total_decesos})", ln=True, align="L")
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
                    reset_margins(pdf)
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
        pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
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
        if pesos:
            for p in pesos:
                fecha = p.fecha_registro.strftime('%Y-%m-%d')
                peso = f"{p.peso_promedio} kg"
                responsable = p.responsable or 'N/A'
                line_height = 7
                col_widths = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
                n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
                n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[1] - 2)) + 1)
                n_lines_resp = max(1, int(pdf.get_string_width(responsable) / (col_widths[2] - 2)) + 1)
                max_lines = max(n_lines_fecha, n_lines_peso, n_lines_resp)
                row_height = line_height * max_lines
                if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                    pdf.add_page()
                    reset_margins(pdf)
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
                    reset_margins(pdf)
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
        pdf.ln(4)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_modulo_gestion.pdf'
    return response

@reporte_general_bp.route('/operativo', methods=['GET'])
@login_required
def reporte_general_modulo_operativo():
    from avigest.models import Asignaciones, Inventario

    lotes = Lote.query.all()
    pdf = PDFConMarcaAgua()
    pdf.add_page()
    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte General del Módulo Operativo", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    for lote in lotes:
        pdf.set_font("Arial", "B", 14)
        pdf.set_fill_color(230, 230, 250)
        pdf.cell(0, 10, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})", ln=True, align="C", fill=True)
        pdf.ln(2)

        # Medicación (tabla)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Medicación", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(60, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        if medicaciones:
            for m in medicaciones:
                producto = m.inventario.nombre
                fecha = m.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{m.cantidad_asignada} {m.inventario.unidad}"
                obs = m.observaciones if m.observaciones else 'No hay observaciones'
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
        pdf.ln(2)

        # Alimentación (tabla)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Alimentación", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(60, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        if alimentaciones:
            for a in alimentaciones:
                producto = a.inventario.nombre
                fecha = a.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{a.cantidad_asignada} {a.inventario.unidad}"
                obs = a.observaciones if a.observaciones else 'No hay observaciones'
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
            pdf.cell(0, 7, "No hay registros de alimentación.", 1, 1, "C")
        pdf.ln(2)

        # Suministros (tabla)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Suministros", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(60, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha Asignación", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        if suministros:
            for s in suministros:
                producto = s.inventario.nombre
                fecha = s.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{s.cantidad_asignada} {s.inventario.unidad}"
                obs = s.observaciones if s.observaciones else 'No hay observaciones'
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
        pdf.ln(4)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_modulo_operativo.pdf'
    return response

@reporte_general_bp.route('/global', methods=['GET'])
@login_required
def reporte_global_completo():
    from avigest.models import Asignaciones

    lotes = Lote.query.all()
    pdf = PDFConMarcaAgua()
    pdf.add_page()

    pdf.set_font("Arial", "B", 18)
    pdf.set_text_color(40, 40, 100)
    pdf.cell(0, 15, "Reporte Global Completo de Lotes", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(5)

    for lote in lotes:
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

        # Asignaciones de Inventario - Alimentación
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Alimentación", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(35, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        if alimentaciones:
            for a in alimentaciones:
                producto = a.inventario.nombre
                fecha = a.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{a.cantidad_asignada} {a.inventario.unidad}"
                obs = a.observaciones if a.observaciones else 'No hay observaciones'
                line_height = 7
                col_widths = [35, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 35 - 30]
                n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
                n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
                n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
                n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
                max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
                row_height = line_height * max_lines
                if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 10)
                    pdf.set_fill_color(220, 220, 220)
                    pdf.cell(35, 7, "Producto", 1, 0, "C", True)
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
            pdf.cell(0, 7, "No hay asignaciones de alimentación.", 1, 1, "C")
        pdf.ln(2)

        # Asignaciones de Inventario - Medicación
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Medicación", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(35, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        if medicaciones:
            for m in medicaciones:
                producto = m.inventario.nombre
                fecha = m.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{m.cantidad_asignada} {m.inventario.unidad}"
                obs = m.observaciones if m.observaciones else 'No hay observaciones'
                line_height = 7
                col_widths = [35, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 35 - 30]
                n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
                n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
                n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
                n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
                max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
                row_height = line_height * max_lines
                if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 10)
                    pdf.set_fill_color(220, 220, 220)
                    pdf.cell(35, 7, "Producto", 1, 0, "C", True)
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
            pdf.cell(0, 7, "No hay asignaciones de medicación.", 1, 1, "C")
        pdf.ln(2)

        # Asignaciones de Inventario - Suministros
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Suministros", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(35, 7, "Producto", 1, 0, "C", True)
        pdf.cell(35, 7, "Fecha", 1, 0, "C", True)
        pdf.cell(30, 7, "Cantidad", 1, 0, "C", True)
        pdf.cell(0, 7, "Observaciones", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        if suministros:
            for s in suministros:
                producto = s.inventario.nombre
                fecha = s.fecha_asignacion.strftime('%Y-%m-%d')
                cantidad = f"{s.cantidad_asignada} {s.inventario.unidad}"
                obs = s.observaciones if s.observaciones else 'No hay observaciones'
                line_height = 7
                col_widths = [35, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 35 - 30]
                n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
                n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
                n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
                n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
                max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
                row_height = line_height * max_lines
                if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                    pdf.add_page()
                    pdf.set_font("Arial", "B", 10)
                    pdf.set_fill_color(220, 220, 220)
                    pdf.cell(35, 7, "Producto", 1, 0, "C", True)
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
            pdf.cell(0, 7, "No hay asignaciones de suministros.", 1, 1, "C")
        pdf.ln(2)

        # Mortalidad (tabla)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Mortalidad", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_decesos = sum(registro.numero_decesos for registro in mortalidad)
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
            pdf.cell(0, 7, "No hay registros de mortalidad.", 1, 1, "C")
        pdf.ln(2)

        # Peso Promedio (tabla)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(0, 102, 204)
        pdf.cell(0, 9, "Peso Promedio", ln=True, align="L")
        pdf.set_text_color(0, 0, 0)
        pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
        pdf.set_font("Arial", "B", 10)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(30, 7, "Fecha", 1, 0, "C", True)
        pdf.cell(30, 7, "Peso", 1, 0, "C", True)
        pdf.cell(0, 7, "Responsable", 1, 1, "C", True)
        pdf.set_font("Arial", "", 9)
        if pesos:
            for p in pesos:
                fecha = p.fecha_registro.strftime('%Y-%m-%d')
                peso = f"{p.peso_promedio} kg"
                responsable = p.responsable or 'N/A'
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
        pdf.ln(6)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_global_completo.pdf'
    return response

@reporte_general_bp.route('/todos', methods=['GET'])
@login_required
def reporte_general_todos():
    pdf = PDFConMarcaAgua()
    pdf.add_page()
    render_tabla_inventario(pdf, Inventario.query.all(), "Inventario General")
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_todos.pdf'
    return response
