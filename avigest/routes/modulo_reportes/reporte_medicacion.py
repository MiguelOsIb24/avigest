"""
Módulo de generación de reportes de medicación en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con la medicación asignada a lotes específicos o al inventario general.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Asignaciones, Inventario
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


reporte_medicacion_bp = Blueprint('reporte_medicacion', __name__, url_prefix='/reportes/medicacion')
reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/reportes/general')

@reporte_medicacion_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_medicacion(lote_id):
    """
    Generar un reporte en PDF de la medicación asignada a un lote específico.

    Parámetros:
        lote_id (int): ID del lote para el cual se generará el reporte.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información básica del lote y una lista de los medicamentos asignados.
        - Cada medicamento incluye detalles como nombre, fecha de asignación, cantidad y observaciones.
        - Si no hay registros de medicación, se indica en el reporte.
    """
    lote = Lote.query.get_or_404(lote_id)
    medicaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()

    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    pdf = PDFReporteAvanzado(f"Reporte de Medicación - Lote: {lote.nombre}", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información del lote
    pdf.set_fill_color(*pdf.color_terciario)
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 40, 'F')
    
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.cell(50, 8, "Información del Lote", 0, 1)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(*pdf.color_texto)
    pdf.set_x(30)
    pdf.cell(40, 8, "Código:", 0, 0)
    pdf.cell(50, 8, str(lote.codigo), 0, 1)
    
    pdf.set_x(30)
    pdf.cell(40, 8, "Fecha de Ingreso:", 0, 0)
    pdf.cell(50, 8, lote.fecha_ingreso.strftime('%d/%m/%Y'), 0, 1)
    
    pdf.set_x(30)
    pdf.cell(40, 8, "No. de Aves:", 0, 0)
    pdf.cell(50, 8, f"{lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
    
    pdf.ln(10)

    # Sección de medicamentos asignados
    pdf.crear_seccion("Medicamentos Asignados")
    
    # Encabezados de tabla
    pdf.set_fill_color(*pdf.color_primario)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
    
    pdf.cell(col_widths[0], 7, "Producto", 1, 0, "C", True)
    pdf.cell(col_widths[1], 7, "Fecha Asignación", 1, 0, "C", True)
    pdf.cell(col_widths[2], 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 7, "Observaciones", 1, 1, "C", True)
    pdf.set_text_color(*pdf.color_texto)
    pdf.set_font("Arial", "", 9)

    if medicaciones:
        for idx, medicacion in enumerate(medicaciones):
            # Alternar colores de fila para mejor legibilidad
            if idx % 2 == 0:
                pdf.set_fill_color(*pdf.color_terciario)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            producto = medicacion.inventario.nombre
            fecha = medicacion.fecha_asignacion.strftime('%d/%m/%Y')
            cantidad = f"{medicacion.cantidad_asignada} {medicacion.inventario.unidad}"
            obs = medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'

            # Calcular altura necesaria para la fila
            line_height = 7
            n_lines_producto = max(1, int(pdf.get_string_width(producto) / (col_widths[0] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
            max_lines = max(n_lines_producto, n_lines_fecha, n_lines_cantidad, n_lines_obs)
            row_height = line_height * max_lines

            # Verificar si necesitamos nueva página
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                # Repetir encabezados
                pdf.crear_seccion("Medicamentos Asignados (Continuación)")
                pdf.set_fill_color(*pdf.color_primario)
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 7, "Producto", 1, 0, "C", True)
                pdf.cell(col_widths[1], 7, "Fecha Asignación", 1, 0, "C", True)
                pdf.cell(col_widths[2], 7, "Cantidad", 1, 0, "C", True)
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
            pdf.multi_cell(col_widths[0], row_height / n_lines_producto, producto, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[1], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Información resumida
        pdf.ln(10)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(*pdf.color_primario)
        pdf.cell(0, 8, "Resumen de Medicación", 0, 1, 'L')
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(*pdf.color_texto)
        
        # Calcular totales
        total_medicamentos = len(medicaciones)
        medicamentos_unicos = len(set(m.inventario_id for m in medicaciones))
        total_dosis = sum(m.cantidad_asignada for m in medicaciones)
        
        pdf.cell(0, 7, f"Total de aplicaciones: {total_medicamentos}", 0, 1)
        pdf.cell(0, 7, f"Medicamentos diferentes utilizados: {medicamentos_unicos}", 0, 1)
        pdf.cell(0, 7, f"Total de dosis administradas: {total_dosis:,.2f}".replace(',', '.'), 0, 1)
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(0, 10, "No hay registros de medicación para este lote.", 1, 1, "C", fill=True)

    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)

    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_medicacion_lote_{lote_id}.pdf'
    return response

@reporte_general_bp.route('/inventario_medicacion', methods=['GET'])
@login_required
def generar_reporte_inventario_medicacion():
    """
    Genera un reporte completo del inventario de medicación.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    pdf = PDFReporteAvanzado("Reporte de Inventario de Medicación")
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Información general
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(*pdf.color_texto)
    pdf.multi_cell(0, 6, "Este reporte muestra el inventario actual de medicamentos disponibles en el sistema, "
                        "incluyendo cantidades y detalles relevantes.", 0, 'C')
    pdf.ln(5)
    
    # Obtener datos de medicamentos
    medicamentos = Inventario.query.filter_by(tipo='medicamentos').all()
    
    # Tabla de medicamentos
    pdf.crear_seccion("Inventario de Medicamentos")
    
    # Encabezados de tabla
    pdf.set_fill_color(*pdf.color_primario)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    col_widths = [15, 50, 25, 25, 35, pdf.w - pdf.l_margin - pdf.r_margin - 15 - 50 - 25 - 25 - 35]
    
    pdf.cell(col_widths[0], 7, "ID", 1, 0, "C", True)
    pdf.cell(col_widths[1], 7, "Nombre", 1, 0, "C", True)
    pdf.cell(col_widths[2], 7, "Cantidad", 1, 0, "C", True)
    pdf.cell(col_widths[3], 7, "Unidad", 1, 0, "C", True)
    pdf.cell(col_widths[4], 7, "Fecha Vencimiento", 1, 0, "C", True)
    pdf.cell(col_widths[5], 7, "Descripción", 1, 1, "C", True)
    pdf.set_text_color(*pdf.color_texto)
    pdf.set_font("Arial", "", 9)
    
    if medicamentos:
        for idx, med in enumerate(medicamentos):
            # Alternar colores de fila
            if idx % 2 == 0:
                pdf.set_fill_color(*pdf.color_terciario)
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Preparar datos
            id_med = str(med.id)
            nombre = med.nombre
            cantidad = str(med.cantidad)
            unidad = med.unidad
            fecha_venc = med.fecha_vencimiento.strftime('%d/%m/%Y') if med.fecha_vencimiento else "N/A"
            descripcion = med.descripcion or "Sin descripción"
            
            # Calcular altura de fila
            line_height = 7
            n_lines_id = max(1, int(pdf.get_string_width(id_med) / (col_widths[0] - 2)) + 1)
            n_lines_nombre = max(1, int(pdf.get_string_width(nombre) / (col_widths[1] - 2)) + 1)
            n_lines_cantidad = max(1, int(pdf.get_string_width(cantidad) / (col_widths[2] - 2)) + 1)
            n_lines_unidad = max(1, int(pdf.get_string_width(unidad) / (col_widths[3] - 2)) + 1)
            n_lines_fecha = max(1, int(pdf.get_string_width(fecha_venc) / (col_widths[4] - 2)) + 1)
            n_lines_desc = max(1, int(pdf.get_string_width(descripcion) / (col_widths[5] - 2)) + 1)
            max_lines = max(n_lines_id, n_lines_nombre, n_lines_cantidad, n_lines_unidad, n_lines_fecha, n_lines_desc)
            row_height = line_height * max_lines
            
            # Verificar si necesitamos nueva página
            if pdf.get_y() + row_height > pdf.h - pdf.b_margin:
                pdf.add_page()
                # Repetir encabezados
                pdf.crear_seccion("Inventario de Medicamentos (Continuación)")
                pdf.set_fill_color(*pdf.color_primario)
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 7, "ID", 1, 0, "C", True)
                pdf.cell(col_widths[1], 7, "Nombre", 1, 0, "C", True)
                pdf.cell(col_widths[2], 7, "Cantidad", 1, 0, "C", True)
                pdf.cell(col_widths[3], 7, "Unidad", 1, 0, "C", True)
                pdf.cell(col_widths[4], 7, "Fecha Vencimiento", 1, 0, "C", True)
                pdf.cell(col_widths[5], 7, "Descripción", 1, 1, "C", True)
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
            
            # ID
            pdf.multi_cell(col_widths[0], row_height / n_lines_id, id_med, border=1, align='C', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Nombre
            pdf.multi_cell(col_widths[1], row_height / n_lines_nombre, nombre, border=1, align='L', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad
            pdf.multi_cell(col_widths[2], row_height / n_lines_cantidad, cantidad, border=1, align='R', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Unidad
            pdf.multi_cell(col_widths[3], row_height / n_lines_unidad, unidad, border=1, align='C', fill=fill)
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            
            # Fecha vencimiento (rojo si está próxima a vencer)
            if med.fecha_vencimiento:
                dias_para_vencer = (med.fecha_vencimiento - datetime.now().date()).days
                if dias_para_vencer <= 30 and dias_para_vencer > 0:
                    pdf.set_text_color(200, 100, 0)  # Naranja para próximos a vencer
                elif dias_para_vencer <= 0:
                    pdf.set_text_color(200, 0, 0)  # Rojo para vencidos
            
            pdf.multi_cell(col_widths[4], row_height / n_lines_fecha, fecha_venc, border=1, align='C', fill=fill)
            pdf.set_text_color(*pdf.color_texto)  # Restaurar color
            x_new += col_widths[4]
            pdf.set_xy(x_new, y_start)
            
            # Descripción
            pdf.multi_cell(col_widths[5], row_height / n_lines_desc, descripcion, border=1, align='L', fill=fill)
            
            # Avanzar al siguiente renglón
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Resumen estadístico
        pdf.ln(10)
        pdf.set_font("Arial", "B", 12)
        pdf.set_text_color(*pdf.color_primario)
        pdf.cell(0, 8, "Resumen Estadístico", 0, 1, 'L')
        
        # Calcular estadísticas relevantes
        total_med = len(medicamentos)
        med_vencidos = sum(1 for m in medicamentos if m.fecha_vencimiento and m.fecha_vencimiento < datetime.now().date())
        med_proximos_vencer = sum(1 for m in medicamentos if m.fecha_vencimiento and 
                                  0 < (m.fecha_vencimiento - datetime.now().date()).days <= 30)
        
        # Fondo para estadísticas
        pdf.set_fill_color(*pdf.color_terciario)
        resumen_y = pdf.get_y()
        pdf.rect(30, resumen_y, pdf.w - 60, 40, 'F')
        
        # Mostrar estadísticas
        pdf.set_font("Arial", "B", 10)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_xy(40, resumen_y + 5)
        pdf.cell(0, 8, f"Total de medicamentos: {total_med}", 0, 1)
        pdf.set_x(40)
        pdf.cell(0, 8, f"Medicamentos vencidos: {med_vencidos}", 0, 1)
        pdf.set_x(40)
        pdf.cell(0, 8, f"Medicamentos próximos a vencer (30 días): {med_proximos_vencer}", 0, 1)
        
        # Alertas si hay medicamentos vencidos
        if med_vencidos > 0 or med_proximos_vencer > 0:
            pdf.ln(10)
            pdf.set_font("Arial", "B", 12)
            pdf.set_text_color(200, 0, 0)
            pdf.cell(0, 10, "¡ATENCIÓN! Se requiere revisión de inventario", 0, 1, 'C')
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(*pdf.color_terciario)
        pdf.cell(0, 10, "No hay registros de medicamentos en el inventario.", 1, 1, "C", fill=True)
    
    # Generar el PDF
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    # Crear respuesta HTTP
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response