"""
Módulo de generación de reportes de inventario en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con el inventario del sistema.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Inventario
from datetime import datetime

class PDFReporteAvanzado(FPDF):
    def __init__(self, titulo=None, fecha_hora_str=None, fecha_generacion_str=None):
        super().__init__()
        self.titulo = titulo
        self.fecha_hora_str = fecha_hora_str
        self.fecha_generacion_str = fecha_generacion_str
        # Colores - Esquema de azul corporativo
        self.color_primario = (0, 102, 204)      # Azul principal
        self.color_secundario = (51, 153, 255)   # Azul secundario 
        self.color_terciario = (235, 245, 255)   # Azul muy claro para fondos
        self.color_texto = (50, 50, 80)          # Texto principal
        self.color_gris_claro = (220, 220, 220)  # Gris claro para filas alternas

    def header(self):
        # Marca de agua (logo difuminado)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)
        
        # Barra superior azul
        self.set_fill_color(*self.color_primario)
        self.rect(0, 0, self.w, 12, 'F')
        
        # Fecha y hora actual en la esquina superior derecha
        self.set_font('Arial', 'I', 8)
        self.set_text_color(255, 255, 255)
        fecha_actual = self.fecha_hora_str if self.fecha_hora_str else datetime.now().strftime('%d/%m/%Y %H:%M')
        self.set_xy(self.w - 50, 2)
        self.cell(45, 8, fecha_actual, 0, 0, 'R')
        
        # Usuario que generó el reporte
        self.set_xy(10, 2)
        self.cell(90, 8, f'Usuario: {current_user.nombre_usuario}', 0, 0, 'L')
        
        # Título del reporte
        self.set_y(20)
        self.set_font("Arial", "B", 18)
        self.set_text_color(*self.color_primario)
        self.cell(0, 15, self.titulo, 0, 1, 'C')
        
        # Línea separadora
        self.set_draw_color(*self.color_secundario)
        self.line(30, 38, self.w - 30, 38)
        
        self.ln(5)  # Espacio después del título

    def footer(self):
        # Barra inferior azul
        self.set_fill_color(*self.color_primario)
        self.rect(0, self.h - 12, self.w, 12, 'F')
        
        # Número de página
        self.set_y(-8)
        self.set_font('Arial', '', 8)
        self.set_text_color(255, 255, 255)
        self.cell(0, 5, f'Página {self.page_no()} / {{nb}}', 0, 0, 'C')
        
        # Texto del pie
        self.set_y(-8)
        self.set_x(10)
        self.cell(50, 5, 'AVIGEST - Sistema de Gestión Avícola', 0, 0, 'L')
        
        # Fecha de generación
        fecha_gen = self.fecha_generacion_str if self.fecha_generacion_str else datetime.now().strftime('%d/%m/%Y')
        self.set_y(-8)
        self.set_x(self.w - 60)
        self.cell(50, 5, f'Generado: {fecha_gen}', 0, 0, 'R')

def render_tabla_inventario(pdf, items, titulo):
    """
    Renderiza una tabla de inventario con manejo mejorado de saltos de página.
    
    Parámetros:
        pdf: Objeto PDF al que se añadirá la tabla
        items: Lista de elementos de inventario a mostrar
        titulo: Título de la sección
    """
    # Verificar si hay suficiente espacio para el título y la cabecera
    if pdf.get_y() + 25 > pdf.h - pdf.b_margin:
        pdf.add_page()
    
    # Título de la sección
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    
    # Rectángulo para el título
    pdf.set_fill_color(*pdf.color_terciario)
    pdf.rect(pdf.l_margin, pdf.get_y(), pdf.w - pdf.l_margin - pdf.r_margin, 10, 'F')
    pdf.set_xy(pdf.l_margin + 2, pdf.get_y() + 2)
    pdf.cell(0, 6, titulo, 0, 1, "L")
    pdf.ln(2)
    
    # Encabezados de la tabla
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(255, 255, 255)
    pdf.set_fill_color(*pdf.color_primario)
    
    col_widths = [35, 20, 30, 25, 25, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 20 - 30 - 25 - 25]
    
    pdf.cell(col_widths[0], 7, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 7, "Estado", 1, 0, "C", True)
    pdf.cell(col_widths[2], 7, "Fecha Ingreso", 1, 0, "C", True)
    pdf.cell(col_widths[3], 7, "Inicial", 1, 0, "C", True)
    pdf.cell(col_widths[4], 7, "Disponible", 1, 0, "C", True)
    pdf.cell(col_widths[5], 7, "Observaciones", 1, 1, "C", True)
    
    # Restablecer color del texto
    pdf.set_text_color(*pdf.color_texto)
    pdf.set_font("Arial", "", 9)
    
    if items:
        for idx, item in enumerate(items):
            # Alternar colores de fila para mejor legibilidad
            if idx % 2 == 0:
                pdf.set_fill_color(*pdf.color_terciario)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True  # Establecido en True para mantener bordes visibles
            
            # Preparar datos
            producto = item.nombre
            estado = 'Activo' if item.activo else 'Inactivo'
            fecha = item.fecha_ingreso.strftime('%d/%m/%Y')
            inicial = f"{item.cantidad_inicial} {item.unidad}"
            disponible = f"{item.cantidad_disponible} {item.unidad}"
            obs = item.observaciones if item.observaciones else 'No hay observaciones'
            
            # Calcular altura necesaria para la fila
            line_height = 7
            
            # Calcular líneas necesarias para cada celda
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_estado = max(1, int(pdf.get_string_width(estado) / (col_widths[1] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[2] - 2)) + 1)
            n_lines_inicial = max(1, int(pdf.get_string_width(inicial) / (col_widths[3] - 2)) + 1)
            n_lines_disponible = max(1, int(pdf.get_string_width(disponible) / (col_widths[4] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[5] - 2)) + 1)
            
            # Determinar altura máxima de la celda
            max_lines = max(n_lines_producto, n_lines_estado, n_lines_fecha, n_lines_inicial, n_lines_disponible, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si hay suficiente espacio para la fila
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                
                # Repite los encabezados
                pdf.set_font("Arial", "B", 10)
                pdf.set_text_color(255, 255, 255)
                pdf.set_fill_color(*pdf.color_primario)
                
                pdf.cell(col_widths[0], 7, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 7, "Estado", 1, 0, "C", True)
                pdf.cell(col_widths[2], 7, "Fecha Ingreso", 1, 0, "C", True)
                pdf.cell(col_widths[3], 7, "Inicial", 1, 0, "C", True)
                pdf.cell(col_widths[4], 7, "Disponible", 1, 0, "C", True)
                pdf.cell(col_widths[5], 7, "Observaciones", 1, 1, "C", True)
                
                # Restablecer colores para datos
                pdf.set_text_color(*pdf.color_texto)
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fondo alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar las celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Estado especial (verde para activo, rojo para inactivo)
            color_estado = (0, 128, 0) if estado == 'Activo' else (200, 0, 0)
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            
            # Estado (con color especial)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.set_text_color(*color_estado)
            pdf.multi_cell(col_widths[1], row_height / n_lines_estado, estado, border=1, align='C', fill=fill)
            pdf.set_text_color(*pdf.color_texto)  # Restaurar color normal
            
            # Fecha
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            
            # Cantidad inicial
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_inicial, inicial, border=1, align='R', fill=fill)
            
            # Cantidad disponible
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            # Destacar en rojo si está casi agotado
            if item.cantidad_disponible < (item.cantidad_inicial * 0.1) and item.cantidad_disponible > 0:
                pdf.set_text_color(200, 0, 0)
            elif item.cantidad_disponible == 0:
                pdf.set_text_color(200, 0, 0)
                disponible = "¡AGOTADO!"
            pdf.multi_cell(col_widths[4], row_height / n_lines_disponible, disponible, border=1, align='R', fill=fill)
            pdf.set_text_color(*pdf.color_texto)  # Restaurar color normal
            
            # Observaciones
            x_new += col_widths[4]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[5], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            
            # Avanzar al siguiente renglón
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(0, 10, "No hay registros disponibles.", 1, 1, "C", fill=True)
    
    pdf.ln(5)  # Espacio después de la tabla


reporte_inventario_bp = Blueprint('reporte_inventario', __name__, url_prefix='/inventario')

@reporte_inventario_bp.route('/alimentos', methods=['GET'])
@login_required
def reporte_inventario_alimentos():
    """
    Genera un reporte en PDF del inventario de alimentos.
    """
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado("Reporte de Inventario de Alimentos", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Información adicional sobre el reporte
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(*pdf.color_texto)
    pdf.multi_cell(0, 6, "Este reporte muestra el inventario actual de alimentos disponibles en el sistema, "
                         "incluyendo cantidades iniciales, disponibles y estado de cada producto.", 0, 'C')
    pdf.ln(5)
    
    # Generar la tabla de inventario
    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    render_tabla_inventario(pdf, alimentos, "Alimentos Disponibles")
    
    # Agregar resumen estadístico
    if alimentos:
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(*pdf.color_primario)
        pdf.cell(0, 7, "INFORMACIÓN ESTADÍSTICA", 0, 1)
        pdf.ln(2)
        
        # Calcular totales
        total_productos = len(alimentos)
        productos_activos = sum(1 for a in alimentos if a.activo)
        productos_agotados = sum(1 for a in alimentos if a.cantidad_disponible == 0)
        
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(*pdf.color_texto)
        pdf.cell(0, 7, f"Total de productos: {total_productos}", 0, 1)
        pdf.cell(0, 7, f"Productos activos: {productos_activos}", 0, 1)
        pdf.cell(0, 7, f"Productos agotados: {productos_agotados}", 0, 1)
    
    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_alimentos.pdf'
    return response

@reporte_inventario_bp.route('/medicacion', methods=['GET'])
@login_required
def reporte_inventario_medicacion():
    """
    Genera un reporte en PDF del inventario de medicamentos.
    """
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado("Reporte de Inventario de Medicación", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información adicional sobre el reporte
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(*pdf.color_texto)
    pdf.multi_cell(0, 6, "Este reporte muestra el inventario actual de medicamentos disponibles en el sistema, "
                         "incluyendo cantidades iniciales, disponibles y estado de cada producto.", 0, 'C')
    pdf.ln(5)
    
    # Generar la tabla de inventario
    medicamentos = Inventario.query.filter_by(tipo='medicamentos').all()
    render_tabla_inventario(pdf, medicamentos, "Medicamentos Disponibles")
    
    # Agregar resumen estadístico
    if medicamentos:
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(*pdf.color_primario)
        pdf.cell(0, 7, "INFORMACIÓN ESTADÍSTICA", 0, 1)
        pdf.ln(2)
        
        # Calcular totales
        total_productos = len(medicamentos)
        productos_activos = sum(1 for m in medicamentos if m.activo)
        productos_agotados = sum(1 for m in medicamentos if m.cantidad_disponible == 0)
        
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(*pdf.color_texto)
        pdf.cell(0, 7, f"Total de productos: {total_productos}", 0, 1)
        pdf.cell(0, 7, f"Productos activos: {productos_activos}", 0, 1)
        pdf.cell(0, 7, f"Productos agotados: {productos_agotados}", 0, 1)
    
    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response

@reporte_inventario_bp.route('/suministros', methods=['GET'])
@login_required
def reporte_inventario_suministros():
    """
    Genera un reporte en PDF del inventario de suministros.
    """
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado("Reporte de Inventario de Suministros", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información adicional sobre el reporte
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(*pdf.color_texto)
    pdf.multi_cell(0, 6, "Este reporte muestra el inventario actual de suministros disponibles en el sistema, "
                         "incluyendo cantidades iniciales, disponibles y estado de cada producto.", 0, 'C')
    pdf.ln(5)
    
    # Generar la tabla de inventario
    suministros = Inventario.query.filter_by(tipo='suministros').all()
    render_tabla_inventario(pdf, suministros, "Suministros Disponibles")
    
    # Agregar resumen estadístico
    if suministros:
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(*pdf.color_primario)
        pdf.cell(0, 7, "INFORMACIÓN ESTADÍSTICA", 0, 1)
        pdf.ln(2)
        
        # Calcular totales
        total_productos = len(suministros)
        productos_activos = sum(1 for s in suministros if s.activo)
        productos_agotados = sum(1 for s in suministros if s.cantidad_disponible == 0)
        
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(*pdf.color_texto)
        pdf.cell(0, 7, f"Total de productos: {total_productos}", 0, 1)
        pdf.cell(0, 7, f"Productos activos: {productos_activos}", 0, 1)
        pdf.cell(0, 7, f"Productos agotados: {productos_agotados}", 0, 1)
    
    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_suministros.pdf'
    return response
