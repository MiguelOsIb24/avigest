"""
Módulo de generación de reportes de mortalidad en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los registros de mortalidad de los lotes.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Mortalidad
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

    def crear_seccion(self, titulo, altura=10):
        """Crea una sección con título destacado"""
        # Verificar si hay espacio suficiente para la sección
        if self.get_y() + altura + 15 > self.h - 20:
            self.add_page()
            
        self.set_font('Arial', 'B', 12)
        self.set_text_color(*self.color_primario)
        
        # Rectángulo para el título
        self.set_fill_color(*self.color_terciario)
        self.rect(self.l_margin, self.get_y(), self.w - self.l_margin - self.r_margin, altura, 'F')
        self.set_xy(self.l_margin + 2, self.get_y() + 2)
        self.cell(0, altura - 4, titulo, 0, 1, "L")
        self.ln(2)
        
        # Restaurar color del texto
        self.set_text_color(*self.color_texto)


def calcular_porcentaje_mortalidad(lote_id):
    """
    Calcular el porcentaje de mortalidad para un lote específico.
    
    Parámetros:
        lote_id (int): ID del lote para calcular la mortalidad.
    
    Retorna:
        float: Porcentaje de mortalidad.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = (total_decesos / lote.cantidad_aves) * 100 if lote.cantidad_aves > 0 else 0
    return porcentaje_mortalidad


reporte_mortalidad_bp = Blueprint('reporte_mortalidad', __name__, url_prefix='/reportes/mortalidad')

