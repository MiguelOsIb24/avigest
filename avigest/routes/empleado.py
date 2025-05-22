from flask import Blueprint,session,redirect,url_for,flash, render_template
from flask_login import login_required
from avigest.models import Lote  # Asegúrate de que el modelo Lote esté definido
from avigest.utils import role_required  # Decorador para roles


empleado = Blueprint('empleado', __name__)

@empleado.route('/empleado/dashboard')
@login_required
def dashboard():
    # Clear any existing lote from session when accessing the dashboard
    if 'lote_id' in session:
        session.pop('lote_id')
    if 'lote_nombre' in session:
        session.pop('lote_nombre')
        
    lotes = Lote.query.all()  # Consulta todos los lotes
    
    # If there are no lotes, show a message
    if not lotes:
        flash('No hay lotes registrados en el sistema. Por favor, contacta al administrador.', 'warning')
        
    return render_template('empleado/dashboard.html', lotes=lotes)

@empleado.route('/empleado/seleccionar_lote/<int:lote_id>', methods=['POST'])
@login_required
def seleccionar_lote(lote_id):
    # Fetch the selected lot from the database
    lote = Lote.query.get_or_404(lote_id)
    
    # Update the session with the selected lot's ID and name
    session['lote_id'] = lote.id
    session['lote_nombre'] = lote.nombre
    
    flash(f'Lote "{lote.nombre}" seleccionado correctamente.', 'success')
    
    # Redirect to the dashboard of the selected lot
    return redirect(url_for('dashboard_lotes_empleado.dashboard'))