from flask import render_template
from flask_login import login_required
from avigest.models import Lote, Mortalidad
from . import modulo_gestion_bp

@modulo_gestion_bp.route('/')
@login_required
def dashboard():
    """
    Mostrar todos los lotes con opciones para gestionar cada submódulo.
    """
    # Obtener todos los lotes registrados
    lotes = Lote.query.all()
    return render_template('modulo_gestion/dashboard.html', lotes=lotes)

@modulo_gestion_bp.route('/<int:lote_id>')
@login_required
def dashboard_lote(lote_id):
    """
    Mostrar información específica de un lote.
    """
    lote = Lote.query.get_or_404(lote_id)
    return render_template('modulo_gestion/dashboard.html', lote=lote)

@modulo_gestion_bp.route('/mortalidad/<int:lote_id>')
@login_required
def gestionar_mortalidad(lote_id):
    """
    Mostrar la gestión de mortalidad para un lote específico.
    """
    lote = Lote.query.get_or_404(lote_id)
    registros = Mortalidad.query.filter_by(lote_id=lote_id).all()
    cantidad_aves = lote.cantidad_aves
    numero_decesos = sum([registro.numero_decesos for registro in registros])
    porcentaje_mortalidad = (numero_decesos / cantidad_aves) * 100 if cantidad_aves > 0 else 0

    return render_template(
        'modulo_gestion/mortalidad/mortalidad_gestion.html',
        lote=lote,
        registros=registros,
        cantidad_aves=cantidad_aves,
        numero_decesos=numero_decesos,
        porcentaje_mortalidad=porcentaje_mortalidad
    )