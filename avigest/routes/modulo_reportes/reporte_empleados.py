"""
Módulo de generación de reportes de empleados en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
relacionados con los usuarios registrados en el sistema.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Usuario
from datetime import datetime

# Usar PDFReporteAvanzado en lugar de PDFReporteAvanzado para mantener consistencia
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
        # Usar la fecha y hora de generación capturada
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

reporte_empleados_bp = Blueprint('reporte_empleados', __name__, url_prefix='/reportes/empleados')

@reporte_empleados_bp.route('/todos', methods=['GET'])
@login_required
def generar_reporte_usuarios():
    """
    Genera un reporte en PDF con la lista de todos los usuarios registrados en el sistema.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    usuarios = Usuario.query.all()

    # Capturar la fecha y hora de generación una sola vez
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    hora_generacion_str = fecha_hora_generacion.strftime('%H:%M')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')

    # Crear instancia de PDFReporteAvanzado para consistencia con otros reportes
    pdf = PDFReporteAvanzado("Reporte de Usuarios Registrados")
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()

    # Información del reporte
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.set_draw_color(pdf.color_secundario[0], pdf.color_secundario[1], pdf.color_secundario[2])
    pdf.rect(10, pdf.get_y(), pdf.w - 20, 30, 'FD')

    # Contenido del cuadro informativo
    pdf.set_xy(15, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2]) # Usar color_primario en lugar de color_titulo
    pdf.cell(40, 7, "INFORMACIÓN GENERAL", 0, 2)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 10)
    
    # Detalles del reporte
    pdf.set_x(15)
    pdf.cell(0, 7, f"Total de usuarios: {len(usuarios)}", 0, 1)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Fecha de generación: {fecha_generacion_str}", 0, 1)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Generado por: {current_user.nombre_usuario}", 0, 1)
    
    pdf.ln(10)  # Espacio antes de la tabla
    
    # Usar el método crear_seccion de PDFReporteAvanzado
    pdf.crear_seccion("LISTADO DE USUARIOS")
    
    # Calcular el ancho total disponible
    ancho_disponible = pdf.w - pdf.l_margin - pdf.r_margin
    
    # Definir anchos de columna con proporciones más adecuadas
    col_widths = [
        ancho_disponible * 0.05,  # ID: 5%
        ancho_disponible * 0.12,  # Documento: 12%
        ancho_disponible * 0.20,  # Usuario: 20%
        ancho_disponible * 0.13,  # Rol: 13% 
        ancho_disponible * 0.30,  # Correo: 30%
        ancho_disponible * 0.20,  # Estado: 20%
    ]
    
    # Encabezados de tabla mejorados
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "ID", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Documento", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Usuario", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Rol", 1, 0, "C", True)
    pdf.cell(col_widths[4], 8, "Correo", 1, 0, "C", True)
    pdf.cell(col_widths[5], 8, "Estado", 1, 1, "C", True)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)

    if usuarios:
        # Contadores para el resumen
        usuarios_activos = 0
        usuarios_inactivos = 0
        roles = {}
        
        for idx, usuario in enumerate(usuarios):
            # Datos del usuario con manejo seguro de atributos
            id_ = str(getattr(usuario, 'id', 'N/A'))
            documento = str(getattr(usuario, 'documento', 'N/A'))
            nombre = getattr(usuario, 'nombre_usuario', 'N/A')
            rol = getattr(usuario, 'rol', 'N/A')
            correo = getattr(usuario, 'correo', 'N/A')
            
            # Determinar estado con manejo de atributos seguros
            estado_valor = getattr(usuario, 'estado', None)
            estado = 'Activo' if estado_valor == 1 else 'Inactivo'
            
            # Actualizar contadores para el resumen
            if estado_valor == 1:
                usuarios_activos += 1
            else:
                usuarios_inactivos += 1
                
            # Contar por rol
            if rol != 'N/A':
                roles[rol] = roles.get(rol, 0) + 1
            
            # Filas con colores alternados usando los colores definidos
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
            else:
                pdf.set_fill_color(255, 255, 255)
            fill = True
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_id = max(1, int(pdf.get_string_width(id_) / (col_widths[0] - 2)) + 1)
            n_lines_documento = max(1, int(pdf.get_string_width(documento) / (col_widths[1] - 2)) + 1)
            n_lines_nombre = max(1, int(pdf.get_string_width(nombre) / (col_widths[2] - 2)) + 1)
            n_lines_rol = max(1, int(pdf.get_string_width(rol) / (col_widths[3] - 2)) + 1)
            n_lines_correo = max(1, int(pdf.get_string_width(correo) / (col_widths[4] - 2)) + 1)
            n_lines_estado = max(1, int(pdf.get_string_width(estado) / (col_widths[5] - 2)) + 1)
            max_lines = max(n_lines_id, n_lines_documento, n_lines_nombre, n_lines_rol, n_lines_correo, n_lines_estado)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion("LISTADO DE USUARIOS (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "ID", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Documento", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Usuario", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Rol", 1, 0, "C", True)
                pdf.cell(col_widths[4], 8, "Correo", 1, 0, "C", True)
                pdf.cell(col_widths[5], 8, "Estado", 1, 1, "C", True)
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
            
            # ID
            pdf.multi_cell(col_widths[0], row_height / n_lines_id, id_, border=1, align='C', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Documento
            pdf.multi_cell(col_widths[1], row_height / n_lines_documento, documento, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Nombre de usuario
            pdf.multi_cell(col_widths[2], row_height / n_lines_nombre, nombre, border=1, align='L', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Rol
            pdf.multi_cell(col_widths[3], row_height / n_lines_rol, rol, border=1, align='C', fill=fill)
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            
            # Correo electrónico
            pdf.multi_cell(col_widths[4], row_height / n_lines_correo, correo, border=1, align='L', fill=fill)
            x_new += col_widths[4]
            pdf.set_xy(x_new, y_start)
            
            # Guardar colores actuales antes de cambiar
            r, g, b = pdf.color_texto
            
            # Color especial para el estado
            if estado == 'Activo':
                pdf.set_text_color(0, 128, 0)  # Verde para activo
            else:
                pdf.set_text_color(200, 0, 0)  # Rojo para inactivo
                
            pdf.multi_cell(col_widths[5], row_height / n_lines_estado, estado, border=1, align='C', fill=fill)
            
            # Restaurar color original
            pdf.set_text_color(r, g, b)
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # SECCIÓN DE RESUMEN - Verificar que queda suficiente espacio
        # Si hay menos de 100 puntos de espacio, mejor añadir nueva página
        if pdf.h - pdf.get_y() < 100:
            pdf.add_page()
        
        # Sección de resumen usando el método estandarizado
        pdf.crear_seccion("RESUMEN ESTADÍSTICO")
        pdf.ln(5)
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 50, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Estadísticas de Usuarios", 0, 1)
        
        # Mostrar resumen con estadísticas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de usuarios: {len(usuarios)}", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Usuarios activos: {usuarios_activos}", 0, 0)
        porcentaje_activos = (usuarios_activos / len(usuarios)) * 100 if len(usuarios) > 0 else 0
        pdf.cell(80, 8, f"{porcentaje_activos:.1f}%", 0, 1)
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Usuarios inactivos: {usuarios_inactivos}", 0, 0)
        porcentaje_inactivos = (usuarios_inactivos / len(usuarios)) * 100 if len(usuarios) > 0 else 0
        pdf.cell(80, 8, f"{porcentaje_inactivos:.1f}%", 0, 1)
        
        # Distribución por roles - verificar espacio nuevamente
        if pdf.h - pdf.get_y() < 80 and roles:  # Si no hay suficiente espacio para la tabla de roles
            pdf.add_page()
            
        if roles:
            pdf.ln(10)
            pdf.crear_seccion("DISTRIBUCIÓN POR ROLES")
            pdf.ln(5)
            
            # Tabla de roles - centrada en la página
            ancho_tabla = 120
            
            # Encabezados de tabla
            pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Arial", "B", 10)
            
            pdf.set_x((pdf.w - ancho_tabla)/2)
            pdf.cell(80, 8, "Rol", 1, 0, "C", True)
            pdf.cell(40, 8, "Cantidad", 1, 1, "C", True)
            pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
            pdf.set_font("Arial", "", 10)
            
            # Filas con colores alternados
            for idx, (rol, cantidad) in enumerate(roles.items()):
                pdf.set_x((pdf.w - ancho_tabla)/2)
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
                    
                pdf.cell(80, 7, rol, 1, 0, "L", True)
                pdf.cell(40, 7, str(cantidad), 1, 1, "C", True)
            
            # Fecha de generación
            pdf.ln(10)
            pdf.set_x(pdf.w/2 - 60)
            pdf.set_font("Arial", "I", 8)
            pdf.cell(120, 10, f"Reporte generado por {current_user.nombre_usuario} el {fecha_generacion_str} a las {hora_generacion_str}", 0, 1, 'C')
    else:
        # Mensaje cuando no hay registros
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, "No hay usuarios registrados en el sistema.", 1, 1, "C", True)

    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_usuarios.pdf'
    return response