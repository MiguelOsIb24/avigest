from flask import Blueprint, make_response
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario, Mortalidad, PesoPromedio

reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/reportes/general')

@reporte_general_bp.route('/', methods=['GET'])
@login_required
def generar_reporte_general():
    """
    Generar un reporte general que incluya información de medicación, alimentación y suministros para cada lote.
    """
    lotes = Lote.query.all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte General de Lotes")

    pdf.drawString(50, 750, "Reporte General de Lotes")
    y = 730

    for lote in lotes:
        pdf.drawString(50, y, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})")
        y -= 20

        # Medicación
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        pdf.drawString(70, y, "Medicación:")
        y -= 20
        if medicaciones:
            for medicacion in medicaciones:
                pdf.drawString(90, y, f"- {medicacion.inventario.nombre}: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                y -= 20
        else:
            pdf.drawString(90, y, "No hay registros de medicación.")
            y -= 20

        # Alimentación
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        pdf.drawString(70, y, "Alimentación:")
        y -= 20
        if alimentaciones:
            for alimentacion in alimentaciones:
                pdf.drawString(90, y, f"- {alimentacion.inventario.nombre}: {alimentacion.cantidad_asignada} {alimentacion.inventario.unidad}")
                y -= 20
        else:
            pdf.drawString(90, y, "No hay registros de alimentación.")
            y -= 20

        # Suministros
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        pdf.drawString(70, y, "Suministros:")
        y -= 20
        if suministros:
            for suministro in suministros:
                pdf.drawString(90, y, f"- {suministro.inventario.nombre}: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
                y -= 20
        else:
            pdf.drawString(90, y, "No hay registros de suministros.")
            y -= 20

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
            pdf.drawString(70, y, f"- {medicacion.inventario.nombre}: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20

    # Alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.drawString(50, y, "Alimentación:")
    y -= 20
    if alimentaciones:
        for alimentacion in alimentaciones:
            pdf.drawString(70, y, f"- {alimentacion.inventario.nombre}: {alimentacion.cantidad_asignada} {alimentacion.inventario.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de alimentación.")
        y -= 20

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.drawString(50, y, "Suministros:")
    y -= 20
    if suministros:
        for suministro in suministros:
            pdf.drawString(70, y, f"- {suministro.inventario.nombre}: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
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
    pdf.setTitle(f"Reporte Completo del Lote {lote.nombre}")

    pdf.drawString(50, 750, f"Reporte Completo del Lote: {lote.nombre}")
    pdf.drawString(50, 730, f"Cantidad de Aves: {lote.cantidad_aves}")
    y = 710

    # Mortalidad
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Mortalidad:")
    y -= 20
    if mortalidad:
        for registro in mortalidad:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha}, Decesos: {registro.numero_decesos}, Peso Promedio: {registro.peso_promedio or 'N/A'} kg")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de mortalidad.")
        y -= 20

    # Peso Promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Peso Promedio:")
    y -= 20
    if peso_promedio:
        for registro in peso_promedio:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha}, Peso: {registro.peso} kg")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de peso promedio.")
        y -= 20

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.drawString(50, y, "Medicación:")
    y -= 20
    if medicaciones:
        for medicacion in medicaciones:
            pdf.drawString(70, y, f"- {medicacion.inventario.nombre}: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20

    # Alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.drawString(50, y, "Alimentación:")
    y -= 20
    if alimentaciones:
        for alimentacion in alimentaciones:
            pdf.drawString(70, y, f"- {alimentacion.inventario.nombre}: {alimentacion.cantidad_asignada} {alimentacion.inventario.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de alimentación.")
        y -= 20

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.drawString(50, y, "Suministros:")
    y -= 20
    if suministros:
        for suministro in suministros:
            pdf.drawString(70, y, f"- {suministro.inventario.nombre}: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
            y -= 20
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

    pdf.drawString(50, 750, "Reporte General de Inventario")
    y = 730

    # Función para verificar el margen inferior y realizar un salto de página
    def verificar_margen(pdf, y):
        if y < 50:  # Si el espacio es insuficiente
            pdf.showPage()  # Salto de página
            return 730  # Reiniciar la posición vertical
        return y

    # Alimentación
    pdf.drawString(50, y, "Alimentación:")
    y -= 20
    alimentacion = Inventario.query.filter_by(tipo='alimentacion').all()
    if alimentacion:
        for item in alimentacion:
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad_disponible} {item.unidad}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de alimentación.")
        y -= 20
        y = verificar_margen(pdf, y)

    # Medicación
    pdf.drawString(50, y, "Medicación:")
    y -= 20
    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad_disponible} {item.unidad}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20
        y = verificar_margen(pdf, y)

    # Suministros
    pdf.drawString(50, y, "Suministros:")
    y -= 20
    suministros = Inventario.query.filter_by(tipo='suministros').all()
    if suministros:
        for item in suministros:
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad_disponible} {item.unidad}")
            y -= 20
            y = verificar_margen(pdf, y)
    else:
        pdf.drawString(70, y, "No hay registros de suministros.")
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
    pdf = canvas.Canvas(buffer)
    pdf.setTitle("Reporte de Inventario de Alimentos")

    pdf.drawString(50, 750, "Reporte de Inventario de Alimentos")
    y = 730

    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    if alimentos:
        for alimento in alimentos:
            pdf.drawString(50, y, f"- {alimento.nombre}: {alimento.cantidad_disponible} {alimento.unidad}")
            y -= 20
    else:
        pdf.drawString(50, y, "No hay registros de alimentos.")
        y -= 20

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
            pdf.drawString(70, y, f"- {item.nombre}: {item.cantidad_disponible} {item.unidad}")
            y -= 20
    else:
        pdf.drawString(70, y, "No hay registros de medicación.")
        y -= 20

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
    pdf = canvas.Canvas(buffer)
    pdf.setTitle("Reporte de Inventario de Suministros")

    pdf.drawString(50, 750, "Reporte de Inventario de Suministros")
    y = 730

    suministros = Inventario.query.filter_by(tipo='suministros').all()
    if suministros:
        for suministro in suministros:
            pdf.drawString(50, y, f"- {suministro.nombre}: {suministro.cantidad_disponible} {suministro.unidad}")
            y -= 20
    else:
        pdf.drawString(50, y, "No hay registros de suministros.")
        y -= 20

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
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
    pdf.drawString(50, y, "Mortalidad:")
    y -= 20
    if mortalidad:
        for registro in mortalidad:
            pdf.drawString(70, y, f"- Fecha: {registro.fecha}, Decesos: {registro.numero_decesos}, Peso Promedio: {registro.peso_promedio or 'N/A'} kg")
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
            pdf.drawString(70, y, f"- Fecha: {registro.fecha_registro}, Peso Promedio: {registro.peso_promedio} kg")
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
def generar_reporte_global():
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
            pdf.drawString(50, y, f"Lote: {lote.nombre}")
            y -= 20
            pdf.drawString(70, y, f"Cantidad Total de Aves: {lote.cantidad_aves}")
            y -= 20

            # Mortalidad
            mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
            pdf.drawString(70, y, "Mortalidad:")
            y -= 20
            if mortalidad:
                for registro in mortalidad:
                    pdf.drawString(90, y, f"- Fecha: {registro.fecha}, Decesos: {registro.numero_decesos}, Peso Promedio: {registro.peso_promedio or 'N/A'} kg")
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
                    pdf.drawString(90, y, f"- Fecha: {registro.fecha_registro}, Peso Promedio: {registro.peso_promedio} kg")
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

