"""
Módulo de generación de reportes generales en formato PDF.

Este módulo contiene las rutas y lógica necesarias para generar reportes en PDF
que combinan información de diferentes módulos, como medicación, alimentación,
suministros, mortalidad y peso promedio.

Autor: [Tu Nombre]
Fecha: [Fecha Actual]
"""

from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario, Mortalidad, PesoPromedio
from avigest.routes.modulo_reportes.reporte_mortalidad import calcular_porcentaje_mortalidad

reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/reportes/general')


def verificar_margen(pdf, y):
    """
    Verifica si el margen inferior de la página ha sido alcanzado y realiza un salto de página si es necesario.

    Parámetros:
        pdf (Canvas): Objeto Canvas de ReportLab para la generación del PDF.
        y (int): Posición vertical actual en la página.

    Retorna:
        int: Nueva posición vertical después de verificar el margen.
    """
    if y < 50:  # Si el espacio es insuficiente
        pdf.showPage()  # Salto de página
        return 730  # Reiniciar la posición vertical
    return y


@reporte_general_bp.route('/', methods=['GET'])
@login_required
def generar_reporte_general():
    """
    Generar un reporte general en PDF que incluya información de todos los lotes.

    Retorna:
        Response: Archivo PDF generado como respuesta HTTP.

    Detalles:
        - El reporte incluye información de medicación, alimentación y suministros para cada lote.
        - Cada sección incluye detalles específicos de los registros asociados.
        - Si no hay registros para un lote, se indica en el reporte.
    """
    lotes = Lote.query.all()
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte General de Lotes")
    
    pdf.drawString(50, 750, "Reporte General de Lotes")
    y = 730

    for lote in lotes:
        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(50, y, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})")
        pdf.setFont("Helvetica", 12)
        
        y -= 20

        # Medicación
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        pdf.drawString(70, y, "Medicación:")
        y -= 20
        if medicaciones:
            for medicacion in medicaciones:
                pdf.drawString(70, y, f"- Producto: {medicacion.inventario.nombre}")
                y -= 20
                pdf.drawString(90, y, f"Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}")  
                y -= 20
                pdf.drawString(90, y, f"Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                y -= 20
                pdf.drawString(90, y, f"Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}")
                y -= 20             
                # Salto de página si el espacio es insuficiente
                y = verificar_margen(pdf, y)
        else:
            pdf.drawString(90, y, "No hay registros de medicación.")
            y -= 20
        y = verificar_margen(pdf, y)
            

        # Alimentación
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        pdf.drawString(70, y, "Alimentación:")
        y -= 20
        if alimentaciones:
                for alimento in alimentaciones:
                    pdf.drawString(70, y, f"- Producto: {alimento.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
                    y -= 20
                    y = verificar_margen(pdf, y)
        else:
            pdf.drawString(90, y, "No hay registros de alimentación.")
            y -= 20
        y = verificar_margen(pdf, y)
        
        # Suministros
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        pdf.drawString(70, y, "Suministros:")
        y -= 20
        if suministros:
            for suministro in suministros:
                pdf.drawString(70, y, f"- Producto: {suministro.inventario.nombre}")
                y -= 20
                pdf.drawString(90, y, f"Fecha de Asignación: {suministro.fecha_asignacion.strftime('%Y-%m-%d')}")
                y -= 20
                pdf.drawString(90, y, f"Cantidad asignada: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
                y -= 20
                pdf.drawString(90, y, f"Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}")
                y -= 20
                y = verificar_margen(pdf, y)
        else:
            pdf.drawString(70, y, "No hay registros de suministros.")
            y -= 20
        
        y = verificar_margen(pdf, y)

        y -= 10  # Espacio entre lotes

        if y < 50:  # Salto de página si el espacio es insuficiente
            pdf.showPage()
            y = 750

    pdf.save()
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_lotes.pdf'
    return response


# Función auxiliar para evitar repetir el código de impresión
def dibujar_item_inventario(pdf, item, y):
    pdf.drawString(70, y, f"- Nombre: {item.nombre}")
    y -= 20
    pdf.drawString(90, y, f"  Cantidad Disponible: {item.cantidad_disponible} {item.unidad}")
    y -= 20
    pdf.drawString(90, y, f"  Cantidad Total: {item.cantidad_inicial} {item.unidad}")
    y -= 20
    pdf.drawString(90, y, f"  Observaciones: {item.observaciones or 'N/A'}")
    y -= 20
    pdf.drawString(90, y, f"  Fecha de Ingreso: {item.fecha_ingreso}")
    y -= 20
    pdf.drawString(90, y, f"  Estado: {'Activo' if item.activo else 'Inactivo'}")
    y -= 20
    return verificar_margen(pdf, y)

# Función auxiliar para salto de página
def verificar_margen(pdf, y):
    if y < 100:
        pdf.showPage()
        return 750
    return y


@reporte_general_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_lote(lote_id):
    """
    Generar un reporte general para un lote específico que incluya información de medicación, alimentación y suministros.
    """
    lote = Lote.query.get_or_404(lote_id)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte del Lote {lote.nombre}")

    pdf.drawString(50, 750, f"Reporte del Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Cantidad de Aves: {lote.cantidad_aves}")
    y = 710

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.drawString(50, y, "Medicación:")
    y -= 20
    if medicaciones:
            for medicacion in medicaciones:
                pdf.drawString(70, y, f"- Producto: {medicacion.inventario.nombre}")
                y -= 20
                pdf.drawString(90, y, f"Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}")  
                y -= 20
                pdf.drawString(90, y, f"Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                y -= 20
                pdf.drawString(90, y, f"Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}")
                y -= 20             
                # Salto de página si el espacio es insuficiente
                y = verificar_margen(pdf, y)
            else:
                pdf.drawString(90, y, "No hay registros de medicación.")
                y -= 20

    # Alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.drawString(50, y, "Alimentación:")
    y -= 20
    if alimentaciones:
                for alimento in alimentaciones:
                    pdf.drawString(70, y, f"- Producto: {alimento.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
                    y -= 20
                    y = verificar_margen(pdf, y)
    else:
        pdf.drawString(90, y, "No hay registros de alimentación.")
        y -= 20

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.drawString(50, y, "Suministros:")
    y -= 20
    if suministros:
        for suministro in suministros:
            pdf.drawString(70, y, f"- Producto: {suministro.inventario.nombre}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {suministro.fecha_asignacion.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad asignada: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de suministros.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_lote_{lote_id}.pdf'
    return response

@reporte_general_bp.route('/reporte_completo/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_completo_lote(lote_id):
    """
    Generar un reporte completo para un lote específico que incluya información de:
    - Mortalidad
    - Peso Promedio
    - Medicación
    - Alimentación
    - Suministros
    """
    lote = Lote.query.get_or_404(lote_id)
    
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte Completo de {lote.nombre}")

    y = 750
    pdf.drawString(50, y, f"Reporte Completo de {lote.nombre}")
    y -= 20
    pdf.drawString(50, y, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}")
    y -= 20
    pdf.drawString(50, y, f"Cantidad de Aves: {lote.cantidad_aves}")
    y -= 20
   
    # pdf.drawString(50, y, f"Estado: {'Activo' if lote.activo else 'Inactivo'}")
    # y -= 20
    pdf.drawString(50, y, f"Descripcion: {lote.descripcion if lote.descripcion else 'No hay observaciones'}")
    y -= 20 
    
    # Peso promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Peso Promedio:")
    y -= 20
    if peso_promedio:
        for registro in peso_promedio:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha_registro.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"  Peso Promedio: {registro.peso_promedio} kg")
            y -= 20
            pdf.drawString(90,y, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}")
            y -= 20
            if y < 50:  # Salto de página si el espacio es insuficiente
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(70, y, "No hay registros de peso promedio.")
        y -= 20

    # Mortalidad
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()
    
    # Calcular el total de decesos y el porcentaje de mortalidad
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)
    

    # Detalle de los registros de mortalidad
    pdf.drawString(50, y, "Mortalidad del lote:")
    y -= 20
    if mortalidad:
        for registro in mortalidad:
            pdf.drawString(90, y, f"  Fecha: {registro.fecha}")
            y -= 20
            pdf.drawString(90, y, f"  Numero de Decesos: {total_decesos}")
            y -= 20
            pdf.drawString(90, y, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%")
            y -= 20
            pdf.drawString(90, y, f"  Peso Promedio de aves muertas: {registro.peso_promedio or 'N/A'} kg")
            y -= 20
            pdf.drawString(90, y, f"  Observaciones: {registro.observaciones or 'N/A'}")
            y -= 20

            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(90, y, "No hay registros de mortalidad para este lote.")
        y -= 20

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    
    pdf.drawString(50, y, "Medicamentos asignados:")
    y -= 20
    if medicaciones:
        for medicacion in medicaciones:
            pdf.drawString(70, y, f"- Producto: {medicacion.inventario.nombre}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}")
            y -= 20
            # Salto de página si el espacio es insuficiente
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20
        
    # Alimentacion
    alimentos = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.drawString(50, y, "Alimentos Asignados:")
    y -= 20
    if alimentos:
        for alimento in alimentos:
            pdf.drawString(70, y, f"- Producto: {alimento.inventario.nombre}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de alimentación.")
        y -= 20

    # Suministros
    pdf.drawString(50, y, "Suministros asignados:")
    y -= 20
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    if suministros:
        for item in suministros:
            pdf.drawString(70, y, f"- Producto: {item.inventario.nombre}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {item.fecha_asignacion.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad asignada: {item.cantidad_asignada} {item.inventario.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}")
            y -= 30
            y = verificar_margen(pdf, y)

    else:
        pdf.drawString(70, y, "No hay registros de suministros.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_completo_lote_{lote_id}.pdf'
    return response


@reporte_general_bp.route('/inventario_general', methods=['GET'])
@login_required
def generar_reporte_inventario_general():
    """
    Generar un reporte general de todo el inventario (alimentación, medicación y suministros).
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte General de Inventario")

    pdf.setFont("Times-Italic", 20)
    pdf.drawString(180, 750, "Reporte General de Inventario")
    y = 730
    
    pdf.setFont("Helvetica-Bold", 15)

    # Alimentación
    pdf.drawString(50, 700, "Alimentos: ")
    y = 680
    
    pdf.setFont("Helvetica", 12)

    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    
    if alimentos:
        for alimento in alimentos:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {alimento.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if alimento.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Ingreso: {alimento.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {alimento.cantidad_inicial} {alimento.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {alimento.cantidad_disponible} {alimento.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(50, y, "No hay registros de alimentos.")
        y -= 20
        y = verificar_margen(pdf, y)

    # Medicación
    pdf.setFont("Helvetica-Bold", 15)
    y -= 20
    pdf.drawString(50, y, "Medicamentos : ")
    y -=20
    
    pdf.setFont("Helvetica", 12)
    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {item.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if alimento.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Ingreso: {item.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {item.cantidad_inicial} {item.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {item.cantidad_disponible} {item.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20
        y = verificar_margen(pdf, y)

    # Suministros
    pdf.setFont("Helvetica-Bold", 15)
    y -= 20
    pdf.drawString(50, y, "Suministros : ")
    y -=20
    suministros = Inventario.query.filter_by(tipo='suministros').all()
    if suministros:
        for suministro in suministros:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {suministro.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if alimento.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {suministro.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {suministro.cantidad_inicial} {suministro.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {suministro.cantidad_disponible} {suministro.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(50, y, "No hay registros de suministros.")
        y -= 20
        y = verificar_margen(pdf, y)

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_general.pdf'
    return response

@reporte_general_bp.route('/inventario_alimentos', methods=['GET'])
def generar_reporte_inventario_alimentos():
    """
    Generar un reporte en PDF del inventario de alimentos.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Inventario de Alimentos")

    pdf.drawString(50, 750, "Reporte de Inventario de Alimentos")
    y = 730

    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    
    if alimentos:
        for alimento in alimentos:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {alimento.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if alimento.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Ingreso: {alimento.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {alimento.cantidad_inicial} {alimento.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {alimento.cantidad_disponible} {alimento.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(50, y, "No hay registros de alimentos.")
        y -= 20
        y = verificar_margen(pdf, y)

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_alimentos.pdf'
    return response

@reporte_general_bp.route('/inventario_alimentacion', methods=['GET'])
@login_required
def generar_reporte_inventario_alimentacion():
    """
    Generar un reporte específico de inventario de alimentación.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Inventario de Alimentación")

    pdf.drawString(50, 750, "Reporte de Inventario de Alimentación")
    y = 730

    alimentacion = Inventario.query.filter_by(tipo='alimentacion').all()
    if alimentacion:
        for item in alimentacion:
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad_disponible} {item.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de alimentación.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_alimentacion.pdf'
    return response

@reporte_general_bp.route('/inventario_medicacion', methods=['GET'])
@login_required
def generar_reporte_inventario_medicacion():
    """
    Generar un reporte específico de inventario de medicación.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Inventario de Medicación")

    pdf.drawString(50, 750, "Reporte de Inventario de Medicación")
    y = 730

    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {item.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if item.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Ingreso: {item.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {item.cantidad_inicial} {item.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {item.cantidad_disponible} {item.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20
        y = verificar_margen(pdf, y)

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response

@reporte_general_bp.route('/inventario_suministros', methods=['GET'])
def generar_reporte_inventario_suministros():
    """
    Generar un reporte en PDF del inventario de suministros.
    """
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Inventario de Suministros")

    pdf.drawString(50, 750, "Reporte de Inventario de Suministros")
    y = 730

    suministros = Inventario.query.filter_by(tipo='suministros').all()
    if suministros:
        for suministro in suministros:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(70, y, f"- Producto: {suministro.nombre}")
            pdf.setFont("Helvetica", 12)
            y -= 20
            pdf.drawString(90, y, f"Estado: {'Activo' if suministro.activo else 'Inactivo'}")
            y -= 20
            pdf.drawString(90, y, f"Fecha de Asignación: {suministro.fecha_ingreso.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad inicial: {suministro.cantidad_inicial} {suministro.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Cantidad disponible: {suministro.cantidad_disponible} {suministro.unidad}")
            y -= 20
            pdf.drawString(90, y, f"Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(50, y, "No hay registros de suministros.")
        y -= 20
        y = verificar_margen(pdf, y)

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_suministros.pdf'
    return response

@reporte_general_bp.route('/gestion/<int:lote_id>', methods=['GET'])
@login_required
def generar_reporte_gestion(lote_id):
    """
    Generar un reporte en PDF para el módulo de gestión que incluya:
    - Mortalidad
    - Peso Promedio
    """
    lote = Lote.query.get_or_404(lote_id)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle(f"Reporte de Gestión del Lote {lote.nombre}")

    # Encabezado del reporte
    pdf.drawString(50, 750, f"Reporte de Gestión del Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Cantidad Total de Aves: {lote.cantidad_aves}")
    y = 710

    # Mortalidad
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote.id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Mortalidad:")
    y -= 20
    if mortalidad:
        for registro in mortalidad:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha}")
            y -= 20
            pdf.drawString(90, y, f"  Desesos: {registro.numero_decesos}")
            y -= 20
            pdf.drawString(90, y, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%")
            y -= 20
            pdf.drawString(90, y, f"  Observaciones: {registro.observaciones if registro.observaciones else 'No hay observaciones'}")
            y -= 20
            if y < 50:  # Salto de página si el espacio es insuficiente
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(70, y, "No hay registros de mortalidad.")
        y -= 20

    # Peso Promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Peso Promedio:")
    y -= 20
    if peso_promedio:
        for registro in peso_promedio:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha_registro.strftime('%Y-%m-%d')}")
            y -= 20
            pdf.drawString(90, y, f"  Peso Promedio: {registro.peso_promedio} kg")
            y -= 20
            pdf.drawString(90,y, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}")
            y -= 20
            if y < 50:  # Salto de página si el espacio es insuficiente
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(70, y, "No hay registros de peso promedio.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_gestion_lote_{lote_id}.pdf'
    return response

@reporte_general_bp.route('/gestion/global', methods=['GET'])
@login_required
def generar_reporte_modulo_gestion():
    """
    Generar un reporte global en PDF que incluya:
    - Mortalidad y Peso Promedio de todos los lotes.
    """
    lotes = Lote.query.all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte Global de Gestión")

    # Encabezado del reporte
    pdf.drawString(50, 750, "Reporte Global de Gestión")
    y = 730

    if lotes:
        for lote in lotes:
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(50, y, f"{lote.nombre}, Cantidad de Aves: {lote.cantidad_aves}")
            y -= 20
            pdf.setFont("Helvetica", 12)

            # Mortalidad
            mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
            pdf.drawString(70, y, "Mortalidad:")
            y -= 20
            promedio_mortalidad = calcular_porcentaje_mortalidad(lote.id)
            if mortalidad:
                for registro in mortalidad:
                    pdf.drawString(70, y, f"- Fecha: {registro.fecha}")
                    y -= 20
                    pdf.drawString(90, y, f" Desesos: {registro.numero_decesos}")
                    y -= 20
                    pdf.drawString(90, y, f" Porcentaje de Decesos: {promedio_mortalidad:.2f}%")
                    y -= 20
                    pdf.drawString(90, y, f" Observaciones: {registro.observaciones if registro.observaciones else 'No hay observaciones'}")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de mortalidad.")
                y -= 20

            # Peso Promedio
            peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
            pdf.drawString(70, y, "Peso Promedio:")
            y -= 20
            if peso_promedio:
                for registro in peso_promedio:
                    pdf.drawString(70, y, f"- Fecha: {registro.fecha_registro},")
                    y -= 20
                    pdf.drawString(90, y , f"  Peso Promedio: {registro.peso_promedio} kg")
                    y -= 20 
                    pdf.drawString(90, y, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}")
                    y -= 20
                    
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de peso promedio.")
                y -= 20

            y -= 10  # Espacio entre lotes
            if y < 50:  # Salto de página si el espacio es insuficiente
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(50, y, "No hay lotes registrados.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_global_gestion.pdf'
    return response


@reporte_general_bp.route('/global_completo', methods=['GET'])
@login_required
def generar_reporte_global_completo():
    """
    Generar un reporte global en PDF que combine datos de los módulos operativo y gestión:
    - Medicación, Alimentación, Suministros (Operativo).
    - Mortalidad, Peso Promedio (Gestión).
    """
    lotes = Lote.query.all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte Global Completo de Lotes")

    # Encabezado del reporte
    pdf.drawString(50, 750, "Reporte Global Completo de Lotes")
    y = 730

    if lotes:
        for lote in lotes:
            pdf.drawString(50, y, f"Lote: {lote.nombre}")
            y -= 20
            pdf.drawString(70, y, f"Cantidad Total de Aves: {lote.cantidad_aves}")
            y -= 20

            # Datos del módulo de gestión
            pdf.drawString(50, y, "Datos del Módulo de Gestión:")
            y -= 20

            # Peso promedio
            peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
            pdf.drawString(50, y, "Peso Promedio:")
            y -= 20
            if peso_promedio:
                for registro in peso_promedio:
                    pdf.drawString(70, y, f"- Fecha: {registro.fecha_registro.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"  Peso Promedio: {registro.peso_promedio} kg")
                    y -= 20
                    pdf.drawString(90,y, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de peso promedio.")
                y -= 20
                
                
            # Mortalidad
            mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
            total_decesos = sum(registro.numero_decesos for registro in mortalidad)
            porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote.id)
    
            pdf.drawString(50, y, "Mortalidad del lote:")
            y -= 20
            if mortalidad:
                for registro in mortalidad:
                    pdf.drawString(90, y, f"  Fecha: {registro.fecha}")
                    y -= 20
                    pdf.drawString(90, y, f"  Numero de Decesos: {total_decesos}")
                    y -= 20
                    pdf.drawString(90, y, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%")
                    y -= 20
                    pdf.drawString(90, y, f"  Peso Promedio de aves muertas: {registro.peso_promedio or 'N/A'} kg")
                    y -= 20
                    pdf.drawString(90, y, f"  Observaciones: {registro.observaciones or 'N/A'}")
                    y -= 20

                    y = verificar_margen(pdf, y)
            else:
                pdf.drawString(90, y, "No hay registros de mortalidad para este lote.")
                y -= 20

            # Datos del módulo operativo
            pdf.drawString(50, y, "Datos del Módulo Operativo:")
            y -= 20

            # Medicación
            medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
            pdf.drawString(50, y, "Medicamentos asignados:")
            y -= 20
            if medicaciones:
                for medicacion in medicaciones:
                    pdf.drawString(70, y, f"- Producto: {medicacion.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}")
                    y -= 20
                    # Salto de página si el espacio es insuficiente
                    y = verificar_margen(pdf, y)
            else:
                pdf.drawString(90, y, "No hay registros de medicación.")
                y -= 20

            # Alimentación
            alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
            pdf.drawString(50, y, "Alimentos Asignados:")
            y -= 20
            if alimentaciones:
                for alimento in alimentaciones:
                    pdf.drawString(70, y, f"- Producto: {alimento.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}")
                    y -= 20
                    y = verificar_margen(pdf, y)
            else:
                pdf.drawString(90, y, "No hay registros de alimentación.")
                y -= 20

            # Suministros
            suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
            pdf.drawString(50, y, "Suministros asignados:")
            y -= 20
            suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
            if suministros:
                for item in suministros:
                    pdf.drawString(70, y, f"- Producto: {item.inventario.nombre}")
                    y -= 20
                    pdf.drawString(90, y, f"Fecha de Asignación: {item.fecha_asignacion.strftime('%Y-%m-%d')}")
                    y -= 20
                    pdf.drawString(90, y, f"Cantidad asignada: {item.cantidad_asignada} {item.inventario.unidad}")
                    y -= 20
                    pdf.drawString(90, y, f"Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}")
                    y -= 30
                    y = verificar_margen(pdf, y)

            else:
                pdf.drawString(90, y, "No hay registros de suministros.")
                y -= 20

            y -= 10  # Espacio entre lotes
            if y < 50:  # Salto de página si el espacio es insuficiente
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(50, y, "No hay lotes registrados.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_global_completo.pdf'
    return response