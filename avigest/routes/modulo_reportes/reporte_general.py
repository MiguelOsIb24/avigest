from flask import Blueprint, make_response
from io import BytesIO
from fpdf import FPDF
from flask_login import login_required
from avigest.models import Lote, Inventario, Mortalidad, PesoPromedio, Enfermedades

reporte_general_bp = Blueprint('reporte_general', __name__, url_prefix='/general')


@reporte_general_bp.route('/inventario', methods=['GET'])
@login_required
def reporte_general_inventario():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte General de Inventario", ln=True)
    pdf.ln(5)

    # Alimentación
    pdf.cell(0, 10, "Alimentos:", ln=True)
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
    pdf.ln(2)

    # Medicación
    pdf.cell(0, 10, "Medicamentos:", ln=True)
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
    pdf.ln(2)

    # Suministros
    pdf.cell(0, 10, "Suministros:", ln=True)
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
    response.headers['Content-Disposition'] = 'inline; filename=reporte_general_inventario.pdf'
    return response

@reporte_general_bp.route('/gestion', methods=['GET'])
@login_required
def reporte_general_modulo_gestion():
    lotes = Lote.query.all()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte General del Módulo de Gestión", ln=True)
    pdf.ln(5)

    for lote in lotes:
        pdf.set_font("Arial", style="B", size=12)
        pdf.cell(0, 10, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.ln(2)

        # Mortalidad
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_decesos = sum(registro.numero_decesos for registro in mortalidad)
        pdf.cell(0, 10, f"Mortalidad (Total decesos: {total_decesos}):", ln=True)
        if mortalidad:
            for registro in mortalidad:
                pdf.cell(0, 10, f"- Fecha: {registro.fecha} ", ln=True)
                pdf.cell(0, 10, f" Decesos: {registro.numero_decesos}", ln=True)
                pdf.cell(0, 10, f" Peso Promedio: {registro.peso_promedio or 'N/A'} kg", ln=True)
                pdf.cell(0, 10, f" Obs: {registro.observaciones or 'N/A'}", ln=True)
        else:
            pdf.cell(0, 10, "No hay registros de mortalidad.", ln=True)
        pdf.ln(2)

        # Peso Promedio
        pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
        pdf.cell(0, 10, "Peso Promedio:", ln=True)
        if pesos:
            for p in pesos:
                pdf.cell(0, 10, f"- Fecha: {p.fecha_registro.strftime('%Y-%m-%d')}", ln=True)
                pdf.cell(0, 10, f"  Peso: {p.peso_promedio} kg", ln=True)
                pdf.cell(0, 10, f"  Responsable: {p.responsable or 'N/A'}", ln=True)
                pdf.ln(1)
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
                pdf.cell(0, 10, f"  Acciones: {enf.acciones_correctivas or 'N/A'}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {enf.fecha}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de enfermedades.", ln=True)
        pdf.ln(4)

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
    from avigest.models import Asignaciones, Inventario

    lotes = Lote.query.all()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte General del Módulo Operativo", ln=True)
    pdf.ln(5)

    for lote in lotes:
        pdf.set_font("Arial", style="B", size=12)
        pdf.cell(0, 10, f"Lote: {lote.nombre} (Cantidad de Aves: {lote.cantidad_aves})", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.ln(2)

        # Medicación
        pdf.cell(0, 10, "Medicación:", ln=True)
        medicaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'medicamentos').all()
        if medicaciones:
            for m in medicaciones:
                pdf.cell(0, 10, f"- Producto: {m.inventario.nombre}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {m.fecha_asignacion}", ln=True)
                pdf.cell(0, 10, f"  Cantidad: {m.cantidad_asignada} {m.inventario.unidad}", ln=True)
                pdf.cell(0, 10, f"  Observaciones: {m.observaciones or 'N/A'}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de medicación.", ln=True)
        pdf.ln(2)
        
        # Alimentación
        pdf.cell(0, 10, "Alimentación:", ln=True)
        alimentaciones = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'alimentacion').all()
        if alimentaciones:
            for a in alimentaciones:
                pdf.cell(0, 10, f"- Producto: {a.inventario.nombre}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {a.fecha_asignacion}", ln=True)
                pdf.cell(0, 10, f"  Cantidad: {a.cantidad_asignada} {a.inventario.unidad}", ln=True)
                pdf.cell(0, 10, f"  Observaciones: {a.observaciones or 'N/A'}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de alimentación.", ln=True)
        pdf.ln(2)


        # Suministros
        pdf.cell(0, 10, "Suministros:", ln=True)
        suministros = Asignaciones.query.filter_by(lote_id=lote.id).join(Inventario).filter(Inventario.tipo == 'suministros').all()
        if suministros:
            for s in suministros:
                pdf.cell(0, 10, f"- Producto: {s.inventario.nombre}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {s.fecha_asignacion}", ln=True)
                pdf.cell(0, 10, f"  Cantidad: {s.cantidad_asignada} {s.inventario.unidad}", ln=True)
                pdf.cell(0, 10, f"  Observaciones: {s.observaciones or 'N/A'}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de suministros.", ln=True)
        pdf.ln(4)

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
    from avigest.models import Asignaciones

    lotes = Lote.query.all()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, "Reporte Global Completo de Lotes", ln=True)
    pdf.ln(5)

    for lote in lotes:
        pdf.set_font("Arial", style="B", size=12)
        pdf.cell(0, 10, f"Lote: {lote.nombre} (ID: {lote.id})", ln=True)
        pdf.set_font("Arial", size=12)
        pdf.cell(0, 10, f"Código: {lote.codigo}", ln=True)
        pdf.cell(0, 10, f"Fecha Ingreso: {lote.fecha_ingreso}", ln=True)
        pdf.cell(0, 10, f"Cantidad Aves: {lote.cantidad_aves}", ln=True)
        pdf.cell(0, 10, f"Descripción: {lote.descripcion or 'N/A'}", ln=True)
        pdf.ln(2)

        # Inventario asignado (todas las asignaciones)
        pdf.cell(0, 10, "Asignaciones de Inventario:", ln=True)
        asignaciones = Asignaciones.query.filter_by(lote_id=lote.id).all()
        if asignaciones:
            for a in asignaciones:
                pdf.cell(0, 10, f"- Tipo: {a.inventario.tipo} | Producto: {a.inventario.nombre}", ln=True)
                pdf.cell(0, 10, f"  Producto: {a.inventario.nombre}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {a.fecha_asignacion}", ln=True)
                pdf.cell(0, 10, f"  Cantidad: {a.cantidad_asignada} {a.inventario.unidad}", ln=True)
                pdf.cell(0, 10, f"  Observaciones: {a.observaciones or 'N/A'}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay asignaciones de inventario.", ln=True)
        pdf.ln(2)

        # Módulo Operativo: Alimentación, Medicación, Suministros (ya cubierto arriba por tipo)
        # Módulo Gestión: Mortalidad
        mortalidad = Mortalidad.query.filter_by(lote_id=lote.id).all()
        total_decesos = sum(registro.numero_decesos for registro in mortalidad)
        pdf.cell(0, 10, f"Mortalidad (Total decesos: {total_decesos}):", ln=True)
        if mortalidad:
            for registro in mortalidad:
                pdf.cell(0, 10, f"- Fecha: {registro.fecha}", ln=True)
                pdf.cell(0, 10, f"  Decesos: {registro.numero_decesos}", ln=True)
                pdf.cell(0, 10, f"  Peso Promedio: {registro.peso_promedio or 'N/A'} kg", ln=True)
                pdf.cell(0, 10, f"  Obs: {registro.observaciones or 'N/A'}", ln=True)
        else:
            pdf.cell(0, 10, "No hay registros de mortalidad.", ln=True)
        pdf.ln(2)

        # Módulo Gestión: Peso Promedio
        pesos = PesoPromedio.query.filter_by(lote_id=lote.id).all()
        pdf.cell(0, 10, "Peso Promedio:", ln=True)
        if pesos:
            for p in pesos:
                pdf.cell(0, 10, f"- Fecha: {p.fecha_registro.strftime('%Y-%m-%d')}", ln=True)
                pdf.cell(0, 10, f"  Peso: {p.peso_promedio} kg", ln=True)
                pdf.cell(0, 10, f"  Responsable: {p.responsable or 'N/A'}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de peso promedio.", ln=True)
        pdf.ln(2)

        # Módulo Gestión: Enfermedades
        enfermedades = Enfermedades.query.filter_by(lote_id=lote.id).all()
        pdf.cell(0, 10, "Enfermedades:", ln=True)
        if enfermedades:
            for enf in enfermedades:
                pdf.cell(0, 10, f"- Enfermedad: {enf.enfermedad}", ln=True)
                pdf.cell(0, 10, f"  Síntomas: {enf.sintomas}", ln=True)
                pdf.cell(0, 10, f"  Acciones: {enf.acciones_correctivas or 'N/A'}", ln=True)
                pdf.cell(0, 10, f"  Fecha: {enf.fecha}", ln=True)
                pdf.ln(1)
        else:
            pdf.cell(0, 10, "No hay registros de enfermedades.", ln=True)
        pdf.ln(4)

    buffer = BytesIO()
    buffer.write(pdf.output(dest='S').encode('latin1'))
    buffer.seek(0)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'inline; filename=reporte_global_completo.pdf'
    return response
