"""
Módulo de generación de reportes de alimentación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la alimentación asignada a un lote específico.
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario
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
    
    def header(self):
        # Marca de agua (logo difuminado)
        if hasattr(self, 'set_alpha'):
            self.set_alpha(0.15)
        self.image('avigest/static/images/marcaagua.png', x=15, y=50, w=180, h=0)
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
    
    def crear_cabecera_lote(self, lote):
        """
        Crea una cabecera para un lote específico.
        
        Parámetros:
            lote: Objeto Lote con la información del lote
        """
        # Verificar si hay espacio suficiente para la cabecera
        if self.get_y() + 40 > self.h - 20:
            self.add_page()
        
        # Rectángulo de fondo para la cabecera
        self.set_fill_color(self.color_terciario[0], self.color_terciario[1], self.color_terciario[2])
        self.rect(self.l_margin, self.get_y(), self.w - self.l_margin - self.r_margin, 30, 'F')
        
        # Título del lote
        self.set_font('Arial', 'B', 12)
        self.set_text_color(self.color_primario[0], self.color_primario[1], self.color_primario[2])
        self.set_xy(self.l_margin + 5, self.get_y() + 3)
        self.cell(0, 8, f"LOTE: {lote.nombre} (ID: {lote.id})", 0, 1)
        
        # Información del lote en dos columnas
        self.set_font('Arial', '', 10)
        self.set_text_color(self.color_texto[0], self.color_texto[1], self.color_texto[2])
        
        # Columna 1
        col1_x = self.l_margin + 10
        col2_x = self.l_margin + (self.w - self.l_margin - self.r_margin) / 2
        
        self.set_xy(col1_x, self.get_y())
        self.cell(40, 8, "Código:", 0, 0)
        self.cell(50, 8, str(getattr(lote, 'codigo', 'N/A')), 0, 1)
        
        self.set_xy(col1_x, self.get_y())
        self.cell(40, 8, "Fecha Ingreso:", 0, 0)
        fecha_ingreso = lote.fecha_ingreso.strftime('%d/%m/%Y') if hasattr(lote.fecha_ingreso, 'strftime') else str(lote.fecha_ingreso)
        self.cell(50, 8, fecha_ingreso, 0, 1)
        
        # Columna 2
        self.set_xy(col2_x, self.get_y() - 16)  # Alinear con primera fila de columna 1
        self.cell(40, 8, "Cantidad Aves:", 0, 0)
        cantidad_aves = f"{lote.cantidad_aves:,}".replace(',', '.') if hasattr(lote, 'cantidad_aves') else "N/A"
        self.cell(50, 8, cantidad_aves, 0, 1)
        
        # Verificar si hay un atributo de descripción o tipo
        self.set_xy(col2_x, self.get_y())
        if hasattr(lote, 'descripcion') and lote.descripcion:
            self.cell(40, 8, "Descripción:", 0, 0)
            descripcion = str(lote.descripcion)
            if len(descripcion) > 20:
                descripcion = descripcion[:20] + "..."
            self.cell(50, 8, descripcion, 0, 1)
        elif hasattr(lote, 'tipo'):
            self.cell(40, 8, "Tipo:", 0, 0)
            self.cell(50, 8, str(lote.tipo), 0, 1)
        
        # Espacio después de la cabecera
        self.ln(5)


reporte_alimentos_bp = Blueprint('reporte_alimentos', __name__, url_prefix='/reportes/alimentos')

@reporte_alimentos_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_alimentos(lote_id):
    """
    Generar un reporte en PDF de la alimentación asignada a un lote específico.

    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    lote = Lote.query.get_or_404(lote_id)
    alimentos = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()

    # Capturar la fecha y hora de generación una sola vez
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')

    # Utilizar PDFReporteBase para mantener consistencia con otros reportes
    pdf = PDFReporteBase(f"Reporte de Alimentación - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Usar cabecera de lote estandarizada
    pdf.crear_cabecera_lote(lote)
    
    # Sección de alimentos asignados
    pdf.crear_seccion("ALIMENTOS ASIGNADOS")
    
    # Calcular el ancho total disponible
    ancho_disponible = pdf.w - pdf.l_margin - pdf.r_margin
    
    # Definir anchos de columna
    col_widths = [
        ancho_disponible * 0.35,  # Producto: 35%
        ancho_disponible * 0.18,  # Fecha Asignación: 18%
        ancho_disponible * 0.15,  # Cantidad: 15%
        ancho_disponible * 0.32,  # Observaciones: 32%
    ]

    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Fecha Asignación", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if alimentos:
        for idx, alimento in enumerate(alimentos):
            # Preparar datos con manejo seguro de atributos
            producto = getattr(alimento.inventario, 'nombre', 'N/A')
            
            # Formato de fecha con manejo seguro
            if hasattr(alimento, 'fecha_asignacion') and alimento.fecha_asignacion:
                if hasattr(alimento.fecha_asignacion, 'strftime'):
                    fecha = alimento.fecha_asignacion.strftime('%d/%m/%Y')
                else:
                    fecha = str(alimento.fecha_asignacion)
            else:
                fecha = "N/A"
            
            # Formato de cantidad con manejo seguro
            if hasattr(alimento, 'cantidad_asignada') and alimento.cantidad_asignada is not None:
                cantidad = f"{alimento.cantidad_asignada}"
                if hasattr(alimento.inventario, 'unidad') and alimento.inventario.unidad:
                    cantidad += f" {alimento.inventario.unidad}"
            else:
                cantidad = "N/A"
            
            obs = getattr(alimento, 'observaciones', '') or 'No hay observaciones'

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
                pdf.crear_seccion("ALIMENTOS ASIGNADOS (CONTINUACIÓN)")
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
            
            # Dibujar celdas con colores alternados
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
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='C', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            
            pdf.set_xy(pdf.l_margin, y_start + row_height)
    else:
        # Mensaje cuando no hay alimentos asignados
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay registros de alimentación para este lote.", 1, 1, "C", True)
        
    # Agregar un resumen si hay alimentos
    if alimentos:
        if pdf.h - pdf.get_y() < 50:  # Si no hay espacio suficiente
            pdf.add_page()
            
        pdf.ln(10)  # Espacio antes del resumen
        pdf.crear_seccion("RESUMEN DE ALIMENTACIÓN")
        pdf.ln(5)
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 40, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Estado de Alimentación del Lote", 0, 1)
        
        # Mostrar resumen con estadísticas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de asignaciones: {len(alimentos)}", 0, 1)
        
        # Calcular cantidad total de alimento
        total_cantidad = 0
        try:
            total_cantidad = sum(a.cantidad_asignada for a in alimentos if hasattr(a, 'cantidad_asignada') and a.cantidad_asignada is not None)
        except (TypeError, AttributeError):
            total_cantidad = 0
            
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total alimento asignado: {total_cantidad:,} unidades".replace(',', '.'), 0, 1)
        
        # Mostrar fecha del último registro
        if alimentos:
            try:
                fechas = [a.fecha_asignacion for a in alimentos if hasattr(a, 'fecha_asignacion')]
                if fechas:
                    ultima_fecha = max(fechas).strftime('%d/%m/%Y') if hasattr(max(fechas), 'strftime') else str(max(fechas))
                    pdf.set_x(40)
                    pdf.cell(80, 8, f"- Última asignación: {ultima_fecha}", 0, 1)
            except Exception:
                pass  # Si hay error al obtener la fecha, simplemente no la mostramos

    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_alimentos_lote_{lote_id}.pdf'
    return response