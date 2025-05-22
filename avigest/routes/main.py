from flask import Blueprint, render_template, session, redirect, url_for, jsonify
from avigest.extensions import db

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if 'user_id' in session:
        if session.get('rol') == 'administrador':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('empleado.dashboard'))
    return render_template('index.html')

@main.route('/healthz')
def health_check():
    """Endpoint para health check de Render"""
    try:
        # Intenta ejecutar una consulta simple para verificar la conexión a la base de datos
        db.session.execute('SELECT 1')
        return jsonify(status="ok", message="Avigest está funcionando correctamente"), 200
    except Exception as e:
        return jsonify(status="error", message=str(e)), 500
