from flask import render_template
from flask_login import login_required
from avigest.models import Lote
from avigest.utils import role_required
from . import modulo_operativo_bp


@modulo_operativo_bp.route('/dashboard', methods=['GET'])
@login_required
@role_required('administrador')
def dashboard():
    lotes = Lote.query.all()  # Obtener todos los lotes registrados
    return render_template('modulo_operativo/dashboard_modulo_operativo.html', lotes=lotes)


@modulo_operativo_bp.route('/gestion/<int:lote_id>/<string:tipo>', methods=['GET'])
@login_required
@role_required('administrador')
def gestion(lote_id, tipo):
    """
    Vista para gestionar asignaciones de un lote específico y tipo (medicación, alimentación, suministros).
    """
    # Aquí puedes cargar los datos necesarios para la vista
    return render_template('modulo_operativo/gestion_modulo_operativo.html', lote_id=lote_id, tipo=tipo)