from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario, Mortalidad, PesoPromedio, Enfermedades
from avigest.routes.modulo_reportes.reporte_mortalidad import calcular_porcentaje_mortalidad
from datetime import datetime

class PDFReporteBase(FPDF):
    def __init__(self, titulo=None, orientation='P', unit='mm', format='A4', fecha_hora_str=None, fecha_generacion_str=None):
        # Llamar al constructor de FPDF con los parámetros correctos
        super().__init__(orientation=orientation, unit=unit, format=format)
        self.titulo = titulo
        self.fecha_hora_str = fecha_hora_str
        self.fecha_generacion_str = fecha_generacion_str
        # Colores - Esquema de azul corporativo
        self.color_primario = (0, 102, 204)      # Azul principal
        self.color_secundario = (51, 153, 255)   # Azul secundario 
        self.color_terciario = (235, 245, 255)   # Azul muy claro para fondos
        self.color_texto = (50, 50, 80)          # Texto principal
        self.color_gris_claro = (220, 220, 220)  # Gris claro para filas alternas
        self.color_titulo = self.color_primario
    
    def header(self):
        # Marca de agua (logo difuminado)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=200, h=0)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(1)
        
        # Barra superior azul
        self.set_fill_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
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
        
        # Título del reporte (solo si hay título definido)
        if self.titulo:
            self.set_y(20)
            self.set_font("Arial", "B", 18)
            self.set_text_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
            self.cell(0, 15, self.titulo, 0, 1, 'C')
            
            # Línea separadora
            self.set_draw_color(self.color_secundario[0], self.color_secundario[1], self.color_secundario[2])
            self.line(30, 38, self.w - 30, 38)
            
            self.ln(5)  # Espacio después del título

    def footer(self):
        # Barra inferior azul
        self.set_fill_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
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
    
    def crear_seccion(self, titulo, altura=10):
        """Crea una sección con título destacado"""
        # Verificar si hay espacio suficiente para la sección
        if self.get_y() + altura + 15 > self.h - 20:
            self.add_page()
            
        self.set_font('Arial', 'B', 12)
        self.set_text_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
        
        # Rectángulo para el título
        self.set_fill_color(self.color_terciario[0], self.color_terciario[1], self.color_terciario[2])
        self.rect(self.l_margin, self.get_y(), self.w - self.l_margin - self.r_margin, altura, 'F')
        self.set_xy(self.l_margin + 2, self.get_y() + 2)
        self.cell(0, altura - 4, titulo, 0, 1, "L")
        self.ln(2)
        
        # Restaurar color del texto
        self.set_text_color(self.color_texto[0], self.color_texto[1], self.color_texto[2])

reporte_lote_bp = Blueprint('reporte_lote', __name__, url_prefix='/lote')

