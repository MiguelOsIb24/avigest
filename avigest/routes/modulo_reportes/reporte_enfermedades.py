"""
Módulo de generación de reportes de enfermedades en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con las enfermedades registradas para un lote específico.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Enfermedades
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

    def crear_tabla_centrada(self, headers, data, col_widths, row_height=7, alternate_colors=True):
        """Crea una tabla centrada con bordes confinados a las celdas"""
        if not headers or not data:
            return
            
        # Calcular ancho total de la tabla
        ancho_tabla = sum(col_widths)
        
        # Centrar la tabla - posición X inicial
        x_inicio = (self.w - ancho_tabla) / 2
        
        # Verificar si hay espacio suficiente para la tabla
        if self.get_y() + (len(data) + 1) * row_height > self.h - 20:
            self.add_page()
        
        # Cabecera de la tabla
        self.set_x(x_inicio)
        self.set_fill_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
        self.set_text_color(255, 255, 255)
        self.set_font("Arial", "B", 10)
        
        for i, header in enumerate(headers):
            self.cell(col_widths[i], row_height + 1, header, 1, 0, "C", True)
        self.ln()
        
        # Restaurar color de texto
        self.set_text_color(self.color_texto[0], self.color_texto[1], self.color_texto[2])
        self.set_font("Arial", "", 10)
        
        # Datos
        for i, row in enumerate(data):
            # Alternar colores de fila
            if alternate_colors:
                if i % 2 == 0:
                    self.set_fill_color(self.color_terciario[0], self.color_terciario[1], self.color_terciario[2])
                else:
                    self.set_fill_color(255, 255, 255)
            
            # Verificar si hay espacio para la fila
            if self.get_y() + row_height > self.h - 20:
                self.add_page()
                
                # Repetir encabezados
                self.set_x(x_inicio)
                self.set_fill_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
                self.set_text_color(255, 255, 255)
                self.set_font("Arial", "B", 10)
                
                for j, header in enumerate(headers):
                    self.cell(col_widths[j], row_height + 1, header, 1, 0, "C", True)
                self.ln()
                
                # Restaurar estilos
                self.set_text_color(self.color_texto[0], self.color_texto[1], self.color_texto[2])
                self.set_font("Arial", "", 10)
                
                # Restaurar color de fila
                if i % 2 == 0:
                    self.set_fill_color(self.color_terciario[0], self.color_terciario[1], self.color_terciario[2])
                else:
                    self.set_fill_color(255, 255, 255)
            
            # Dibujar la fila
            self.set_x(x_inicio)
            for j, cell in enumerate(row):
                align = "C" if j == len(row)-1 else "L"  # Centrar último campo (cantidad)
                self.cell(col_widths[j], row_height, str(cell), 1, 0, align, True)
            self.ln()


# IMPORTANTE: Manteniendo la ruta original tal como está en el código
reporte_enfermedades_bp = Blueprint('reporte_enfermedades', __name__, url_prefix='/r/reportes/enfermedades')

@reporte_enfermedades_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_enfermedades(lote_id):
    """
    Genera un reporte en PDF con las enfermedades registradas para un lote específico.
    
    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    lote = Lote.query.get_or_404(lote_id)
    enfermedades = Enfermedades.query.filter_by(lote_id=lote_id).order_by(Enfermedades.fecha).all()

    # Capturar la fecha y hora de generación una sola vez
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')

    # Crear instancia de PDF avanzado
    pdf = PDFReporteAvanzado(f"Reporte de Enfermedades - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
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
    
    # Información de aves en la columna derecha
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_xy(col2_x, pdf.get_y() - 24)  # Alineado con la primera línea de la columna izquierda
    pdf.cell(50, 8, "Datos Sanitarios:", 0, 1)
    
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(50, 8, f"Cantidad de Aves: {lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    # Número de enfermedades registradas
    pdf.set_xy(col2_x, pdf.get_y())
    pdf.cell(50, 8, f"Registros de enfermedades: {len(enfermedades)}", 0, 1)
    
    pdf.ln(10)  # Espacio después del recuadro informativo
    
    # Sección de registros de enfermedades
    pdf.crear_seccion("REGISTROS DE ENFERMEDADES")
    
    # Definir anchos de columna
    col_widths = [35, 45, 60, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 45 - 60 - 20]
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Enfermedad", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Síntomas", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Acciones", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Fecha", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if enfermedades:
        # Variables para el resumen
        enf_count = len(enfermedades)
        enf_types = {}
        
        # Mostrar cada enfermedad
        for idx, enf in enumerate(enfermedades):
            # Datos de la enfermedad
            enfermedad = enf.enfermedad
            sintomas = enf.sintomas
            acciones = enf.acciones_correctivas or 'No se han registrado acciones'
            fecha = enf.fecha.strftime("%d/%m/%Y") if hasattr(enf.fecha, 'strftime') else str(enf.fecha)
            
            # Actualizar contador para el resumen
            enf_types[enfermedad] = enf_types.get(enfermedad, 0) + 1
            
            # Filas con colores alternados
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_enfermedad = max(1, int(pdf.get_string_width(enfermedad) / (col_widths[0] - 2)) + 1)
            n_lines_sintomas = max(1, int(pdf.get_string_width(sintomas) / (col_widths[1] - 2)) + 1)
            n_lines_acciones = max(1, int(pdf.get_string_width(acciones) / (col_widths[2] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[3] - 2)) + 1)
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
                pdf.cell(col_widths[0], 8, "Enfermedad", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Síntomas", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Acciones", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Fecha", 1, 1, "C", True)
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
            
            pdf.multi_cell(col_widths[0], row_height / n_lines_enfermedad, enfermedad, border=1, align='L', fill=fill)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])  # Restaurar color
            
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_sintomas, sintomas, border=1, align='L', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_acciones, acciones, border=1, align='L', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # SECCIÓN DE RESUMEN ESTADÍSTICO
        # Si hay menos de 80 puntos de espacio, añadir nueva página
        if pdf.h - pdf.get_y() < 80:
            pdf.add_page()
        
        # Sección de resumen
        pdf.ln(10)
        pdf.crear_seccion("ANÁLISIS ESTADÍSTICO")
        pdf.ln(5)
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 30, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Total de registros de enfermedades: {enf_count}", 0, 1)
        
        pdf.set_xy(40, resumen_y + 15)
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        pdf.cell(pdf.w - 80, 8, f"Tipos diferentes de enfermedades: {len(enf_types)}", 0, 1)
        
        # Actualizar posición para la tabla de tipos de enfermedad
        pdf.set_y(resumen_y + 40)
        
        # Distribución por tipo de enfermedad
        if enf_types:
            pdf.set_font("Arial", "B", 11)
            pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.cell(0, 8, "Distribución por Tipo de Enfermedad", 0, 1, 'C')
            pdf.ln(5)
            
            # Preparar los datos para la tabla
            headers = ["Tipo de Enfermedad", "Cantidad"]
            col_widths = [120, 40]
            
            # Convertir diccionario a lista de filas
            table_data = []
            for enfermedad, cantidad in enf_types.items():
                table_data.append([enfermedad, cantidad])
                
            # Crear tabla usando el método de tabla centrada
            pdf.crear_tabla_centrada(headers, table_data, col_widths)
            
            # Añadir recomendaciones basadas en las enfermedades encontradas
            pdf.ln(15)
            pdf.crear_seccion("RECOMENDACIONES SANITARIAS")
            pdf.ln(5)
            
            pdf.set_font("Arial", "", 10)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            
            # Evaluar si hay enfermedades graves
            enfermedades_graves = ["influenza aviar", "newcastle", "bronquitis infecciosa", "salmonella"]
            tiene_graves = any(any(grave in enf.lower() for grave in enfermedades_graves) for enf in enf_types.keys())
            
            if tiene_graves:
                pdf.set_text_color(200, 0, 0)
                pdf.set_font("Arial", "B", 11)
                pdf.cell(0, 8, "¡ATENCIÓN! Se han detectado enfermedades de alto riesgo", 0, 1, 'C')
                pdf.set_font("Arial", "", 10)
                pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
                pdf.ln(2)
                
            # Recomendaciones generales
            recomendaciones = [
                "Realizar seguimiento diario de los síntomas observados.",
                "Mantener estrictas medidas de bioseguridad en las instalaciones.",
                "Consultar con el veterinario cualquier cambio en el comportamiento de las aves.",
                "Seguir los protocolos de medicación establecidos para cada enfermedad."
            ]
            
            for rec in recomendaciones:
                pdf.cell(10, 7, "-", 0, 0)  # Reemplazado • por -
                pdf.multi_cell(0, 7, rec, 0)
                
            # Si hay enfermedades graves, añadir recomendaciones especiales
            if tiene_graves:
                pdf.ln(5)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(0, 8, "Recomendaciones especiales para enfermedades de alto riesgo:", 0, 1)
                pdf.set_font("Arial", "", 10)
                
                recomendaciones_especiales = [
                    "Establecer una zona de cuarentena para aislar a las aves afectadas.",
                    "Notificar a las autoridades sanitarias correspondientes.",
                    "Implementar un programa de desinfección intensiva en toda la granja.",
                    "Revisar el protocolo de vacunación preventiva."
                ]
                
                for rec in recomendaciones_especiales:
                    pdf.cell(10, 7, ">", 0, 0)  # Reemplazado → por >
                    pdf.multi_cell(0, 7, rec, 0)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de enfermedades para este lote.", 1, 1, "C", fill=True)
        
        # Añadir una nota informativa
        pdf.ln(10)
        pdf.set_font("Arial", "I", 10)
        pdf.multi_cell(0, 6, "Este lote no tiene registros de enfermedades en el sistema. Esto podría indicar un buen estado sanitario del lote o la falta de actualización de la información. Se recomienda mantener un registro actualizado de cualquier incidencia sanitaria para un mejor control y seguimiento.", 0, 'L')
        
        # Añadir recomendaciones preventivas
        pdf.ln(10)
        pdf.crear_seccion("RECOMENDACIONES PREVENTIVAS")
        pdf.ln(5)
        
        recomendaciones = [
            "Mantener un programa regular de vacunación preventiva.",
            "Realizar controles periódicos de calidad del agua y alimento.",
            "Implementar y mantener estrictos protocolos de bioseguridad.",
            "Efectuar revisiones veterinarias programadas aunque no se observen síntomas."
        ]
        
        for rec in recomendaciones:
            pdf.cell(10, 7, "-", 0, 0)  # Reemplazado • por -
            pdf.multi_cell(0, 7, rec, 0)

    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_enfermedades_lote_{lote_id}.pdf'
    return response