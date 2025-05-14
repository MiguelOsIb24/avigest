from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Inventario

reporte_inventario_bp = Blueprint('reporte_inventario', __name__, url_prefix='/inventario')

@reporte_inventario_bp.route('/alimentos', methods=['GET'])
@login_required
def reporte_inventario_alimentos():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte de Inventario de Alimentos", ln=True)
    pdf.ln(5)

    alimentos = Inventario.query.filter_by(tipo='alimentacion').all()
    if alimentos:
        for alimento in alimentos:
            pdf.cell(0, 10, f"- Producto: {alimento.nombre}", ln=True)
            pdf.cell(0, 10, f"  Estado: {'Activo' if alimento.activo else 'Inactivo'}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Ingreso: {alimento.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad inicial: {alimento.cantidad_inicial} {alimento.unidad}", ln=True)
            pdf.cell(0, 10, f"  Cantidad disponible: {alimento.cantidad_disponible} {alimento.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {alimento.observaciones if alimento.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de alimentos.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_alimentos.pdf'
    return response

@reporte_inventario_bp.route('/medicacion', methods=['GET'])
@login_required
def reporte_inventario_medicacion():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte de Inventario de Medicación", ln=True)
    pdf.ln(5)

    medicacion = Inventario.query.filter_by(tipo='medicamentos').all()
    if medicacion:
        for item in medicacion:
            pdf.cell(0, 10, f"- Producto: {item.nombre}", ln=True)
            pdf.cell(0, 10, f"  Estado: {'Activo' if item.activo else 'Inactivo'}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Ingreso: {item.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad inicial: {item.cantidad_inicial} {item.unidad}", ln=True)
            pdf.cell(0, 10, f"  Cantidad disponible: {item.cantidad_disponible} {item.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {item.observaciones if item.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de medicación.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_medicacion.pdf'
    return response

@reporte_inventario_bp.route('/suministros', methods=['GET'])
@login_required
def reporte_inventario_suministros():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte de Inventario de Suministros", ln=True)
    pdf.ln(5)

    suministros = Inventario.query.filter_by(tipo='suministros').all()
    if suministros:
        for suministro in suministros:
            pdf.cell(0, 10, f"- Producto: {suministro.nombre}", ln=True)
            pdf.cell(0, 10, f"  Estado: {'Activo' if suministro.activo else 'Inactivo'}", ln=True)
            pdf.cell(0, 10, f"  Fecha de Ingreso: {suministro.fecha_ingreso.strftime('%Y-%m-%d')}", ln=True)
            pdf.cell(0, 10, f"  Cantidad inicial: {suministro.cantidad_inicial} {suministro.unidad}", ln=True)
            pdf.cell(0, 10, f"  Cantidad disponible: {suministro.cantidad_disponible} {suministro.unidad}", ln=True)
            pdf.cell(0, 10, f"  Observaciones: {suministro.observaciones if suministro.observaciones else 'No hay observaciones'}", ln=True)
            pdf.ln(2)
    else:
        pdf.cell(0, 10, "No hay registros de suministros.", ln=True)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_inventario_suministros.pdf'
    return response