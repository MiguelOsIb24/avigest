"""
Módulo de generación de reportes generales en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes completos
que abarcan diferentes áreas del sistema: inventario, gestión, operativo y global.

Autor: Alejandro Salguero T
Fecha: 2025-05-21
"""

from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required, current_user
from avigest.models import Lote, Inventario, Mortalidad, PesoPromedio, Enfermedades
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
        self.cell(50, 8, str(lote.codigo), 0, 1)
        
        self.set_xy(col1_x, self.get_y())
        self.cell(40, 8, "Fecha Ingreso:", 0, 0)
        fecha_ingreso = lote.fecha_ingreso.strftime('%d/%m/%Y') if hasattr(lote.fecha_ingreso, 'strftime') else str(lote.fecha_ingreso)
        self.cell(50, 8, fecha_ingreso, 0, 1)
        
        # Columna 2
        self.set_xy(col2_x, self.get_y() - 16)  # Alinear con primera fila de columna 1
        self.cell(40, 8, "Cantidad Aves:", 0, 0)
        self.cell(50, 8, f"{lote.cantidad_aves:,}".replace(',', '.'), 0, 1)
        
        # Verificar si hay un atributo de descripción en lugar de estado
        self.set_xy(col2_x, self.get_y())
        if hasattr(lote, 'descripcion') and lote.descripcion:
            self.cell(40, 8, "Descripción:", 0, 0)
            # Si la descripción es muy larga, cortarla
            descripcion = str(lote.descripcion)
            if len(descripcion) > 20:
                descripcion = descripcion[:20] + "..."
            self.cell(50, 8, descripcion, 0, 1)
        else:
            # Si no hay descripción, mostrar otra información
            self.cell(40, 8, "Tipo:", 0, 0)
            tipo = getattr(lote, 'tipo', 'No especificado')
            self.cell(50, 8, str(tipo), 0, 1)
        
        # Espacio después de la cabecera
        self.ln(5)
        

reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/general')

