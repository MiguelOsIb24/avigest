from flask import render_template
from flask_login import login_required
from avigest.models import Lote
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