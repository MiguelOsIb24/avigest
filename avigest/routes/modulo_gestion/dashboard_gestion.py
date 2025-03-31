from flask import redirect, url_for
from . import modulo_gestion_bp

@modulo_gestion_bp.route('/')
def dashboard():
    """
    Redirigir al listado de lotes con opciones para gestionar la mortalidad.
    """
    return redirect(url_for('modulo_gestion.mortalidad_gestion.listar_lotes_mortalidad'))