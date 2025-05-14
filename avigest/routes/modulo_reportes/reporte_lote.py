from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Asignaciones, Inventario, Mortalidad, PesoPromedio, Enfermedades
from avigest.routes.modulo_reportes.reporte_mortalidad import calcular_porcentaje_mortalidad

reporte_lote_bp = Blueprint('reporte_lote', __name__, url_prefix='/lote')

@reporte_lote_bp.route('/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_detalle(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte del Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Cantidad de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.cell(0, 10, "Medicación:", ln=True)
    if medicaciones:
        for medicacion in medicaciones:
            pdf.cell(0, 10, f"- Producto: {medicacion.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de medicación.", ln=True)
    pdf.ln(2)

    # Alimentación
    alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.cell(0, 10, "Alimentación:", ln=True)
    if alimentaciones:
        for alimento in alimentaciones:
            pdf.cell(0, 10, f"- Producto: {alimento.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de alimentación.", ln=True)
    pdf.ln(2)

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.cell(0, 10, "Suministros:", ln=True)
    if suministros:
        for suministro in suministros:
            pdf.cell(0, 10, f"- Producto: {suministro.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {suministro.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {suministro.cantidad_asignada} {suministro.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de suministros.", ln=True)
    pdf.ln(2)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_lote_{lote_id}.pdf'
    return response

@reporte_lote_bp.route('/completo/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_completo(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte Completo de {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Fecha de Ingreso: {lote.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
    pdf.cell(0, 10, f"Cantidad de Aves: {lote.cantidad_aves}", ln=True)
    pdf.cell(0, 10, f"Descripcion: {lote.descripcion if lote.descripcion else 'No hay observaciones'}", ln=True)
    pdf.ln(5)

    # Peso promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.cell(0, 10, "Peso Promedio:", ln=True)
    if peso_promedio:
        for registro in peso_promedio:
            pdf.cell(0, 10, f"- Fecha: {registro.fecha_registro.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Peso Promedio: {registro.peso_promedio} kg", ln=True)
            pdf.cell(0, 10, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de peso promedio.", ln=True)
    pdf.ln(2)

    # Mortalidad
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).all()
    total_decesos = sum(registro.numero_decesos for registro in mortalidad)
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote_id)
    pdf.cell(0, 10, "Mortalidad del lote:", ln=True)
    if mortalidad:
        for registro in mortalidad:
            pdf.cell(0, 10, f"  Fecha: {registro.fecha}", ln=True)
            pdf.cell(0, 10, f"  Numero de Decesos: {total_decesos}", ln=True)
            pdf.cell(0, 10, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%", ln=True)
            pdf.cell(0, 10, f"  Peso Promedio de aves muertas: {registro.peso_promedio or 'N/A'} kg", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {registro.observaciones or 'N/A'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de mortalidad para este lote.", ln=True)
    pdf.ln(2)

    # Medicación
    medicaciones = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
    pdf.cell(0, 10, "Medicamentos asignados:", ln=True)
    if medicaciones:
        for medicacion in medicaciones:
            pdf.cell(0, 10, f"- Producto: {medicacion.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {medicacion.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {medicacion.cantidad_asignada} {medicacion.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {medicacion.observaciones if medicacion.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de medicación.", ln=True)
    pdf.ln(2)

    # Alimentacion
    alimentos = Asignaciones.query.filter_by(lote_id=lote_id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
    pdf.cell(0, 10, "Alimentos Asignados:", ln=True)
    if alimentos:
        for alimento in alimentos:
            pdf.cell(0, 10, f"- Producto: {alimento.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {alimento.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {alimento.cantidad_asignada} {alimento.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de alimentación.", ln=True)
    pdf.ln(2)

    # Suministros
    suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
    pdf.cell(0, 10, "Suministros asignados:", ln=True)
    if suministros:
        for item in suministros:
            pdf.cell(0, 10, f"- Producto: {item.inventario.nombre}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Asignación: {item.fecha_asignacion.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad asignada: {item.cantidad_asignada} {item.inventario.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de suministros.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_completo_lote_{lote_id}.pdf'
    return response

@reporte_lote_bp.route('/gestion/<int:lote_id>', methods=['GET'])
@login_required
def reporte_lote_gestion(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Reporte de Gestión del Lote: {lote.nombre}", ln=True)
    pdf.cell(0, 10, f"Cantidad Total de Aves: {lote.cantidad_aves}", ln=True)
    pdf.ln(5)

    # Mortalidad
    porcentaje_mortalidad = calcular_porcentaje_mortalidad(lote.id)
    mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
    pdf.cell(0, 10, "Mortalidad:", ln=True)
    if mortalidad:
        for registro in mortalidad:
            pdf.cell(0, 10, f"- Fecha: {registro.fecha}", ln=True)
            pdf.cell(0, 10, f"  Decesos: {registro.numero_decesos}", ln=True)
            pdf.cell(0, 10, f"  Porcentaje de Decesos: {porcentaje_mortalidad:.2f}%", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {registro.observaciones if registro.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de mortalidad.", ln=True)
    pdf.ln(2)

    # Peso Promedio
    peso_promedio = PesoPromedio.query.filter_by(lote_id=lote.id).all()
    pdf.cell(0, 10, "Peso Promedio:", ln=True)
    if peso_promedio:
        for registro in peso_promedio:
            pdf.cell(0, 10, f"- Fecha: {registro.fecha_registro.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Peso Promedio: {registro.peso_promedio} kg", ln=True)
            pdf.cell(0, 10, f"  Responsable: {registro.responsable if registro.responsable else 'No especificado'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de peso promedio.", ln=True)
    pdf.ln(2)

    # Enfermedades
    enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).all()
    pdf.cell(0, 10, "Enfermedades:", ln=True)
    if enfermedades:
        for enf in enfermedades:
            pdf.cell(0, 10, f"- Enfermedad: {enf.enfermedad}", ln=True)
            pdf.cell(0, 10, f"  Síntomas: {enf.sintomas}", ln=True)
            pdf.cell(0, 10, f"  Acciones Correctivas: {enf.acciones_correctivas or 'N/A'}", ln=True)
            pdf.cell(0, 10, f"  Fecha: {enf.fecha}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de enfermedades.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename=reporte_gestion_lote_{lote_id}.pdf'
    return response