@reporte_general_bp.route('/inventario', methods=['GET'])
@login_required
def reporte_general_inventario():
    """
    Genera un reporte de inventario general que incluye alimentos, medicamentos y suministros.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    # Capturar fecha y hora de generación
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    
    # Crear instancia de PDF mejorado
    pdf = PDFReporteBase("Reporte General de Inventario", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Información general del reporte
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 40, 'F')
    
    # Contenido del cuadro informativo
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.cell(0, 8, "INFORMACIÓN GENERAL DE INVENTARIO", 0, 1)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    # Contar elementos de inventario
    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    medicamentos = Inventario.query.filter_by(tipo='medicamentos').all()
    suministros = Inventario.query.filter_by(tipo='suministros').all()
    
    # Recolectar todos los productos
    todos_productos = alimentos + medicamentos + suministros
    
    pdf.set_x(30)
    pdf.cell(0, 8, f"Total de productos en inventario: {len(todos_productos)}", 0, 1)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Tipos de productos: Alimentos ({len(alimentos)}), Medicamentos ({len(medicamentos)}), Suministros ({len(suministros)})", 0, 1)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Fecha de generación: {fecha_generacion_str}", 0, 1)
    
    pdf.ln(10)
    
    # Renderizar tablas de inventario
    render_tabla_inventario(pdf, alimentos, "ALIMENTOS")
    render_tabla_inventario(pdf, medicamentos, "MEDICAMENTOS")
    render_tabla_inventario(pdf, suministros, "SUMINISTROS")
    
    # Agregar resumen al final
    if pdf.h - pdf.get_y() < 60:  # Si no hay suficiente espacio
        pdf.add_page()
    
    pdf.crear_seccion("RESUMEN DE INVENTARIO")
    pdf.ln(5)
    
    # Cuadro de resumen
    resumen_y = pdf.get_y()
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.rect(30, resumen_y, pdf.w - 60, 50, 'F')
    
    # Texto de resumen
    pdf.set_xy(40, resumen_y + 7)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.cell(pdf.w - 80, 8, f"Estado General del Inventario", 0, 1)
    
    # Mostrar resumen con estadísticas
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    
    pdf.set_x(40)
    pdf.cell(80, 8, f"- Total de productos en inventario: {len(todos_productos)}", 0, 1)
    
    # Calcular cantidades totales por categoría
    def calcular_cantidad_total(productos, attr_name='cantidad_disponible'):
        total = 0
        for p in productos:
            if hasattr(p, attr_name) and getattr(p, attr_name) is not None:
                total += getattr(p, attr_name)
        return total
    
    cantidad_alimentos = calcular_cantidad_total(alimentos)
    cantidad_medicamentos = calcular_cantidad_total(medicamentos)
    cantidad_suministros = calcular_cantidad_total(suministros)
    
    pdf.set_x(40)
    pdf.cell(0, 8, f"- Alimentos: {len(alimentos)} tipos, {cantidad_alimentos} unidades disponibles", 0, 1)
    
    pdf.set_x(40)
    pdf.cell(0, 8, f"- Medicamentos: {len(medicamentos)} tipos, {cantidad_medicamentos} unidades disponibles", 0, 1)
    
    pdf.set_x(40)
    pdf.cell(0, 8, f"- Suministros: {len(suministros)} tipos, {cantidad_suministros} unidades disponibles", 0, 1)
    
    # Fecha de generación
    pdf.ln(5)
    pdf.set_x(40)
    pdf.set_font("Arial", "I", 8)
    pdf.cell(0, 10, f"Reporte generado por {current_user.nombre_usuario} el {fecha_generacion_str} a las {fecha_hora_generacion.strftime('%H:%M')}", 0, 1)
    
    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_inventario.pdf'
    return response

def render_tabla_inventario(pdf, productos, titulo):
    """
    Renderiza una tabla de productos de inventario en el PDF.
    
    Parámetros:
        pdf: Instancia de PDFReporteBase
        productos: Lista de productos de inventario
        titulo: Título de la sección
    """
    # Si no hay espacio suficiente, agregar nueva página
    if pdf.get_y() > pdf.h - 60:
        pdf.add_page()
    
    # Crear sección con título
    pdf.crear_seccion(titulo)
    
    # Calcular el ancho total disponible
    ancho_disponible = pdf.w - pdf.l_margin - pdf.r_margin
    
    # Definir anchos de columna con proporciones ajustadas para incluir las nuevas columnas
    col_widths = [
        ancho_disponible * 0.25,  # Nombre: 25% del espacio
        ancho_disponible * 0.16,  # Cantidad Inicial: 12%
        ancho_disponible * 0.16,  # Cantidad Disponible: 12% 
        ancho_disponible * 0.10,  # Unidad: 12%
        ancho_disponible * 0.33,  # Observaciones: 39%
    ]
    
    # Encabezados de tabla
    pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    
    pdf.cell(col_widths[0], 8, "Nombre", 1, 0, "C", True)
    pdf.cell(col_widths[1], 8, "Cantidad Inicial", 1, 0, "C", True)
    pdf.cell(col_widths[2], 8, "Cantidad Disp.", 1, 0, "C", True)
    pdf.cell(col_widths[3], 8, "Unidad", 1, 0, "C", True)
    pdf.cell(col_widths[4], 8, "Observaciones", 1, 1, "C", True)
    
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 9)
    
    if productos:
        # Posibles nombres de atributos
        posibles_atributos = {
            'inicial': ['cantidad_inicial', 'stock_inicial', 'inicial'],
            'disponible': ['cantidad_disponible', 'stock_actual', 'disponible', 'cantidad']
        }
        
        # Verificar qué atributos tienen los productos
        atributos_encontrados = {
            'inicial': None,
            'disponible': None
        }
        
        if productos:
            primer_producto = productos[0]
            # Buscar los atributos correctos
            for tipo, posibles in posibles_atributos.items():
                for attr in posibles:
                    if hasattr(primer_producto, attr):
                        atributos_encontrados[tipo] = attr
                        break
        
        for idx, producto in enumerate(productos):
            # Alternar colores para las filas
            if idx % 2 == 0:
                pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                fill = True
            else:
                pdf.set_fill_color(255, 255, 255)
                fill = True
            
            # Preparar datos de manera segura
            nombre = getattr(producto, 'nombre', 'Sin nombre')
            
            # Obtener cantidad inicial
            cantidad_inicial = "N/A"
            if atributos_encontrados['inicial'] and hasattr(producto, atributos_encontrados['inicial']):
                valor = getattr(producto, atributos_encontrados['inicial'])
                if valor is not None:
                    cantidad_inicial = str(valor)
            
            # Obtener cantidad disponible
            cantidad_disponible = "N/A"
            if atributos_encontrados['disponible'] and hasattr(producto, atributos_encontrados['disponible']):
                valor = getattr(producto, atributos_encontrados['disponible'])
                if valor is not None:
                    cantidad_disponible = str(valor)
                
            unidad = getattr(producto, 'unidad', 'N/A')
            obs = getattr(producto, 'observaciones', '') or 'No hay observaciones'
            
            # Calcular altura de fila basada en el contenido
            line_height = 7
            n_lines_nombre = max(1, int(pdf.get_string_width(nombre) / (col_widths[0] - 2)) + 1)
            n_lines_inicial = max(1, int(pdf.get_string_width(cantidad_inicial) / (col_widths[1] - 2)) + 1)
            n_lines_disponible = max(1, int(pdf.get_string_width(cantidad_disponible) / (col_widths[2] - 2)) + 1)
            n_lines_unidad = max(1, int(pdf.get_string_width(unidad) / (col_widths[3] - 2)) + 1)
            n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[4] - 2)) + 1)
            
            max_lines = max(n_lines_nombre, n_lines_inicial, n_lines_disponible, n_lines_unidad, n_lines_obs)
            row_height = line_height * max_lines
            
            # Verificar si se necesita una nueva página
            if pdf.get_y() + row_height > pdf.h - 40:
                pdf.add_page()
                # Repetir encabezados de tabla
                pdf.crear_seccion(f"{titulo} (CONTINUACIÓN)")
                pdf.set_fill_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
                pdf.set_text_color(255, 255, 255)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(col_widths[0], 8, "Nombre", 1, 0, "C", True)
                pdf.cell(col_widths[1], 8, "Cantidad Inicial", 1, 0, "C", True)
                pdf.cell(col_widths[2], 8, "Cantidad Disp.", 1, 0, "C", True)
                pdf.cell(col_widths[3], 8, "Unidad", 1, 0, "C", True)
                pdf.cell(col_widths[4], 8, "Observaciones", 1, 1, "C", True)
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
            
            # Nombre del producto
            pdf.multi_cell(col_widths[0], row_height / n_lines_nombre, nombre, border=1, align='L', fill=fill)
            x_new = x_start + col_widths[0]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad Inicial
            pdf.multi_cell(col_widths[1], row_height / n_lines_inicial, cantidad_inicial, border=1, align='C', fill=fill)
            x_new += col_widths[1]
            pdf.set_xy(x_new, y_start)
            
            # Cantidad Disponible
            pdf.multi_cell(col_widths[2], row_height / n_lines_disponible, cantidad_disponible, border=1, align='C', fill=fill)
            x_new += col_widths[2]
            pdf.set_xy(x_new, y_start)
            
            # Unidad
            pdf.multi_cell(col_widths[3], row_height / n_lines_unidad, unidad, border=1, align='C', fill=fill)
            x_new += col_widths[3]
            pdf.set_xy(x_new, y_start)
            
            # Observaciones
            pdf.multi_cell(col_widths[4], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
            
            pdf.set_xy(pdf.l_margin, y_start + row_height)
        
        # Calcular totales para esta categoría de forma segura
        cantidad_disponible_total = 0
        if atributos_encontrados['disponible']:
            for p in productos:
                if hasattr(p, atributos_encontrados['disponible']):
                    valor = getattr(p, atributos_encontrados['disponible'])
                    if valor is not None and isinstance(valor, (int, float)):
                        cantidad_disponible_total += valor
        
        # Mostrar resumen de la categoría
        pdf.ln(5)
        pdf.set_font("Arial", "B", 10)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(0, 8, f"Total {titulo.lower()}: {len(productos)} productos, {cantidad_disponible_total} unidades disponibles", 0, 1)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        pdf.set_font("Arial", "", 9)
    else:
        # Mensaje cuando no hay productos
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.cell(0, 10, f"No hay {titulo.lower()} registrados en el inventario.", 1, 1, "C", True)
    
    pdf.ln(10)  # Espacio adicional después de la tabla
    
@reporte_general_bp.route('/gestion', methods=['GET'])
@login_required
def reporte_general_modulo_gestion():
    """
    Genera un reporte general del módulo de gestión que incluye información
    de lotes, mortalidad, peso promedio y enfermedades.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    lotes = Lote.query.all()
    
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase("Reporte General del Módulo de Gestión", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Información general del reporte
    pdf.set_fill_color(*pdf.color_terciario)
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 40, 'F')
    
    # Contenido del cuadro informativo
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    pdf.cell(0, 8, "INFORMACIÓN GENERAL", 0, 1)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(*pdf.color_texto)
    
    pdf.set_x(30)
    pdf.cell(0, 8, f"Total de lotes: {len(lotes)}", 0, 1)
    total_aves = sum(lote.cantidad_aves for lote in lotes if hasattr(lote, 'cantidad_aves') and lote.cantidad_aves)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Total de aves: {total_aves:,}".replace(',', '.'), 0, 1)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y')}", 0, 1)
    
    
    
    pdf.ln(10)

    # Procesar cada lote
    for lote in lotes:
        # Si llegamos hacia el final de la página, agregamos una nueva
        if pdf.get_y() > pdf.h - 60:
            pdf.add_page()
            
        # Crear cabecera para el lote
        pdf.crear_cabecera_lote(lote)
        
        # Mortalidad (tabla)
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_decesos = sum(registro.numero_decesos for registro in mortalidad)
        
        # Crear sección de mortalidad
        pdf.crear_seccion(f"MORTALIDAD (Total decesos: {total_decesos})")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        col_widths = [30, 30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30 - 30]
        
        pdf.cell(col_widths[0], 8, "Fecha", 1, 0, "C", True)
        pdf.cell(col_widths[1], 8, "Decesos", 1, 0, "C", True)
        pdf.cell(col_widths[2], 8, "Peso Promedio", 1, 0, "C", True)
        pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if mortalidad:
            for idx, registro in enumerate(mortalidad):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                fecha = registro.fecha.strftime('%d/%m/%Y') if hasattr(registro.fecha, 'strftime') else str(registro.fecha)
                decesos = str(registro.numero_decesos)
                peso = str(registro.peso_promedio or 'N/A') + " kg"
                obs = registro.observaciones or 'No hay observaciones'
                
                # Calcular altura de fila basada en el contenido
                line_height = 7
                n_lines_fecha = max(1, int(pdf.get_string_width(fecha) / (col_widths[0] - 2)) + 1)
                n_lines_decesos = max(1, int(pdf.get_string_width(decesos) / (col_widths[1] - 2)) + 1)
                n_lines_peso = max(1, int(pdf.get_string_width(peso) / (col_widths[2] - 2)) + 1)
                n_lines_obs = max(1, int(pdf.get_string_width(obs) / (col_widths[3] - 2)) + 1)
                max_lines = max(n_lines_fecha, n_lines_decesos, n_lines_peso, n_lines_obs)
                row_height = line_height * max_lines
                
                # Verificar si se necesita una nueva página
                if pdf.get_y() + row_height > pdf.h - 40:
                    pdf.add_page()
                    # Repetir encabezados de tabla
                    pdf.crear_seccion(f"MORTALIDAD (CONTINUACIÓN)")
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths[0], 8, "Fecha", 1, 0, "C", True)
                    pdf.cell(col_widths[1], 8, "Decesos", 1, 0, "C", True)
                    pdf.cell(col_widths[2], 8, "Peso Promedio", 1, 0, "C", True)
                    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
                x_start = pdf.get_x()
                y_start = pdf.get_y()
                pdf.multi_cell(col_widths[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
                x_new = x_start + col_widths[0]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths[1], row_height / n_lines_decesos, decesos, border=1, align='C', fill=fill)
                x_new += col_widths[1]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths[2], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
                x_new += col_widths[2]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths[3], row_height / n_lines_obs, obs, border=1, align='L', fill=fill)
                pdf.set_xy(pdf.l_margin, y_start + row_height)
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de mortalidad para este lote.", 1, 1, "C", True)
        
        pdf.ln(6)  # Espacio adicional después de la tabla

        # Peso Promedio (tabla)
        pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
        
        # Crear sección de peso promedio
        pdf.crear_seccion("PESO PROMEDIO")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        col_widths_peso = [30, 30, pdf.w - pdf.l_margin - pdf.r_margin - 30 - 30]
        
        pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
        pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
        pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if pesos:
            for idx, p in enumerate(pesos):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                fecha = p.fecha_registro.strftime('%d/%m/%Y')
                peso = f"{p.peso_promedio} kg"
                responsable = p.responsable or 'No especificado'
                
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
                    pdf.crear_seccion("PESO PROMEDIO (CONTINUACIÓN)")
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths_peso[0], 8, "Fecha", 1, 0, "C", True)
                    pdf.cell(col_widths_peso[1], 8, "Peso", 1, 0, "C", True)
                    pdf.cell(col_widths_peso[2], 8, "Responsable", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
                x_start = pdf.get_x()
                y_start = pdf.get_y()
                pdf.multi_cell(col_widths_peso[0], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
                x_new = x_start + col_widths_peso[0]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths_peso[1], row_height / n_lines_peso, peso, border=1, align='C', fill=fill)
                x_new += col_widths_peso[1]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths_peso[2], row_height / n_lines_resp, responsable, border=1, align='L', fill=fill)
                pdf.set_xy(pdf.l_margin, y_start + row_height)
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de peso promedio para este lote.", 1, 1, "C", True)
        
        pdf.ln(6)  # Espacio adicional después de la tabla

        # Enfermedades (tabla)
        enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).all()
        
        # Crear sección de enfermedades
        pdf.crear_seccion("ENFERMEDADES")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        col_widths_enf = [35, 45, 60, pdf.w - pdf.l_margin - pdf.r_margin - 35 - 45 - 60]
        
        pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
        pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
        pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
        pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if enfermedades:
            for idx, enf in enumerate(enfermedades):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                enfermedad = enf.enfermedad
                sintomas = enf.sintomas
                acciones = enf.acciones_correctivas or 'No registradas'
                fecha = enf.fecha.strftime('%d/%m/%Y') if hasattr(enf.fecha, 'strftime') else str(enf.fecha)
                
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
                    pdf.crear_seccion("ENFERMEDADES (CONTINUACIÓN)")
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths_enf[0], 8, "Enfermedad", 1, 0, "C", True)
                    pdf.cell(col_widths_enf[1], 8, "Síntomas", 1, 0, "C", True)
                    pdf.cell(col_widths_enf[2], 8, "Acciones Correctivas", 1, 0, "C", True)
                    pdf.cell(col_widths_enf[3], 8, "Fecha", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
                x_start = pdf.get_x()
                y_start = pdf.get_y()
                
                # Destacar enfermedades graves
                enfermedades_graves = ["influenza aviar", "newcastle", "bronquitis infecciosa", "salmonella"]
                if any(grave in enfermedad.lower() for grave in enfermedades_graves):
                    pdf.set_text_color(200, 0, 0)  # Rojo para enfermedades graves
                
                pdf.multi_cell(col_widths_enf[0], row_height / n_lines_enfermedad, enfermedad, border=1, align='L', fill=fill)
                pdf.set_text_color(*pdf.color_texto)  # Restaurar color normal
                
                x_new = x_start + col_widths_enf[0]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths_enf[1], row_height / n_lines_sintomas, sintomas, border=1, align='L', fill=fill)
                x_new += col_widths_enf[1]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths_enf[2], row_height / n_lines_acciones, acciones, border=1, align='L', fill=fill)
                x_new += col_widths_enf[2]
                pdf.set_xy(x_new, y_start)
                pdf.multi_cell(col_widths_enf[3], row_height / n_lines_fecha, fecha, border=1, align='C', fill=fill)
                pdf.set_xy(pdf.l_margin, y_start + row_height)
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de enfermedades para este lote.", 1, 1, "C", True)
        
        pdf.ln(15)  # Espacio adicional después del último lote
        
        # Si no es el último lote, agregar un separador
        if lote != lotes[-1]:
            pdf.set_draw_color(*pdf.color_secundario)
            pdf.line(pdf.l_margin, pdf.get_y() - 10, pdf.w - pdf.l_margin, pdf.get_y() - 10)

    # Generar el PDF y enviarlo como respuesta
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
    """
    Genera un reporte general del módulo operativo que incluye información
    de medicación, alimentación y suministros por lote.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    from avigest.models import Asignaciones

    lotes = Lote.query.all()
    
    # Crear instancia de PDF mejorado
    pdf = PDFReporteBase("Reporte General del Módulo Operativo", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Información general del reporte
    pdf.set_fill_color(*pdf.color_terciario)
    pdf.rect(20, pdf.get_y(), pdf.w - 40, 40, 'F')
    
    # Contenido del cuadro informativo
    pdf.set_xy(30, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(*pdf.color_primario)
    pdf.cell(0, 8, "INFORMACIÓN GENERAL", 0, 1)
    
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(*pdf.color_texto)
    
    # Calcular resumen de asignaciones
    total_medicaciones = Asignaciones.query.join(Inventario).filter(Inventario.tipo == 'medicamentos').count()
    total_alimentacion = Asignaciones.query.join(Inventario).filter(Inventario.tipo == 'alimentacion').count()
    total_suministros = Asignaciones.query.join(Inventario).filter(Inventario.tipo == 'suministros').count()
    
    pdf.set_x(30)
    pdf.cell(0, 8, f"Total de lotes: {len(lotes)}", 0, 1)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Total de asignaciones operativas: {total_medicaciones + total_alimentacion + total_suministros}", 0, 1)
    pdf.set_x(30)
    pdf.cell(0, 8, f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y')}", 0, 1)
    
    pdf.ln(10)

    # Procesar cada lote
    for lote in lotes:
        # Si llegamos hacia el final de la página, agregamos una nueva
        if pdf.get_y() > pdf.h - 60:
            pdf.add_page()
            
        # Crear cabecera para el lote
        pdf.crear_cabecera_lote(lote)
        
        # Medicación (tabla)
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        
        # Crear sección de medicación
        pdf.crear_seccion("MEDICACIÓN ASIGNADA")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        col_widths = [60, 35, 30, pdf.w - pdf.l_margin - pdf.r_margin - 60 - 35 - 30]
        
        pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
        pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
        pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
        pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if medicaciones:
            for idx, m in enumerate(medicaciones):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                producto = m.inventario.nombre
                fecha = m.fecha_asignacion.strftime('%d/%m/%Y')
                cantidad = f"{m.cantidad_asignada} {m.inventario.unidad}"
                obs = m.observaciones if m.observaciones else 'No hay observaciones'
                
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
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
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
            
            # Mostrar resumen de medicación
            pdf.ln(5)
            pdf.set_font("Arial", "B", 10)
            pdf.set_text_color(*pdf.color_primario)
            pdf.cell(0, 8, f"Total de medicaciones asignadas: {len(medicaciones)}", 0, 1)
            pdf.set_text_color(*pdf.color_texto)
            pdf.set_font("Arial", "", 9)
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de medicación para este lote.", 1, 1, "C", True)
        
        pdf.ln(8)  # Espacio adicional después de la tabla

        # Alimentación (tabla)
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        
        # Crear sección de alimentación
        pdf.crear_seccion("ALIMENTACIÓN ASIGNADA")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
        pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
        pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
        pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if alimentaciones:
            # Variables para análisis
            total_alimento = 0
            alimentos_por_tipo = {}
            
            for idx, a in enumerate(alimentaciones):
                # Acumular datos para análisis
                total_alimento += a.cantidad_asignada
                if a.inventario.nombre in alimentos_por_tipo:
                    alimentos_por_tipo[a.inventario.nombre] += a.cantidad_asignada
                else:
                    alimentos_por_tipo[a.inventario.nombre] = a.cantidad_asignada
                
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                producto = a.inventario.nombre
                fecha = a.fecha_asignacion.strftime('%d/%m/%Y')
                cantidad = f"{a.cantidad_asignada} {a.inventario.unidad}"
                obs = a.observaciones if a.observaciones else 'No hay observaciones'
                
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
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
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
            
            # Mostrar resumen de alimentación
            pdf.ln(5)
            pdf.set_font("Arial", "B", 10)
            pdf.set_text_color(*pdf.color_primario)
            pdf.cell(0, 8, f"Total de alimento asignado: {total_alimento} kg", 0, 1)
            
            # Mostrar distribución por tipo de alimento si hay más de uno
            if len(alimentos_por_tipo) > 1:
                pdf.ln(2)
                pdf.set_font("Arial", "B", 10)
                pdf.cell(0, 8, "Distribución por tipo de alimento:", 0, 1)
                pdf.set_font("Arial", "", 9)
                pdf.set_text_color(*pdf.color_texto)
                
                for alimento, cantidad in alimentos_por_tipo.items():
                    pdf.cell(80, 6, f"- {alimento}:", 0, 0)
                    pdf.cell(0, 6, f"{cantidad} kg ({(cantidad/total_alimento*100):.1f}%)", 0, 1)
            
            pdf.set_text_color(*pdf.color_texto)
            pdf.set_font("Arial", "", 9)
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de alimentación para este lote.", 1, 1, "C", True)
        
        pdf.ln(8)  # Espacio adicional después de la tabla

        # Suministros (tabla)
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        
        # Crear sección de suministros
        pdf.crear_seccion("SUMINISTROS ASIGNADOS")
        
        # Encabezados de tabla
        pdf.set_fill_color(*pdf.color_primario)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        
        pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
        pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
        pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
        pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
        pdf.set_text_color(*pdf.color_texto)
        pdf.set_font("Arial", "", 9)
        
        if suministros:
            for idx, s in enumerate(suministros):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(*pdf.color_terciario)
                    fill = True
                else:
                    pdf.set_fill_color(255, 255, 255)
                    fill = True
                
                producto = s.inventario.nombre
                fecha = s.fecha_asignacion.strftime('%d/%m/%Y')
                cantidad = f"{s.cantidad_asignada} {s.inventario.unidad}"
                obs = s.observaciones if s.observaciones else 'No hay observaciones'
                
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
                    pdf.set_fill_color(*pdf.color_primario)
                    pdf.set_text_color(255, 255, 255)
                    pdf.set_font("Arial", "B", 10)
                    pdf.cell(col_widths[0], 8, "Producto", 1, 0, "C", True)
                    pdf.cell(col_widths[1], 8, "Fecha", 1, 0, "C", True)
                    pdf.cell(col_widths[2], 8, "Cantidad", 1, 0, "C", True)
                    pdf.cell(col_widths[3], 8, "Observaciones", 1, 1, "C", True)
                    pdf.set_text_color(*pdf.color_texto)
                    pdf.set_font("Arial", "", 9)
                    
                    # Restaurar color de fila alternado
                    if idx % 2 == 0:
                        pdf.set_fill_color(*pdf.color_terciario)
                    else:
                        pdf.set_fill_color(255, 255, 255)
                
                # Dibujar celdas con colores alternados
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
        else:
            # Mensaje de no hay registros mejorado
            pdf.set_fill_color(*pdf.color_terciario)
            pdf.cell(0, 10, "No hay registros de suministros para este lote.", 1, 1, "C", True)
        
        pdf.ln(15)  # Espacio adicional después del último lote
        
        # Si no es el último lote, agregar un separador
        if lote != lotes[-1]:
            pdf.set_draw_color(*pdf.color_secundario)
            pdf.line(pdf.l_margin, pdf.get_y() - 10, pdf.w - pdf.l_margin, pdf.get_y() - 10)

    # Generar el PDF y enviarlo como respuesta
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
    """
    Genera un reporte global completo de todos los lotes con información
    detallada de cada aspecto.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    from avigest.models import Asignaciones

    lotes = Lote.query.all()

    # Capturar fecha y hora de generación una sola vez
    fecha_hora_generacion = datetime.now()
    fecha_generacion_str = fecha_hora_generacion.strftime('%d/%m/%Y')
    fecha_hora_str = fecha_hora_generacion.strftime('%d/%m/%Y %H:%M')
    
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase("Reporte Global Completo de Lotes", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Información general del reporte
    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
    pdf.set_draw_color(pdf.color_secundario[0], pdf.color_secundario[1], pdf.color_secundario[2])
    pdf.rect(10, pdf.get_y(), pdf.w - 20, 35, 'FD')
    
    # Contenido del cuadro informativo
    pdf.set_xy(15, pdf.get_y() + 5)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.cell(40, 7, "INFORMACIÓN GENERAL", 0, 2)
    pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
    pdf.set_font("Arial", "", 10)
    
    pdf.set_x(15)
    pdf.cell(0, 7, f"Total de lotes: {len(lotes)}", 0, 1)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Fecha de generación: {fecha_generacion_str}", 0, 1)
    pdf.set_x(15)
    pdf.cell(0, 7, f"Este reporte incluye información completa de gestión y operación.", 0, 1)
    
    pdf.ln(10)

    # Procesar cada lote
    for lote in lotes:
        # Verificar si hay espacio para este lote o si necesitamos nueva página
        if pdf.get_y() + 60 > pdf.h - 30:  # 60 es una estimación del espacio mínimo necesario
            pdf.add_page()

        # Usar el método crear_cabecera_lote para mantener consistencia
        pdf.crear_cabecera_lote(lote)
        
        # SECCIÓN: ASIGNACIONES DE ALIMENTACIÓN
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        
        pdf.crear_seccion("ALIMENTACIÓN")
        
        # Calcular el ancho total disponible
        ancho_disponible = pdf.w - pdf.l_margin - pdf.r_margin
        
        # Definir anchos de columna con proporciones más adecuadas
        col_widths = [
            ancho_disponible * 0.25,  # Producto: 25%
            ancho_disponible * 0.20,  # Fecha: 20%
            ancho_disponible * 0.15,  # Cantidad: 15%
            ancho_disponible * 0.40,  # Observaciones: 40%
        ]
        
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
            for idx, a in enumerate(alimentaciones):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
                fill = True
                
                # Preparar datos de manera segura
                producto = getattr(a.inventario, 'nombre', 'N/A')
                
                # Formato de fecha con manejo seguro
                if hasattr(a, 'fecha_asignacion') and a.fecha_asignacion:
                    if hasattr(a.fecha_asignacion, 'strftime'):
                        fecha = a.fecha_asignacion.strftime('%d/%m/%Y')
                    else:
                        fecha = str(a.fecha_asignacion)
                else:
                    fecha = "N/A"
                
                # Formato de cantidad con manejo seguro
                if hasattr(a, 'cantidad_asignada') and a.cantidad_asignada is not None:
                    cantidad = f"{a.cantidad_asignada}"
                    if hasattr(a.inventario, 'unidad') and a.inventario.unidad:
                        cantidad += f" {a.inventario.unidad}"
                else:
                    cantidad = "N/A"
                
                obs = getattr(a, 'observaciones', '') or 'No hay observaciones'
                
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
                    pdf.crear_seccion("ALIMENTACIÓN (CONTINUACIÓN)")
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
            # Mensaje cuando no hay registros
            pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
            pdf.cell(0, 10, "No hay registros de alimentación para este lote.", 1, 1, "C", True)
        
        pdf.ln(6)  # Espacio adicional después de la tabla
        
        # SECCIÓN: MEDICACIÓN
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        
        # Verificar si hay espacio suficiente para la nueva sección
        if pdf.get_y() + 60 > pdf.h - 30:
            pdf.add_page()
            
        pdf.crear_seccion("MEDICACIÓN")
        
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
            for idx, m in enumerate(medicaciones):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
                fill = True
                
                # Preparar datos de manera segura
                producto = getattr(m.inventario, 'nombre', 'N/A')
                
                # Formato de fecha con manejo seguro
                if hasattr(a, 'fecha_asignacion') and a.fecha_asignacion:
                    if hasattr(a.fecha_asignacion, 'strftime'):
                        fecha = a.fecha_asignacion.strftime('%d/%m/%Y')
                    else:
                        fecha = str(a.fecha_asignacion)
                else:
                    fecha = "N/A"
                
                # Formato de cantidad con manejo seguro
                if hasattr(m, 'cantidad_asignada') and m.cantidad_asignada is not None:
                    cantidad = f"{m.cantidad_asignada}"
                    if hasattr(m.inventario, 'unidad') and m.inventario.unidad:
                        cantidad += f" {m.inventario.unidad}"
                else:
                    cantidad = "N/A"
                
                obs = getattr(m, 'observaciones', '') or 'No hay observaciones'
                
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
                    pdf.crear_seccion("MEDICACIÓN (CONTINUACIÓN)")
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
            # Mensaje cuando no hay registros
            pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
            pdf.cell(0, 10, "No hay registros de medicación para este lote.", 1, 1, "C", True)
            
        pdf.ln(6)  # Espacio adicional después de la tabla
        
        # SECCIÓN: MORTALIDAD
        # Verificar si hay espacio suficiente para la nueva sección
        if pdf.get_y() + 60 > pdf.h - 30:
            pdf.add_page()
            
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        
        # Calcular total de decesos con manejo seguro de atributos
        total_decesos = 0
        for registro in mortalidad:
            if hasattr(registro, 'numero_decesos'):
                total_decesos += registro.numero_decesos
        
        pdf.crear_seccion(f"MORTALIDAD (Total decesos: {total_decesos})")
        
        # Redefinir anchos de columna para la tabla de mortalidad
        col_widths_mort = [
            ancho_disponible * 0.20,  # Fecha: 20%
            ancho_disponible * 0.15,  # Decesos: 15%
            ancho_disponible * 0.20,  # Peso Promedio: 20%
            ancho_disponible * 0.45,  # Observaciones: 45%
        ]
        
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
            for idx, registro in enumerate(mortalidad):
                # Alternar colores para las filas
                if idx % 2 == 0:
                    pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
                else:
                    pdf.set_fill_color(255, 255, 255)
                fill = True
                
                # Preparar datos con manejo seguro de atributos
                # Formato de fecha
                if hasattr(registro, 'fecha') and registro.fecha:
                    if hasattr(registro.fecha, 'strftime'):
                        fecha = registro.fecha.strftime('%d/%m/%Y')
                    else:
                        fecha = str(registro.fecha)
                else:
                    fecha = "N/A"
                
                # Decesos
                decesos = str(getattr(registro, 'numero_decesos', 'N/A'))
                
                # Peso promedio
                if hasattr(registro, 'peso_promedio') and registro.peso_promedio is not None:
                    peso = f"{registro.peso_promedio} kg"
                else:
                    peso = "N/A"
                
                # Observaciones
                obs = getattr(registro, 'observaciones', '') or 'No hay observaciones'
                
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
                    pdf.crear_seccion("MORTALIDAD (CONTINUACIÓN)")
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
                
                # Dibujar celdas con colores alternados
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
            pdf.cell(0, 10, "No hay registros de mortalidad para este lote.", 1, 1, "C", True)
        
        # Línea separadora entre lotes
        pdf.ln(10)
        pdf.set_draw_color(pdf.color_secundario[0], pdf.color_secundario[1], pdf.color_secundario[2])
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
        pdf.ln(8)
    
    # Resumen final después de todos los lotes
    if len(lotes) > 1:  # Solo si hay más de un lote
        # Verificar si hay espacio para el resumen o si necesitamos nueva página
        if pdf.get_y() + 60 > pdf.h - 30:
            pdf.add_page()
            
        pdf.crear_seccion("RESUMEN GENERAL")
        pdf.ln(5)
        
        # Cuadro de resumen
        resumen_y = pdf.get_y()
        pdf.set_fill_color(pdf.color_terciario[0], pdf.color_terciario[1], pdf.color_terciario[2])
        pdf.rect(30, resumen_y, pdf.w - 60, 50, 'F')
        
        # Texto de resumen
        pdf.set_xy(40, resumen_y + 7)
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(pdf.color_primario[0], pdf.color_primario[1], pdf.color_primario[2])
        pdf.cell(pdf.w - 80, 8, f"Resumen de Lotes", 0, 1)
        
        # Mostrar resumen con estadísticas
        pdf.set_font("Arial", "", 10)
        pdf.set_text_color(pdf.color_texto[0], pdf.color_texto[1], pdf.color_texto[2])
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de lotes: {len(lotes)}", 0, 1)
        
        # Calcular totales
        total_aves = sum(lote.cantidad_aves for lote in lotes if hasattr(lote, 'cantidad_aves'))
        
        pdf.set_x(40)
        pdf.cell(80, 8, f"- Total de aves: {total_aves:,}".replace(',', '.'), 0, 1)
        
        # Fecha de generación
        pdf.ln(5)
        pdf.set_x(40)
        pdf.set_font("Arial", "I", 8)
        pdf.cell(0, 10, f"Reporte generado por {current_user.nombre_usuario} el {datetime.now().strftime('%d/%m/%Y')} a las {datetime.now().strftime('%H:%M')}", 0, 1)
    
    # Generar el PDF y enviarlo como respuesta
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
    """
    Genera un reporte completo de todos los elementos del inventario.
    
    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.
    """
    # Crear instancia de PDF avanzado
    pdf = PDFReporteBase("Reporte General de Inventario Completo", fecha_hora_str=fecha_hora_str, fecha_generacion_str=fecha_generacion_str)
    pdf.alias_nb_pages()  # Para numeración de páginas
    pdf.add_page()
    
    # Renderizar tabla de inventario completa
    render_tabla_inventario(pdf, Inventario.query.all(), "Inventario General")
    
    # Generar el PDF y enviarlo como respuesta
    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_inventario_completo.pdf'
    return response