@reporte_lote_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_detalle(lote_id):
    """
    Genera un reporte detallado en PDF de un lote específico, incluyendo medicación,
    alimentación y suministros asignados.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    # Obtener datos del lote
    lote = Lote.query.get_or_404(lote_id)
    
    # Capturar fecha y hora de generación
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase(f"Reporte del Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información del lote - formato mejorado
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 50, 'F')
    
    # Datos principales del lote
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.cell(50, 8, "Información del Lote", 0, 1)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    # Mostrar datos en dos columnas
    col1_x = 30
    col2_x = pdf.w / 2 + 10
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Nombre del Lote:", 0, 0)
    pdf.cell(50, 8, lote.nombre, 0, 1)
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Código:", 0, 0)
    pdf.cell(50, 8, lote.codigo, 0, 1)
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Fecha de Ingreso:", 0, 0)
    pdf.cell(50, 8, lote.fecha_ingreso.strftime('%d/%m/%Y'), 0, 1)
    
    # Información adicional en la columna derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Datos Generales:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(50, 8, f"Cantidad de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Obtener conteos para mostrar en el resumen
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Registros de medicación: {len(medicaciones)}", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Registros de alimentación: {len(alimentaciones)}", 0, 1)
    
    pdf.ln(10)  # Espacio después del recuadro informativo

    # SECCIÓN DE MEDICACIÓN
    pdf.crear_seccion("MEDICACIÓN ASIGNADA")
    
    # Definir anchos de columna
    col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if medicaciones:
        # Mostrar cada medicación con colores alternados
        for idx, medicacion in enumerate(medicaciones):
            # Datos del registro
            producto = medicacion.inventario.nombre
            fecha = medicacion.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{medicacion.cantidad_asignada} {medicacion.inventario.unidad}"
            obs = medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("MEDICACIÓN ASIGNADA (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de medicación.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE ALIMENTACIÓN
    pdf.crear_seccion("ALIMENTACIÓN ASIGNADA")
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if alimentaciones:
        # Mostrar cada alimentación con colores alternados
        for idx, alimento in enumerate(alimentaciones):
            # Datos del registro
            producto = alimento.inventario.nombre
            fecha = alimento.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{alimento.cantidad_asignada} {alimento.inventario.unidad}"
            obs = alimento.observaciones if alimento.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("ALIMENTACIÓN ASIGNADA (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de alimentación.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE SUMINISTROS
    pdf.crear_seccion("SUMINISTROS ASIGNADOS")
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if suministros:
        # Mostrar cada suministro con colores alternados
        for idx, suministro in enumerate(suministros):
            # Datos del registro
            producto = suministro.inventario.nombre
            fecha = suministro.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{suministro.cantidad_asignada} {suministro.inventario.unidad}"
            obs = suministro.observaciones if suministro.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("SUMINISTROS ASIGNADOS (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de suministros.", 1, 1, "C", fill=True)
    
    # Si hay espacio, añadir un resumen
    if pdf.get_y() + 50 < pdf.h - pdf.b_margin:
        pdf.ln(10)
        pdf.crear_seccion("RESUMEN GENERAL")
        
        # Cuadro de resumen
        resumen_y = pdf.get_y() + 5
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 50, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Estado General del Lote: {lote.nombre}", 0, 1)
        
        # Estadísticas en filas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"Registros de medicación: {len(medicaciones)}", 0, 0)
        pdf.cell(80, 8, f"Registros de alimentación: {len(alimentaciones)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"Registros de suministros: {len(suministros)}", 0, 0)
        pdf.cell(80, 8, f"Total de registros: {len(medicaciones) + len(alimentaciones) + len(suministros)}", 0, 1)
        
        # Mostrar fecha del reporte
        pdf.set_x(40)
        pdf.cell(0, 8, f"Fecha de generación del reporte: {datetime.now().strftime('%d/%m/%Y')}", 0, 1)

    # Generar el PDF y enviarlo como respuesta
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
    """
    Genera un reporte completo en PDF de un lote específico, incluyendo todos los
    datos relacionados: información general, medicación, alimentación, suministros,
    peso promedio, mortalidad y enfermedades.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    # Obtener datos del lote
    lote = Lote.query.get_or_404(lote_id)
    
    # Capturar fecha y hora de generación
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase(f"Reporte Completo de Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información del lote - cuadro destacado
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 60, 'F')
    
    # Título dentro del cuadro
    pdf.set_font("Arial", "B", 14)
    # Usar color_primario en lugar de color_titulo
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.cell(pdf.w - 60, 8, f"Lote: {lote.nombre} (ID: {lote.id})", 0, 1, 'C')
    
    # Datos del lote en dos columnas
    pdf.ln(3)
    col1_x = 30
    col2_x = pdf.w / 2 + 10
    
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    # Columna 1
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Código:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(50, 8, str(lote.codigo), 0, 1)
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.set_font("Arial", "B", 10)
    pdf.cell(40, 8, "Fecha Ingreso:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(50, 8, lote.fecha_ingreso.strftime('%d/%m/%Y'), 0, 1)
    
    # Columna 2
    pdf.set_xy(col2_x, pdf.get_y() - 16)  # Alineado con el inicio de columna 1
    pdf.set_font("Arial", "B", 10)
    pdf.cell(40, 8, "Cantidad de Aves:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(50, 8, f"{lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Sección donde se muestra la descripción del lote
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "B", 10)
    pdf.cell(40, 8, "Descripción:", 0, 0)

    # Modificación: Usar multi_cell para descripción y ajustar el ancho disponible
    desc_width = pdf.w - col2_x - 50 - 10  # Ancho disponible para descripción
    pdf.set_font("Arial", "", 10)
    pdf.set_xy(col2_x + 40, pdf.get_y())
    pdf.multi_cell(desc_width, 8, str(lote.descripcion or 'No especificada'), 0, 'L')

    # Ajustar la posición Y después de la descripción para asegurar espacio adecuado
    # especialmente si la descripción ocupa múltiples líneas
    lineas_desc = max(1, int(len(str(lote.descripcion or '')) / 40) + 1)  # Estimación de líneas
    if lineas_desc > 1:
        pdf.ln(8 * (lineas_desc - 1))  # Ajustar espacio basado en número de líneas
    
    # Resetear posición para continuar después del cuadro
    pdf.set_y(pdf.get_y() + 10)
    
    # SECCIÓN DE MEDICACIÓN
    pdf.ln(5)
    pdf.crear_seccion("1. MEDICACIÓN ASIGNADA")
    
    # Obtener datos de medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').order_by(Asignaciones.fecha_asignacion).all()
    
    # Definir anchos de columna
    col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if medicaciones:
        # Mostrar cada medicación con colores alternados
        for idx, medicacion in enumerate(medicaciones):
            # Datos del registro
            producto = medicacion.inventario.nombre
            fecha = medicacion.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{medicacion.cantidad_asignada} {medicacion.inventario.unidad}"
            obs = medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("1. MEDICACIÓN ASIGNADA (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de medicación.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE ALIMENTACIÓN
    pdf.crear_seccion("2. ALIMENTACIÓN ASIGNADA")
    
    # Obtener datos de alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').order_by(Asignaciones.fecha_asignacion).all()
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if alimentaciones:
        # Mostrar cada alimentación con colores alternados
        for idx, alimento in enumerate(alimentaciones):
            # Datos del registro
            producto = alimento.inventario.nombre
            fecha = alimento.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{alimento.cantidad_asignada} {alimento.inventario.unidad}"
            obs = alimento.observaciones if alimento.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("2. ALIMENTACIÓN ASIGNADA (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de alimentación.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE SUMINISTROS
    pdf.crear_seccion("3. SUMINISTROS ASIGNADOS")
    
    # Obtener datos de suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').order_by(Asignaciones.fecha_asignacion).all()
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if suministros:
        # Mostrar cada suministro con colores alternados
        for idx, item in enumerate(suministros):
            # Datos del registro
            producto = item.inventario.nombre
            fecha = item.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{item.cantidad_asignada} {item.inventario.unidad}"
            obs = item.observaciones if item.observaciones else 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("3. SUMINISTROS ASIGNADOS (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de suministros.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE PESO PROMEDIO
    pdf.crear_seccion("4. REGISTROS DE PESO PROMEDIO")
    
    # Obtener datos de peso promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).order_by(PesoPromedio.fecha_registro).all()
    
    # Definir anchos de columna
    col_widths_peso = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
    pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if peso_promedio:
        # Mostrar cada registro con colores alternados
        for idx, registro in enumerate(peso_promedio):
            # Datos del registro
            fecha = registro.fecha_registro.strftime('%d/%m/%Y')
            peso = f"{registro.peso_promedio:.2f} kg"
            responsable = registro.responsable or 'No especificado'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_peso[0] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths_peso[1] - 2)) + 1)
            n_lines_resp = max(1, int(pdf.get_string_width(responsable) / (col_widths_peso[2] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_peso, n_lines_resp)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("4. REGISTROS DE PESO PROMEDIO (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
                pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Fecha
            pdf.multi_cell(col_widths_peso[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths_peso[0]
            pdf.set_xy(x_new, y_start)
            
            # Peso - destacar si es peso máximo o mínimo
            if len(peso_promedio) > 1:
                pesos = [r.peso_promedio for r in peso_promedio]
                if registro.peso_promedio == max(pesos):
                    pdf.set_text_color(0, 128, 0)  # Verde para máximo
                elif registro.peso_promedio == min(pesos):
                    pdf.set_text_color(200, 0, 0)  # Rojo para mínimo
            pdf.multi_cell(col_widths_peso[1], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            x_new += col_widths_peso[1]
            pdf.set_xy(x_new, y_start)
            
            # Responsable
            pdf.multi_cell(col_widths_peso[2], row_height / n_lines_resp, responsable, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de peso promedio.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE MORTALIDAD
    pdf.crear_seccion("5. REGISTROS DE MORTALIDAD")
    
    # Obtener datos de mortalidad
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).order_by(Mortalidad.fecha).all()
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)
    
    # Mostrar resumen de mortalidad
    pdf.set_font("Arial", "B", 10)
    pdf.cell(60, 8, "Total de decesos:", 0, 0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(30, 8, f"{total_decesos}", 0, 1)
    pdf.set_font("Arial", "B", 10)
    
    # Destacar porcentaje de mortalidad según nivel
    pdf.cell(60, 8, "Porcentaje de mortalidad:", 0, 0)
    pdf.set_font("Arial", "B", 10)
    if porcentaje_mortalidad > 5:
        pdf.set_text_color(200, 0, 0)  # Rojo para alta mortalidad
    elif porcentaje_mortalidad > 2:
        pdf.set_text_color(200, 100, 0)  # Naranja para mortalidad media
    else:
        pdf.set_text_color(0, 128, 0)  # Verde para baja mortalidad
    pdf.cell(30, 8, f"{porcentaje_mortalidad:.2f}%", 0, 1)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
    
    pdf.ln(5)
    
    # Definir anchos de columna
    col_widths_mort = [30, 30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30 - 30]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_mort[0], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths_mort[1], 8, "Decesos", 1, 0, "C", True)
    pdf.cell(col_widths_mort[2], 8, "Peso Promedio", 1, 0, "C", True)
    pdf.cell(col_widths_mort[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if mortalidad:
        # Mostrar cada registro con colores alternados
        for idx, registro in enumerate(mortalidad):
            # Datos del registro
            fecha = registro.fecha.strftime('%d/%m/%Y') if hasattr(registro.fecha, 'strftime') else str(registro.fecha)
            decesos = str(registro.numero_decesos)
            peso = str(registro.peso_promedio or 'N/A') + " kg"
            obs = registro.observaciones or 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_mort[0] - 2)) + 1)
            n_lines_decesos = max(1, int(pdf.get_string_width(decesos) / (col_widths_mort[1] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths_mort[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths_mort[3] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_decesos, n_lines_peso, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("5. REGISTROS DE MORTALIDAD (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_mort[0], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths_mort[1], 8, "Decesos", 1, 0, "C", True)
                pdf.cell(col_widths_mort[2], 8, "Peso Promedio", 1, 0, "C", True)
                pdf.cell(col_widths_mort[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Fecha
            pdf.multi_cell(col_widths_mort[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths_mort[0]
            pdf.set_xy(x_new, y_start)
            
            # Decesos
            pdf.multi_cell(col_widths_mort[1], row_height / n_lines_decesos, decesos, border=1, align='C', fill=fill)
            x_new += col_widths_mort[1]
            pdf.set_xy(x_new, y_start)
            
            # Peso Promedio
            pdf.multi_cell(col_widths_mort[2], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            x_new += col_widths_mort[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths_mort[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de mortalidad.", 1, 1, "C", fill=True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla

    # SECCIÓN DE ENFERMEDADES
    pdf.crear_seccion("6. REGISTROS DE ENFERMEDADES")
    
    # Obtener datos de enfermedades
    enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).order_by(Enfermedades.fecha).all()
    
    # Definir anchos de columna
    col_widths_enf = [35, 45, 60, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 45 - 60]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
    pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
    pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
    pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if enfermedades:
        # Mostrar cada registro con colores alternados
        for idx, enf in enumerate(enfermedades):
            # Datos del registro
            enfermedad = enf.enfermedad
            sintomas = enf.sintomas
            acciones = enf.acciones_correctivas or 'No registradas'
            fecha = enf.fecha.strftime('%d/%m/%Y') if hasattr(enf.fecha, 'strftime') else str(enf.fecha)
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_enfermedad = max(1, int(pdf.get_string_width(enfermedad) / (col_widths_enf[0] - 2)) + 1)
            n_lines_sintomas = max(1, int(pdf.get_string_width(sintomas) / (col_widths_enf[1] - 2)) + 1)
            n_lines_acciones = max(1, int(pdf.get_string_width(acciones) / (col_widths_enf[2] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_enf[3] - 2)) + 1)
            max_lines = max(n_lines_enfermedad, n_lines_sintomas, n_lines_acciones, n_lines_fecha)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("6. REGISTROS DE ENFERMEDADES (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
                pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
                pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
                pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Nombre de la enfermedad (destacado si es grave)
            enfermedades_graves = ["influenza aviar", "newcastle", "bronquitis infecciosa", "salmonella"]
            if any(grave in enfermedad.lower() for grave in enfermedades_graves):
                pdf.set_text_color(200, 0, 0)  # Rojo para enfermedades graves
            
            pdf.multi_cell(col_widths_enf[0], row_height / n_lines_enfermedad, enfermedad, border=1, align='L', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            
            x_new = x_start + col_widths_enf[0]
            pdf.set_xy(x_new, y_start)
            
            # Síntomas
            pdf.multi_cell(col_widths_enf[1], row_height / n_lines_sintomas, sintomas, border=1, align='L', fill=fill)
            x_new += col_widths_enf[1]
            pdf.set_xy(x_new, y_start)
            
            # Acciones correctivas
            pdf.multi_cell(col_widths_enf[2], row_height / n_lines_acciones, acciones, border=1, align='L', fill=fill)
            x_new += col_widths_enf[2]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths_enf[3], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de enfermedades.", 1, 1, "C", fill=True)

    # Si hay espacio, añadir un resumen
    if pdf.get_y() + 50 < pdf.h - pdf.b_margin:
        pdf.ln(10)
        pdf.crear_seccion("RESUMEN GENERAL")
        
        # Cuadro de resumen
        resumen_y = pdf.get_y() + 5
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 60, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        
        # Usar color_primario en lugar de color_titulo
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Estado del Lote: {lote.nombre}", 0, 1)
        
        # Estadísticas en columnas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de medicaciones: {len(medicaciones)}", 0, 0)
        pdf.cell(80, 8, f"- Registros de alimentación: {len(alimentaciones)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Registros de suministros: {len(suministros)}", 0, 0)
        pdf.cell(80, 8, f"- Registros de peso: {len(peso_promedio)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Registros de mortalidad: {len(mortalidad)}", 0, 0)
        pdf.cell(80, 8, f"- Enfermedades registradas: {len(enfermedades)}", 0, 1)
        
        # Estado actual
        pdf.set_x(40)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(50, 8, "Estado actual:", 0, 0)
        
        # Determinar estado basado en mortalidad y enfermedades
        if porcentaje_mortalidad > 5 or len(enfermedades) > 2:
            estado = "Requiere atención urgente"
            pdf.set_text_color(200, 0, 0)
        elif porcentaje_mortalidad > 2 or len(enfermedades) > 0:
            estado = "Requiere seguimiento"
            pdf.set_text_color(200, 100, 0)
        else:
            estado = "En buen estado"
            pdf.set_text_color(0, 128, 0)
        
        pdf.cell(0, 8, estado, 0, 1)
        
        # Restaurar color
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        # Fecha de generación
        pdf.set_x(40)
        pdf.set_font("Arial", "I", 8)
        pdf.cell(0, 10, f"Reporte generado por {current_user.nombre_usuario} el {datetime.now().strftime('%d/%m/%Y')} a las {datetime.now().strftime('%H:%M')}", 0, 1)
    else:
        # Si no hay espacio, añadir una página nueva para el resumen
        pdf.add_page()
        pdf.crear_seccion("RESUMEN GENERAL")
        
        # Cuadro de resumen
        resumen_y = pdf.get_y() + 5
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 60, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        # Usar color_primario en lugar de color_titulo
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Estado del Lote: {lote.nombre}", 0, 1)
        
        # Estadísticas en columnas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de medicaciones: {len(medicaciones)}", 0, 0)
        pdf.cell(80, 8, f"- Registros de alimentación: {len(alimentaciones)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Registros de suministros: {len(suministros)}", 0, 0)
        pdf.cell(80, 8, f"- Registros de peso: {len(peso_promedio)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Registros de mortalidad: {len(mortalidad)}", 0, 0)
        pdf.cell(80, 8, f"- Enfermedades registradas: {len(enfermedades)}", 0, 1)
        
        # Estado actual
        pdf.set_x(40)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(50, 8, "Estado actual:", 0, 0)
        
        # Determinar estado basado en mortalidad y enfermedades
        if porcentaje_mortalidad > 5 or len(enfermedades) > 2:
            estado = "Requiere atención urgente"
            pdf.set_text_color(200, 0, 0)
        elif porcentaje_mortalidad > 2 or len(enfermedades) > 0:
            estado = "Requiere seguimiento"
            pdf.set_text_color(200, 100, 0)
        else:
            estado = "En buen estado"
            pdf.set_text_color(0, 128, 0)
        
        pdf.cell(0, 8, estado, 0, 1)
        
        # Restaurar color
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        # Fecha de generación
        pdf.set_x(40)
        pdf.set_font("Arial", "I", 8)
        pdf.cell(0, 10, f"Reporte generado por {current_user.nombre_usuario} el {datetime.now().strftime('%d/%m/%Y')} a las {datetime.now().strftime('%H:%M')}", 0, 1)

    # Generar el PDF y enviarlo como respuesta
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
    """
    Genera un reporte en PDF de gestión del lote específico, enfocado en 
    métricas clave como mortalidad, peso promedio y enfermedades.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    # Obtener datos del lote
    lote = Lote.query.get_or_404(lote_id)
    
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase(f"Reporte de Gestión - Lote: {lote.nombre}")
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información del lote - formato mejorado
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 50, 'F')
    
    # Datos principales del lote
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.cell(50, 8, "Información del Lote", 0, 1)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    # Mostrar datos en dos columnas
    col1_x = 30
    col2_x = pdf.w / 2 + 10
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Nombre del Lote:", 0, 0)
    pdf.cell(50, 8, lote.nombre, 0, 1)
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Código:", 0, 0)
    pdf.cell(50, 8, lote.codigo, 0, 1)
    
    pdf.set_xy(col1_x, pdf.get_y())
    pdf.cell(40, 8, "Fecha de Ingreso:", 0, 0)
    pdf.cell(50, 8, lote.fecha_ingreso.strftime('%d/%m/%Y'), 0, 1)
    
    # Información adicional en la columna derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Datos de Gestión:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(50, 8, f"Cantidad de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Calcular el porcentaje de mortalidad
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote.id)
    
    # Determinar el estado del lote basado en el porcentaje de mortalidad
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, "Porcentaje de mortalidad:", 0, 0)
    pdf.set_font("Arial", "B", 11)
    
    # Colorear el porcentaje según su valor
    if porcentaje_mortalidad > 5:
        pdf.set_text_color(200, 0, 0)  # Rojo para alta mortalidad
    elif porcentaje_mortalidad > 3:
        pdf.set_text_color(200, 100, 0)  # Naranja para mortalidad media
    else:
        pdf.set_text_color(0, 128, 0)  # Verde para baja mortalidad
    
    pdf.cell(0, 8, f"{porcentaje_mortalidad:.2f}%", 0, 1)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
    
    pdf.ln(10)  # Espacio después del recuadro informativo
    
    # SECCIÓN DE MORTALIDAD
    pdf.crear_seccion("REGISTROS DE MORTALIDAD")
    
    # Obtener registros de mortalidad
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).order_by(Mortalidad.fecha).all()
    
    # Definir anchos de columna
    col_widths_mort = [30, 30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30 - 30]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_mort[0], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths_mort[1], 8, "Decesos", 1, 0, "C", True)
    pdf.cell(col_widths_mort[2], 8, "Peso Promedio", 1, 0, "C", True)
    pdf.cell(col_widths_mort[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)
    
    if mortalidad:
        # Variables para el análisis
        total_decesos = 0
        fechas = []
        decesos_por_fecha = []
        
        # Mostrar cada registro con colores alternados
        for idx, registro in enumerate(mortalidad):
            # Acumular datos para el análisis
            total_decesos += registro.numero_decesos
            fechas.append(registro.fecha.strftime('%d/%m/%Y') if hasattr(registro.fecha, 'strftime') else str(registro.fecha))
            decesos_por_fecha.append(registro.numero_decesos)
            
            # Datos del registro
            fecha = registro.fecha.strftime('%d/%m/%Y') if hasattr(registro.fecha, 'strftime') else str(registro.fecha)
            decesos = str(registro.numero_decesos)
            peso = str(registro.peso_promedio or 'N/A') + " kg"
            obs = registro.observaciones or 'No hay observaciones'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_mort[0] - 2)) + 1)
            n_lines_decesos = max(1, int(pdf.get_string_width(decesos) / (col_widths_mort[1] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths_mort[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths_mort[3] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_decesos, n_lines_peso, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("REGISTROS DE MORTALIDAD (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_mort[0], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths_mort[1], 8, "Decesos", 1, 0, "C", True)
                pdf.cell(col_widths_mort[2], 8, "Peso Promedio", 1, 0, "C", True)
                pdf.cell(col_widths_mort[3], 8, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Fecha
            pdf.multi_cell(col_widths_mort[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths_mort[0]
            pdf.set_xy(x_new, y_start)
            
            # Decesos (destacar si es un pico)
            if len(decesos_por_fecha) > 1 and registro.numero_decesos == max(decesos_por_fecha):
                pdf.set_text_color(200, 0, 0)  # Rojo para pico de mortalidad
            pdf.multi_cell(col_widths_mort[1], row_height / n_lines_decesos, decesos, border=1, align='C', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            x_new += col_widths_mort[1]
            pdf.set_xy(x_new, y_start)
            
            # Peso Promedio
            pdf.multi_cell(col_widths_mort[2], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            x_new += col_widths_mort[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths_mort[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Añadir resumen de mortalidad
        pdf.ln(10)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(0, 8, "Resumen de Mortalidad", 0, 1, 'C')
        
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.cell(60, 8, "Total de decesos registrados:", 0, 0)
        pdf.cell(30, 8, f"{total_decesos}", 0, 1)
        
        pdf.cell(60, 8, "Porcentaje de mortalidad:", 0, 0)
        pdf.set_font("Arial", "B", 10)
        
        # Colorear el porcentaje según su valor
        if porcentaje_mortalidad > 5:
            pdf.set_text_color(200, 0, 0)  # Rojo para alta mortalidad
            estado = "ALTA - Requiere atención urgente"
        elif porcentaje_mortalidad > 3:
            pdf.set_text_color(200, 100, 0)  # Naranja para mortalidad media
            estado = "MEDIA - Requiere seguimiento"
        else:
            pdf.set_text_color(0, 128, 0)  # Verde para baja mortalidad
            estado = "BAJA - Dentro de parámetros normales"
        
        pdf.cell(30, 8, f"{porcentaje_mortalidad:.2f}%", 0, 0)
        pdf.cell(10, 8, "-", 0, 0)
        pdf.cell(0, 8, estado, 0, 1)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de mortalidad.", 1, 1, "C", fill=True)
        
        pdf.set_font("Arial", "I", 10)
        pdf.ln(5)
        pdf.multi_cell(0, 6, "No se han registrado decesos en este lote hasta el momento. Es importante mantener actualizado el registro de mortalidad para un seguimiento adecuado de la salud de las aves.", 0, 'L')
    
    pdf.ln(10)  # Espacio adicional después de la sección
    
    # SECCIÓN DE PESO PROMEDIO
    pdf.crear_seccion("REGISTROS DE PESO PROMEDIO")
    
    # Obtener registros de peso promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).order_by(PesoPromedio.fecha_registro).all()
    
    # Definir anchos de columna
    col_widths_peso = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
    pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)
    
    if peso_promedio:
        # Variables para el análisis
        pesos = []
        fechas_peso = []
        
        # Mostrar cada registro con colores alternados
        for idx, registro in enumerate(peso_promedio):
            # Acumular datos para el análisis
            pesos.append(registro.peso_promedio)
            fechas_peso.append(registro.fecha_registro.strftime('%d/%m/%Y'))
            
            # Datos del registro
            fecha = registro.fecha_registro.strftime('%d/%m/%Y')
            peso = f"{registro.peso_promedio:.2f} kg"
            responsable = registro.responsable or 'No especificado'
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_peso[0] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths_peso[1] - 2)) + 1)
            n_lines_resp = max(1, int(pdf.get_string_width(responsable) / (col_widths_peso[2] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_peso, n_lines_resp)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("REGISTROS DE PESO PROMEDIO (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
                pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Fecha
            pdf.multi_cell(col_widths_peso[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths_peso[0]
            pdf.set_xy(x_new, y_start)
            
            # Peso - destacar si es peso máximo o mínimo
            if len(pesos) > 1:
                if registro.peso_promedio == max(pesos):
                    pdf.set_text_color(0, 128, 0)  # Verde para máximo
                elif registro.peso_promedio == min(pesos):
                    pdf.set_text_color(200, 0, 0)  # Rojo para mínimo
            pdf.multi_cell(col_widths_peso[1], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            x_new += col_widths_peso[1]
            pdf.set_xy(x_new, y_start)
            
            # Responsable
            pdf.multi_cell(col_widths_peso[2], row_height / n_lines_resp, responsable, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Añadir resumen de peso promedio
        if len(pesos) > 0:
            pdf.ln(10)
            pdf.set_font("Arial", "B", 11)
            pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.cell(0, 8, "Análisis de Peso Promedio", 0, 1, 'C')
            
            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            
            peso_promedio_global = sum(pesos) / len(pesos)
            pdf.cell(60, 8, "Peso promedio global:", 0, 0)
            pdf.cell(30, 8, f"{peso_promedio_global:.2f} kg", 0, 1)
            
            peso_maximo = max(pesos)
            pdf.cell(60, 8, "Peso máximo registrado:", 0, 0)
            pdf.cell(30, 8, f"{peso_maximo:.2f} kg", 0, 1)
            
            peso_minimo = min(pesos)
            pdf.cell(60, 8, "Peso mínimo registrado:", 0, 0)
            pdf.cell(30, 8, f"{peso_minimo:.2f} kg", 0, 1)
            
            if len(pesos) > 1:
                diferencia = pesos[-1] - pesos[0]
                porcentaje_cambio = (diferencia / pesos[0] * 100) if pesos[0] > 0 else 0
                
                pdf.cell(60, 8, "Cambio de peso:", 0, 0)
                pdf.set_font("Arial", "B", 10)
                
                if diferencia > 0:
                    pdf.set_text_color(0, 128, 0)  # Verde para aumento
                    pdf.cell(0, 8, f"+{diferencia:.2f} kg (+{porcentaje_cambio:.1f}%)", 0, 1)
                elif diferencia < 0:
                    pdf.set_text_color(200, 0, 0)  # Rojo para disminución
                    pdf.cell(0, 8, f"{diferencia:.2f} kg ({porcentaje_cambio:.1f}%)", 0, 1)
                else:
                    pdf.cell(0, 8, "Sin cambios", 0, 1)
                
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de peso promedio.", 1, 1, "C", fill=True)
        
        pdf.set_font("Arial", "I", 10)
        pdf.ln(5)
        pdf.multi_cell(0, 6, "No se han registrado pesos promedio para este lote. El seguimiento del peso es fundamental para evaluar el desarrollo de las aves y detectar posibles problemas de salud o alimentación.", 0, 'L')
    
    pdf.ln(10)  # Espacio adicional después de la sección
    
    # SECCIÓN DE ENFERMEDADES
    pdf.crear_seccion("REGISTROS DE ENFERMEDADES")
    
    # Obtener registros de enfermedades
    enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).order_by(Enfermedades.fecha).all()
    
    # Definir anchos de columna
    col_widths_enf = [35, 45, 60, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 45 - 60]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
    pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
    pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
    pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)
    
    if enfermedades:
        # Variables para el análisis
        enf_types = {}
        
        # Mostrar cada registro con colores alternados
        for idx, enf in enumerate(enfermedades):
            # Acumular datos para el análisis
            if enf.enfermedad in enf_types:
                enf_types[enf.enfermedad] += 1
            else:
                enf_types[enf.enfermedad] = 1
            
            # Datos del registro
            enfermedad = enf.enfermedad
            sintomas = enf.sintomas
            acciones = enf.acciones_correctivas or 'No registradas'
            fecha = enf.fecha.strftime('%d/%m/%Y') if hasattr(enf.fecha, 'strftime') else str(enf.fecha)
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_enfermedad = max(1, int(pdf.get_string_width(enfermedad) / (col_widths_enf[0] - 2)) + 1)
            n_lines_sintomas = max(1, int(pdf.get_string_width(sintomas) / (col_widths_enf[1] - 2)) + 1)
            n_lines_acciones = max(1, int(pdf.get_string_width(acciones) / (col_widths_enf[2] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths_enf[3] - 2)) + 1)
            max_lines = max(n_lines_enfermedad, n_lines_sintomas, n_lines_acciones, n_lines_fecha)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("REGISTROS DE ENFERMEDADES (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
                pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
                pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
                pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
            
            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Nombre de la enfermedad (destacado si es grave)
            enfermedades_graves = ["influenza aviar", "newcastle", "bronquitis infecciosa", "salmonella"]
            if any(grave in enfermedad.lower() for grave in enfermedades_graves):
                pdf.set_text_color(200, 0, 0)  # Rojo para enfermedades graves
            
            pdf.multi_cell(col_widths_enf[0], row_height / n_lines_enfermedad, enfermedad, border=1, align='L', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            
            x_new = x_start + col_widths_enf[0]
            pdf.set_xy(x_new, y_start)
            
            # Síntomas
            pdf.multi_cell(col_widths_enf[1], row_height / n_lines_sintomas, sintomas, border=1, align='L', fill=fill)
            x_new += col_widths_enf[1]
            pdf.set_xy(x_new, y_start)
            
            # Acciones correctivas
            pdf.multi_cell(col_widths_enf[2], row_height / n_lines_acciones, acciones, border=1, align='L', fill=fill)
            x_new += col_widths_enf[2]
            pdf.set_xy(x_new, y_start)
            
            # Fecha
            pdf.multi_cell(col_widths_enf[3], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Añadir resumen de enfermedades
        pdf.ln(10)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(0, 8, "Resumen de Enfermedades", 0, 1, 'C')
        
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        # Mostrar estadísticas de enfermedades
        pdf.cell(60, 8, "Total de registros:", 0, 0)
        pdf.cell(30, 8, f"{len(enfermedades)}", 0, 1)
        
        pdf.cell(60, 8, "Tipos de enfermedades:", 0, 0)
        pdf.cell(30, 8, f"{len(enf_types)}", 0, 1)
        
        # Verificar si hay enfermedades graves
        enfermedades_graves = ["influenza aviar", "newcastle", "bronquitis infecciosa", "salmonella"]
        tiene_graves = any(any(grave in enf.lower() for grave in enfermedades_graves) for enf in enf_types.keys())
        
        if tiene_graves:
            pdf.set_text_color(200, 0, 0)
            pdf.set_font("Arial", "B", 10)
            pdf.cell(0, 8, "¡ATENCIÓN! Se han detectado enfermedades de alto riesgo", 0, 1)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            pdf.set_font("Arial", "", 10)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de enfermedades.", 1, 1, "C", fill=True)
        
        pdf.set_font("Arial", "I", 10)
        pdf.ln(5)
        pdf.multi_cell(0, 6, "No se han registrado enfermedades en este lote hasta el momento. Esto puede indicar un buen estado sanitario del lote, pero se recomienda mantener una vigilancia constante para detectar cualquier problema de salud a tiempo.", 0, 'L')
    
    # SECCIÓN DE CONCLUSIONES Y ESTADO GENERAL
    # Si hay espacio, añadir conclusiones y estado general, sino añadir una nueva página
    if pdf.get_y() + 60 > pdf.h - 20:
        pdf.add_page()
    else:
        pdf.ln(15)
    
    pdf.crear_seccion("CONCLUSIONES Y ESTADO GENERAL")
    
    # Cuadro para conclusiones
    resumen_y = pdf.get_y() + 5
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, resumen_y, pdf.w - 40, 50, 'F')
    
    # Título del resumen
    pdf.set_xy(30, resumen_y + 5)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.cell(pdf.w - 60, 8, f"Estado General del Lote: {lote.nombre}", 0, 1)
    
    # Establecer estado general basado en mortalidad y enfermedades
    pdf.set_xy(30, resumen_y + 18)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(40, 8, "Estado actual:", 0, 0)
    
    # Determinar estado
    if porcentaje_mortalidad > 5 or tiene_graves:
        estado = "CRÍTICO - Requiere atención urgente"
        pdf.set_text_color(200, 0, 0)
    elif porcentaje_mortalidad > 3 or len(enfermedades) > 0:
        estado = "ALERTA - Requiere seguimiento cercano"
        pdf.set_text_color(200, 100, 0)
    else:
        estado = "SALUDABLE - En buen estado general"
        pdf.set_text_color(0, 128, 0)
    
    pdf.cell(0, 8, estado, 0, 1)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    # Añadir recomendaciones basadas en el estado
    pdf.set_xy(30, resumen_y + 28)
    pdf.set_font("Arial", "", 10)
    
    if porcentaje_mortalidad > 5 or tiene_graves:
        recomendacion = "Se recomienda aplicar medidas correctivas urgentes y consultar con el veterinario."
    elif porcentaje_mortalidad > 3 or len(enfermedades) > 0:
        recomendacion = "Se recomienda mantener un seguimiento riguroso y aplicar las medidas preventivas indicadas."
    else:
        recomendacion = "Se recomienda mantener las buenas prácticas actuales y continuar con el monitoreo preventivo."
    
    pdf.cell(0, 8, recomendacion, 0, 1)
    
    # Fecha de generación del reporte
    pdf.set_xy(30, resumen_y + 38)
    pdf.set_font("Arial", "I", 8)
    pdf.cell(0, 8, f"Reporte generado por {current_user.nombre_usuario} el {datetime.now().strftime('%d/%m/%Y')} a las {datetime.now().strftime('%H:%M')}", 0, 1)

    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_gestion_lote_{lote_id}.pdf'
    return response