@reporte_general_bp.route('/mortalidad_peso', methods=['GET'])
@login_required
def generar_reporte_mortalidad_peso():
    """
    Generar un reporte global en PDF que incluya:
    - Tasa de Mortalidad
    - Peso Promedio
    """
    lotes = Lote.query.all()

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    pdf.setTitle("Reporte de Mortalidad y Peso Promedio")

    # Encabezado del reporte
    pdf.drawString(50, 750, "Reporte de Mortalidad y Peso Promedio")
    y = 730

    if lotes:
        for lote in lotes:
            pdf.drawString(50, y, f"Lote: {lote.nombre}")
            y -= 20
            pdf.drawString(70, y, f"Cantidad Total de Aves: {lote.cantidad_aves}")
            y -= 20

            # Calcular la tasa de mortalidad
            mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
            total_decesos = sum(registro.numero_decesos for registro in mortalidad)
            tasa_mortalidad = (total_decesos / lote.cantidad_aves) * 100 if lote.cantidad_aves > 0 else 0
            pdf.drawString(70, y, f"Tasa de Mortalidad: {tasa_mortalidad:.2f}%")
            y -= 20

            # Calcular el peso promedio
            pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
            if pesos:
                promedio_peso = sum(registro.peso_promedio for registro in pesos) / len(pesos)
                pdf.drawString(70, y, f"Peso Promedio: {promedio_peso:.2f} kg")
            else:
                pdf.drawString(70, y, "Peso Promedio: No hay registros")
            y -= 30

            # Salto de página si el espacio es insuficiente
            if y < 50:
                pdf.showPage()
                y = 750
    else:
        pdf.drawString(50, y, "No hay lotes registrados.")
        y -= 20

    pdf.save()
    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_mortalidad_peso.pdf'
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

            # Mortalidad
            mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
            pdf.drawString(70, y, "Mortalidad:")
            y -= 20
            if mortalidad:
                for registro in mortalidad:
                    pdf.drawString(90, y, f"- Fecha: {registro.fecha}, Decesos: {registro.numero_decesos}, Peso Promedio: {registro.peso_promedio or 'N/A'} kg")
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
                    pdf.drawString(90, y, f"- Fecha: {registro.fecha_registro}, Peso Promedio: {registro.peso_promedio} kg")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de peso promedio.")
                y -= 20

            # Datos del módulo operativo
            pdf.drawString(50, y, "Datos del Módulo Operativo:")
            y -= 20

            # Medicación
            medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
            pdf.drawString(70, y, "Medicación:")
            y -= 20
            if medicaciones:
                for medicacion in medicaciones:
                    pdf.drawString(90, y, f"- {medicacion.inventario.nombre}: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de medicación.")
                y -= 20

            # Alimentación
            alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
            pdf.drawString(70, y, "Alimentación:")
            y -= 20
            if alimentaciones:
                for alimentacion in alimentaciones:
                    pdf.drawString(90, y, f"- {alimentacion.inventario.nombre}: {alimentacion.cantidad_asignada} {alimentacion.inventario.unidad}")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
            else:
                pdf.drawString(90, y, "No hay registros de alimentación.")
                y -= 20

            # Suministros
            suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
            pdf.drawString(70, y, "Suministros:")
            y -= 20
            if suministros:
                for suministro in suministros:
                    pdf.drawString(90, y, f"- {suministro.inventario.nombre}: {suministro.cantidad_asignada} {suministro.inventario.unidad}")
                    y -= 20
                    if y < 50:  # Salto de página si el espacio es insuficiente
                        pdf.showPage()
                        y = 750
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