@reporte_mortalidad_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_mortalidad(lote_id):
    """
    Generar un reporte en PDF de la mortalidad para un lote específico usando FPDF.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    lote = Lote.query.get_or_404(lote_id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).order_by(Mortalidad.fecha).all()

    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)

    # Crear el PDF
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado(f"Reporte de Mortalidad - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información del lote con formato mejorado
    pdf.set_fill_color(*pdf.color_terciario)
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 50, 'F')
    
    # Datos principales del lote
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.cell(50, 8, "Información del Lote", 0, 1)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(*pdf.color_texto)
    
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
    
    # Información de mortalidad destacada a la derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Resumen de Mortalidad:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(*pdf.color_texto)
    pdf.cell(50, 8, f"Cantidad Total de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Total de Decesos: {total_decesos:,}".replace(',', '.'), 0, 1)
    
    # Destacar el porcentaje de mortalidad con color según nivel
    pdf.set_xy(col2_x, pdf.get_y())
    if porcentaje_mortalidad > 5:
        pdf.set_text_color(200, 0, 0)  # Rojo para alta mortalidad
    elif porcentaje_mortalidad > 2:
        pdf.set_text_color(200, 100, 0)  # Naranja para mortalidad media
    pdf.cell(60, 8, f"Porcentaje de Mortalidad: {porcentaje_mortalidad:.2f}%", 0, 1)
    pdf.set_text_color(*pdf.color_texto)  # Restaurar color
    
    pdf.ln(10)  # Espacio después del recuadro informativo

    # Sección de registros de mortalidad
    pdf.crear_seccion("Registros de Mortalidad")
    
    # Encabezados de tabla
    pdf.set_fill_color(*pdf.color_primario)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    col_widths = [30, 30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30 - 30]
    
    pdf.cell(col_widths[0], 7, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[1], 7, "Decesos", 1, 0, "C", True)
    pdf.cell(col_widths[2], 7, "Peso Promedio", 1, 0, "C", True)
    pdf.cell(col_widths[3], 7, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(*pdf.color_texto)
    pdf.set_font("Arial", "", 9)

    if mortalidad:
        for idx, registro in enumerate(mortalidad):
            # Alternar colores de fila para mejor legibilidad
            if idx % 2 == 0:
                pdf.set_fill_color(*pdf.color_terciario)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Formatear datos para la tabla
            fecha = registro.fecha.strftime('%d/%m/%Y') if hasattr(registro.fecha, 'strftime') else str(registro.fecha)
            decesos = str(registro.numero_decesos)
            peso = str(registro.peso_promedio or 'N/A') + " kg"
            obs = registro.observaciones or 'No hay observaciones'

            # Calcular altura necesaria para la fila
            line_height = 7
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
            n_lines_decesos = max(1, int(pdf.get_string_width(decesos) / (col_widths[1] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_decesos, n_lines_peso, n_lines_obs)
            row_height = line_height * max_lines

            # Verificar si necesitamos nueva página
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                # Repetir encabezados
                pdf.crear_seccion("Registros de Mortalidad (Continuación)")
                pdf.set_fill_color(*pdf.color_primario)
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 7, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[1], 7, "Decesos", 1, 0, "C", True)
                pdf.cell(col_widths[2], 7, "Peso Promedio", 1, 0, "C", True)
                pdf.cell(col_widths[3], 7, "Observaciones", 1, 1, "C", True)
                pdf.set_text_color(*pdf.color_texto)
                pdf.set_font("Arial", "", 9)
                
                # Restaurar color de fila alternado
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                else:
                    pdf.set_fill_color(255, 255, 255)

            # Dibujar celdas
            x_start = pdf.get_x()
            y_start = pdf.get_y()
            
            # Fecha
            pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Decesos - destacar en rojo si el número es alto para ese día (ejemplo: más de 10)
            if int(decesos) > 10:
                pdf.set_text_color(200, 0, 0)  # Rojo para mortalidad alta
            pdf.multi_cell(col_widths[1], row_height / n_lines_decesos, decesos, border=1, align='C', fill=fill)
            pdf.set_text_color(*pdf.color_texto)  # Restaurar color
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Peso promedio
            pdf.multi_cell(col_widths[2], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            
            # Avanzar al siguiente renglón
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Agregar análisis estadístico adicional
        pdf.ln(10)
        pdf.crear_seccion("Análisis Estadístico de Mortalidad")
        pdf.ln(2)
        
        # Calcular estadísticas adicionales
        dias_total = (mortalidad[-1].fecha - mortalidad[0].fecha).days + 1 if len(mortalidad) > 1 else 1
        mortalidad_diaria_promedio = total_decesos / dias_total if dias_total > 0 else total_decesos
        dia_mayor_mortalidad = max(mortalidad, key=lambda x: x.numero_decesos) if mortalidad else None
        
        # Mostrar estadísticas en formato de tabla sencilla
        pdf.set_font("Arial", "B", 10)
        pdf.cell(80, 8, "Estadística", 1, 0, "C", True)
        pdf.cell(0, 8, "Valor", 1, 1, "C", True)
        pdf.set_font("Arial", "", 10)
        
        # Alternar colores para mejor legibilidad
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(80, 8, "Días registrados", 1, 0, "L", True)
        pdf.cell(0, 8, f"{dias_total} días", 1, 1, "L", True)
        
        pdf.set_fill_color(255, 255, 255)
        pdf.cell(80, 8, "Mortalidad diaria promedio", 1, 0, "L")
        pdf.cell(0, 8, f"{mortalidad_diaria_promedio:.2f} aves/día", 1, 1, "L")
        
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(80, 8, "Día con mayor mortalidad", 1, 0, "L", True)
        fecha_mayor = dia_mayor_mortalidad.fecha.strftime('%d/%m/%Y') if dia_mayor_mortalidad else "N/A"
        decesos_mayor = str(dia_mayor_mortalidad.numero_decesos) if dia_mayor_mortalidad else "N/A"
        pdf.cell(0, 8, f"{fecha_mayor} ({decesos_mayor} decesos)", 1, 1, "L", True)
        
        pdf.set_fill_color(255, 255, 255)
        pdf.cell(80, 8, "Porcentaje de aves sobrevivientes", 1, 0, "L")
        sobrevivientes = 100 - porcentaje_mortalidad
        pdf.cell(0, 8, f"{sobrevivientes:.2f}%", 1, 1, "L")
        
        # Indicador visual de nivel de mortalidad
        pdf.ln(10)
        pdf.set_font("Arial", "B", 11)
        pdf.cell(0, 8, "Nivel de Mortalidad:", 0, 1, "C")
        
        # Gráfico simple de indicador
        centro_x = pdf.w / 2
        pdf.set_line_width(0.5)
        
        # Dibujar escala
        pdf.set_draw_color(200, 200, 200)
        pdf.line(centro_x - 50, pdf.get_y() + 10, centro_x + 50, pdf.get_y() + 10)
        
        # Marcar niveles
        pdf.set_font("Arial", "", 8)
        pdf.set_xy(centro_x - 50, pdf.get_y() + 12)
        pdf.cell(20, 5, "0%", 0, 0, "C")
        pdf.set_xy(centro_x - 25, pdf.get_y())
        pdf.cell(20, 5, "25%", 0, 0, "C")
        pdf.set_xy(centro_x, pdf.get_y())
        pdf.cell(20, 5, "5%", 0, 0, "C")
        pdf.set_xy(centro_x + 25, pdf.get_y())
        pdf.cell(20, 5, "75%", 0, 0, "C")
        pdf.set_xy(centro_x + 40, pdf.get_y())
        pdf.cell(20, 5, "100%+", 0, 0, "C")
        
        # Indicador
        posicion_indicador = min(max(centro_x - 50 + (porcentaje_mortalidad * 10), centro_x - 50), centro_x + 50)
        pdf.set_fill_color(200, 0, 0)
        pdf.ellipse(posicion_indicador - 3, pdf.get_y() - 3, 6, 6, 'F')
        
        # Etiqueta del porcentaje
        pdf.set_font("Arial", "B", 10)
        if porcentaje_mortalidad > 5:
            pdf.set_text_color(200, 0, 0)
        elif porcentaje_mortalidad > 2:
            pdf.set_text_color(200, 100, 0)
        else:
            pdf.set_text_color(0, 128, 0)
        pdf.set_xy(centro_x - 15, pdf.get_y() + 15)
        pdf.cell(30, 8, f"{porcentaje_mortalidad:.2f}%", 0, 1, "C")
        pdf.set_text_color(*pdf.color_texto)
        
        # Valoración del nivel de mortalidad
        pdf.ln(5)
        pdf.set_font("Arial", "B", 11)
        if porcentaje_mortalidad > 5:
            valoracion = "ALTO - Se recomienda realizar una investigación detallada"
            pdf.set_text_color(200, 0, 0)
        elif porcentaje_mortalidad > 2:
            valoracion = "MEDIO - Se recomienda monitorear con mayor frecuencia"
            pdf.set_text_color(200, 100, 0)
        else:
            valoracion = "BAJO - Dentro de los parámetros normales"
            pdf.set_text_color(0, 128, 0)
        
        pdf.cell(0, 8, f"Nivel de Mortalidad: {valoracion}", 0, 1, "C")
        pdf.set_text_color(*pdf.color_texto)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(0, 10, "No hay registros de mortalidad para este lote.", 1, 1, "C", fill=True)

    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_mortalidad_lote_{lote_id}.pdf'
    return response