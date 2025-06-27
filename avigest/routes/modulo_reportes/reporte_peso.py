"""
Módulo de generación de reportes de peso promedio en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con el peso promedio de los lotes registrados.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, PesoPromedio
from datetime import datetime
import statistics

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
    
    def dibujar_grafica_tendencia(self, x, y, ancho, alto, datos, etiquetas):
        """Dibuja una gráfica simple de tendencia de pesos"""
        if not datos or len(datos) < 2:
            return
            
        # Encontrar los valores mínimo y máximo para escalar
        min_val = min(datos)
        max_val = max(datos)
        rango = max_val - min_val
        if rango == 0:
            rango = 1  # Evitar división por cero
            
        # Calcular el escalado
        escala_vertical = (alto - 20) / rango
        
        # Dibujar marco de la gráfica
        self.set_draw_color(self.color_secundario[0], self.color_secundario[1], self.color_secundario[2])
        self.rect(x, y, ancho, alto)
        
        # Dibujar línea base
        self.line(x + 40, y + alto - 10, x + ancho - 10, y + alto - 10)
        
        # Calcular el ancho entre puntos
        n_puntos = len(datos)
        ancho_punto = (ancho - 50) / max(1, n_puntos - 1)
        
        # Dibujar puntos y líneas
        prev_x = None
        prev_y = None
        
        for i, valor in enumerate(datos):
            # Calcular posición del punto
            punto_x = x + 40 + (i * ancho_punto)
            punto_y = y + alto - 10 - ((valor - min_val) * escala_vertical)
            
            # Dibujar punto (usando un pequeño rectángulo en lugar de circle)
            self.set_fill_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
            tamano_punto = 2
            self.rect(punto_x - tamano_punto/2, punto_y - tamano_punto/2, tamano_punto, tamano_punto, 'F')
            
            # Dibujar línea conectora con el punto anterior
            if prev_x is not None:
                self.line(prev_x, prev_y, punto_x, punto_y)
                
            # Guardar posición para la próxima línea
            prev_x = punto_x
            prev_y = punto_y
            
            # Etiqueta en el eje X (fecha)
            if i % max(1, int(n_puntos / 5)) == 0 or i == n_puntos - 1:  # Mostrar máximo 5 etiquetas
                self.set_font('Arial', '', 6)
                self.set_text_color(self.color_texto[0], self.color_texto[1], self.color_texto[2])
                etiqueta = etiquetas[i][-5:] if len(etiquetas) > i else ""  # Mostrar solo los últimos 5 caracteres de la fecha
                self.set_xy(punto_x - 8, y + alto - 8)
                self.cell(16, 6, etiqueta, 0, 0, 'C')
        
        # Mostrar valores en el eje Y
        self.set_font('Arial', '', 7)
        self.set_xy(x + 5, y + 5)
        self.cell(30, 6, f"{max_val:.2f} kg", 0, 0, 'R')
        self.set_xy(x + 5, y + alto - 15)
        self.cell(30, 6, f"{min_val:.2f} kg", 0, 0, 'R')
        
        # Título de la gráfica
        self.set_font('Arial', 'B', 8)
        self.set_xy(x, y - 10)
        self.cell(ancho, 8, "Evolución del Peso", 0, 0, 'C')


reporte_peso_bp = Blueprint('reporte_peso', __name__)

@reporte_peso_bp.route('/peso_promedio/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_peso_promedio(lote_id):
    """
    Genera un reporte en PDF con los registros de peso promedio para un lote específico.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    lote = Lote.query.get_or_404(lote_id)
    registros = PesoPromedio.query.filter_by(lote_id=lote.id).order_by(PesoPromedio.fecha_registro).all()

    # Crear instancia de PDF avanzado
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado(f"Reporte de Peso Promedio - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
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
    
    # Información de aves y registros en la columna derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Datos del Lote:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(50, 8, f"Cantidad de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Número de registros de peso
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Registros de peso: {len(registros)}", 0, 1)
    
    pdf.ln(10)  # Espacio después del recuadro informativo
    
    # Sección de registros de peso promedio
    pdf.crear_seccion("REGISTROS DE PESO PROMEDIO")
    
    # Definir anchos de columna
    col_widths = [40, 30, pdf.w - pdf.l_margin - pdf.r_margin - 40 - 30]
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Fecha", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Peso", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Responsable", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    # Variables para análisis
    pesos = []
    fechas = []

    if registros:
        # Mostrar cada registro
        for idx, registro in enumerate(registros):
            # Datos del registro
            fecha = registro.fecha_registro.strftime('%d/%m/%Y')
            fechas.append(fecha)
            peso = f"{registro.peso_promedio:.2f} kg"
            pesos.append(registro.peso_promedio)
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
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
            n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[1] - 2)) + 1)
            n_lines_responsable = max(1, int(pdf.get_string_width(responsable) / (col_widths[2] - 2)) + 1)
            max_lines = max(n_lines_fecha, n_lines_peso, n_lines_responsable)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("REGISTROS DE PESO PROMEDIO (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Fecha", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Peso", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Responsable", 1, 1, "C", True)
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
            pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Peso - destacar si es peso máximo o mínimo
            if len(pesos) > 1 and (registro.peso_promedio == max(pesos) or registro.peso_promedio == min(pesos)):
                if registro.peso_promedio == max(pesos):
                    pdf.set_text_color(0, 128, 0)  # Verde para máximo
                else:
                    pdf.set_text_color(200, 0, 0)  # Rojo para mínimo
            pdf.multi_cell(col_widths[1], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Responsable
            pdf.multi_cell(col_widths[2], row_height / n_lines_responsable, responsable, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # SECCIÓN DE ANÁLISIS ESTADÍSTICO
        # Si hay menos de 80 puntos de espacio, añadir nueva página
        if pdf.h - pdf.get_y() < 80:
            pdf.add_page()
        
        # Sección de análisis
        pdf.ln(10)
        pdf.crear_seccion("ANÁLISIS ESTADÍSTICO")
        pdf.ln(5)
        
        # Calcular estadísticas
        peso_promedio = sum(pesos) / len(pesos)
        peso_minimo = min(pesos)
        peso_maximo = max(pesos)
        
        # Calcular diferencia entre primer y último peso
        diferencia = pesos[-1] - pesos[0] if len(pesos) > 1 else 0
        porcentaje_cambio = (diferencia / pesos[0] * 100) if len(pesos) > 1 and pesos[0] > 0 else 0
        
        # Desviación estándar (si hay suficientes puntos)
        desviacion = statistics.stdev(pesos) if len(pesos) > 1 else 0
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 50, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 5)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(60, 8, "Resumen Estadístico", 0, 1)
        
        # Estadísticas en filas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"Peso promedio global: {peso_promedio:.2f} kg", 0, 0)
        pdf.cell(80, 8, f"Desviación estándar: {desviacion:.2f} kg", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"Peso mínimo registrado: {peso_minimo:.2f} kg", 0, 0)
        pdf.cell(80, 8, f"Peso máximo registrado: {peso_maximo:.2f} kg", 0, 1)
        
        # Cambio de peso
        pdf.set_x(40)
        if diferencia > 0:
            pdf.cell(0, 8, f"Incremento de peso: {diferencia:.2f} kg (+{porcentaje_cambio:.1f}%)", 0, 1)
        elif diferencia < 0:
            pdf.cell(0, 8, f"Reducción de peso: {abs(diferencia):.2f} kg ({porcentaje_cambio:.1f}%)", 0, 1)
        else:
            pdf.cell(0, 8, "No se ha registrado cambio de peso.", 0, 1)
        
        # Gráfica de evolución del peso
        # Si hay menos de 100 puntos de espacio, añadir nueva página
        if pdf.h - pdf.get_y() < 100:
            pdf.add_page()
            pdf.set_y(40)  # Posición después del encabezado
        else:
            pdf.ln(15)  # Espacio antes de la gráfica
            
        if len(pesos) > 1:
            # Dibujar gráfica de tendencia
            pdf.dibujar_grafica_tendencia(30, pdf.get_y(), pdf.w - 60, 80, pesos, fechas)
            
            # Interpretación de la gráfica
            pdf.ln(90)  # Espacio después de la gráfica
            pdf.set_font("Arial", "B", 11)
            pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.cell(0, 8, "Interpretación", 0, 1)
            
            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            
            # Generar interpretación basada en los datos
            interpretacion = "La evolución del peso muestra "
            if diferencia > 0:
                interpretacion += f"una tendencia positiva con un incremento total de {diferencia:.2f} kg "
                interpretacion += f"({porcentaje_cambio:.1f}%) durante el período registrado, "
            elif diferencia < 0:
                interpretacion += f"una tendencia negativa con una reducción de {abs(diferencia):.2f} kg "
                interpretacion += f"({porcentaje_cambio:.1f}%) durante el período registrado, "
            else:
                interpretacion += "un peso estable sin cambios significativos, "
                
            if desviacion < 0.1 * peso_promedio:
                interpretacion += "con variaciones mínimas entre registros."
            elif desviacion < 0.2 * peso_promedio:
                interpretacion += "con variaciones moderadas entre registros."
            else:
                interpretacion += "con variaciones significativas entre registros."
            
            pdf.multi_cell(0, 8, interpretacion, 0)
            
            # Recomendaciones basadas en los datos
            pdf.ln(5)
            pdf.set_font("Arial", "B", 11)
            pdf.cell(0, 8, "Recomendaciones", 0, 1)
            
            pdf.set_font("Arial", "", 10)
            
            # Lista de recomendaciones
            recomendaciones = []
            
            if len(pesos) < 5:
                recomendaciones.append("Realizar registros más frecuentes para obtener un análisis más preciso.")
                
            if diferencia < 0:
                recomendaciones.append("Revisar la alimentación debido a la disminución de peso detectada.")
            
            if desviacion > 0.2 * peso_promedio:
                recomendaciones.append("Investigar las causas de la alta variabilidad en los registros de peso.")
                
            # Recomendaciones generales
            recomendaciones.append("Mantener un registro periódico para monitorear la evolución del peso.")
            
            # Mostrar recomendaciones
            for rec in recomendaciones:
                pdf.cell(10, 7, "-", 0, 0)  # Usar guion en lugar de viñeta unicode
                pdf.multi_cell(0, 7, rec, 0)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de peso promedio para este lote.", 1, 1, "C", fill=True)
        
        # Añadir una nota informativa
        pdf.ln(10)
        pdf.set_font("Arial", "I", 10)
        pdf.multi_cell(0, 6, "Este lote no tiene registros de peso promedio en el sistema. El seguimiento del peso es fundamental para evaluar el desarrollo de las aves y detectar posibles problemas de salud o alimentación. Se recomienda establecer un programa regular de medición de peso.", 0, 'L')
        
        # Añadir recomendaciones
        pdf.ln(10)
        pdf.crear_seccion("RECOMENDACIONES")
        pdf.ln(5)
        
        recomendaciones = [
            "Establecer un programa regular de pesaje, idealmente semanal.",
            "Seleccionar una muestra representativa de aves para el pesaje.",
            "Realizar el pesaje siempre a la misma hora del día para obtener datos comparables.",
            "Registrar cualquier factor que pueda influir en el peso (cambios de alimentación, medicación, etc.)."
        ]
        
        for rec in recomendaciones:
            pdf.cell(10, 7, "-", 0, 0)  # Usar guion en lugar de viñeta unicode
            pdf.multi_cell(0, 7, rec, 0)
    
    # Nota final sobre criterios de peso
    pdf.ln(10)
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 30, 'F')
    
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.cell(0, 8, "Nota sobre criterios de peso:", 0, 1)
    
    pdf.set_x(30)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.multi_cell(pdf.w - 60, 8, "El peso promedio es un indicador clave del desarrollo de las aves. Debe ajustarse a las tablas de referencia según la edad y tipo de ave. Variaciones significativas deben ser investigadas y corregidas a tiempo.", 0)

    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_peso_promedio_lote_{lote_id}.pdf'
    return response