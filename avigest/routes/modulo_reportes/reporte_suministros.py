"""
Módulo de generación de reportes de suministros en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los suministros asignados a un lote específico. Utiliza Flask
para manejar las rutas y FPDF para la generación de los documentos PDF.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario
from datetime import datetime

class PDFReporteBase(FPDF):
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
        
        # Título del reporte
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
    suministros = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'suministros').order_by(Asignaciones.fecha_asignacion).all()

    # Capturar fecha y hora de generación una sola vez
    fecha_hora_str = datetime.now().strftime('%d/%m/%Y %H:%M')
    fecha_generacion_str = datetime.now().strftime('%d/%m/%Y')

    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase(f"Reporte de Suministros - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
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
    
    # Información de aves y suministros en la columna derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Datos del Lote:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(50, 8, f"Cantidad de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Número de registros de suministros
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Suministros asignados: {len(suministros)}", 0, 1)
    
    pdf.ln(10)  # Espacio después del recuadro informativo
    
    # Sección de suministros asignados
    pdf.crear_seccion("SUMINISTROS ASIGNADOS")
    
    # Definir anchos de columna
    col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha Asignación", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    # Variables para análisis
    suministros_tipos = {}
    cantidad_total = 0

    if suministros:
        # Mostrar cada suministro
        for idx, suministro in enumerate(suministros):
            # Datos del suministro
            producto = suministro.inventario.nombre
            fecha = suministro.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{suministro.cantidad_asignada} {suministro.inventario.unidad}"
            obs = suministro.observaciones if suministro.observaciones else 'No hay observaciones'
            
            # Actualizar contador para el resumen
            if producto in suministros_tipos:
                suministros_tipos[producto] += suministro.cantidad_asignada
            else:
                suministros_tipos[producto] = suministro.cantidad_asignada
                
            cantidad_total += suministro.cantidad_asignada
            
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
                pdf.cell(col_widths[1], 8, "Fecha Asignación", 1, 0, "C", True)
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
            
            # Fecha de asignación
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
        
        # SECCIÓN DE RESUMEN ESTADÍSTICO
        # Si hay menos de 80 puntos de espacio, añadir nueva página
        if pdf.h - pdf.get_y() < 80:
            pdf.add_page()
        
        # Sección de resumen
        pdf.ln(10)
        pdf.crear_seccion("RESUMEN DE SUMINISTROS")
        pdf.ln(5)
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 30, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Total de asignaciones: {len(suministros)}", 0, 1)
        
        pdf.set_xy(40, resumen_y + 15)
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        pdf.cell(pdf.w - 80, 8, f"Tipos diferentes de suministros: {len(suministros_tipos)}", 0, 1)
        
        # Actualizar posición para la tabla de tipos de suministros
        pdf.set_y(resumen_y + 40)
        
        # Distribución por tipo de suministro
        if suministros_tipos:
            pdf.set_font("Arial", "B", 11)
            pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.cell(0, 8, "Distribución por Tipo de Suministro", 0, 1, 'C')
            pdf.ln(5)
            
            # Encabezados de tabla
            pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Arial", "B", 10)
            
            # Definir anchos para la tabla resumida
            resumen_col_widths = [100, 60]
            
            pdf.cell(resumen_col_widths[0], 8, "Producto", 1, 0, "C", True)
            pdf.cell(resumen_col_widths[1], 8, "Cantidad Total", 1, 1, "C", True)
            
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            pdf.set_font("Arial", "", 9)
            
            # Fila alternada para la tabla de resumen
            idx = 0
            
            # Suministros ordenados por cantidad (de mayor a menor)
            sorted_suministros = sorted(suministros_tipos.items(), key=lambda x: x[1], reverse=True)
            
            for producto, cantidad in sorted_suministros:
                # Alternar colores de fila
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
                
                # Verificar si necesitamos una nueva página
                if pdf.get_y() + 7 > pdf.h - 40:
                    pdf.add_page()
                    
                    # Repetir encabezados
                    pdf.crear_seccion("DISTRIBUCIÓN POR TIPO DE SUMINISTRO (CONTINUACIÓN)")
                    pdf.ln(5)
                    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(resumen_col_widths[0], 8, "Producto", 1, 0, "C", True)
                    pdf.cell(resumen_col_widths[1], 8, "Cantidad Total", 1, 1, "C", True)
                    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila
                    if idx % 2 == 0:
                        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Obtener la unidad del primer suministro de este tipo (podría mejorarse para manejar diferentes unidades)
                unidad = ""
                for sum_item in suministros:
                    if sum_item.inventario.nombre == producto:
                        unidad = sum_item.inventario.unidad
                        break
                
                # Mostrar datos
                pdf.cell(resumen_col_widths[0], 7, producto, 1, 0, "L", True)
                pdf.cell(resumen_col_widths[1], 7, f"{cantidad} {unidad}", 1, 1, "R", True)
                
                idx += 1
            
            # Nota sobre uso de suministros
            pdf.ln(10)
            pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
            pdf.rect(20, pdf.get_y(), pdf.w - 40, 30, 'F')
            
            pdf.set_xy(30, pdf.get_y() + 5)
            pdf.set_font("Arial", "B", 10)
            pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.cell(0, 8, "Nota sobre uso de suministros:", 0, 1)
            
            pdf.set_x(30)
            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            pdf.multi_cell(pdf.w - 60, 8, "Los suministros son elementos clave para garantizar condiciones óptimas en la crianza avícola. El uso y distribución adecuada de estos recursos impacta directamente en la productividad y salud de las aves.", 0)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de suministros para este lote.", 1, 1, "C", fill=True)
        
        # Añadir una nota informativa
        pdf.ln(10)
        pdf.set_font("Arial", "I", 10)
        pdf.multi_cell(0, 6, "Este lote no tiene registros de asignación de suministros en el sistema. Los suministros son importantes para el mantenimiento adecuado de las instalaciones y el bienestar de las aves.", 0, 'L')
        
        # Añadir recomendaciones
        pdf.ln(10)
        pdf.crear_seccion("RECOMENDACIONES")
        pdf.ln(5)
        
        recomendaciones = [
            "Registrar la asignación de suministros para mantener un control adecuado del inventario.",
            "Verificar regularmente el estado de los suministros para garantizar su correcto funcionamiento.",
            "Planificar la reposición de suministros con anticipación para evitar desabastecimiento.",
            "Documentar cualquier incidencia relacionada con el uso de los suministros."
        ]
        
        for rec in recomendaciones:
            pdf.cell(10, 7, "-", 0, 0)  # Usar guion en lugar de viñeta unicode
            pdf.multi_cell(0, 7, rec, 0)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_suministros_lote_{lote_id}.pdf'
    return response