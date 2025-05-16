from flask import Blueprint, render_template, session, redirect, url_for, flash, jsonify
from flask_login import login_required
from avigest.models import Lote, Mortalidad, PesoPromedio, Enfermedades
import matplotlib
matplotlib.use('Agg')  # Configurar backend no interactivo
import pandas as pd  # Importar pandas
import matplotlib.pyplot as plt
import io
import base64

# Crear el Blueprint
dashboard_lotes_empleado_bp = Blueprint('dashboard_lotes_empleado', __name__, template_folder='../../templates/lotes')

def generar_grafico_mortalidad(datos_mortalidad):
    # Configurar tema oscuro
    plt.style.use('dark_background')
    
    fig, ax = plt.subplots(figsize=(10, 6))  # Tamaño del gráfico
    ax.plot(datos_mortalidad['fechas'], datos_mortalidad['decesos'], marker='o', color='#39ff14', label='Decesos')  # Verde neón

    # Configurar etiquetas y título
    ax.set_title('Tendencia de Mortalidad', fontsize=16, color='white')  # Título en blanco
    ax.set_xlabel('Fecha', fontsize=14, color='white')  # Etiqueta del eje X en blanco
    ax.set_ylabel('Número de Decesos', fontsize=14, color='white')  # Etiqueta del eje Y en blanco

    # Ajustar tamaño y color de las etiquetas de los ejes
    ax.tick_params(axis='x', labelsize=12, colors='white')  # Fechas (eje X) en blanco
    ax.tick_params(axis='y', labelsize=12, colors='white')  # Números (eje Y) en blanco

    # Configurar la cuadrícula
    ax.grid(color='gray', linestyle='--', linewidth=0.5)  # Líneas de cuadrícula en gris

    ax.legend(fontsize=12, facecolor='black', edgecolor='white')  # Leyenda con fondo negro y borde blanco

    # Guardar el gráfico en un buffer
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    grafico_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()
    plt.close(fig)
    return grafico_base64

@dashboard_lotes_empleado_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    # Obtener el ID del lote seleccionado desde la sesión
    lote_id = session.get('lote_id')
    if not lote_id:
        flash('Por favor selecciona un lote primero.', 'warning')
        return redirect(url_for('empleado.dashboard'))

    # Consultar el lote en la base de datos
    lote = Lote.query.get_or_404(lote_id)

    # Consultar datos para el dashboard
    mortalidad = Mortalidad.query.filter_by(lote_id=lote_id).order_by(Mortalidad.fecha.asc()).all()
    enfermedades = Enfermedades.query.filter_by(lote_id=lote_id).order_by(Enfermedades.fecha.desc()).limit(5)

    # Procesar datos de mortalidad con pandas
    mortalidad_df = pd.DataFrame([{"fecha": m.fecha, "decesos": m.numero_decesos} for m in mortalidad])
    if not mortalidad_df.empty:
        mortalidad_df['fecha'] = pd.to_datetime(mortalidad_df['fecha'])
        mortalidad_df = mortalidad_df.groupby('fecha', as_index=False).sum()  # Agrupar por fecha y sumar decesos
        mortalidad_df = mortalidad_df.sort_values('fecha')
        
        # Crear gráfico de mortalidad
        mortalidad_chart = generar_grafico_mortalidad({
            'fechas': mortalidad_df['fecha'].dt.strftime('%Y-%m-%d'),
            'decesos': mortalidad_df['decesos']
        })
    else:
        mortalidad_chart = None

    # Obtener el último peso promedio registrado para el lote
    ultimo_peso = PesoPromedio.query.filter_by(lote_id=lote_id).order_by(PesoPromedio.fecha_registro.desc()).first()
    if ultimo_peso:
        peso_promedio_actual = round(ultimo_peso.peso_promedio, 2)
    else:
        peso_promedio_actual = None

    # Calcular porcentaje de mortalidad
    if lote.cantidad_aves and lote.numero_de_decesos is not None:
        porcentaje_mortalidad = (lote.numero_de_decesos / lote.cantidad_aves) * 100
    else:
        porcentaje_mortalidad = 0  # Valor predeterminado si no se puede calcular

    return render_template(
        'lotes/dashboard_lotes_empleado.html',
        lote=lote,
        mortalidad_chart=mortalidad_chart,
        peso_promedio_actual=peso_promedio_actual,
        porcentaje_mortalidad=porcentaje_mortalidad,
        total_decesos=lote.numero_de_decesos,
        enfermedades=enfermedades
    )