from flask import Blueprint,session,redirect,url_for,flash, render_template
from flask_login import login_required
from avigest.models import Lote  # Asegúrate de que el modelo Lote esté definido
from avigest.utils import role_required  # Decorador para roles


empleado = Blueprint('empleado', __name__)

@empleado.route('/empleado/dashboard')
@login_required
def dashboard():
    lotes = Lote.query.all()  # Consulta todos los lotes
    print(lotes)
    return render_template('empleado/dashboard.html' ,lotes=lotes)

@empleado.route('/seleccionar_lote/<int:lote_id>', methods=['POST'])
@login_required
def seleccionar_lote(lote_id):
    lote = Lote.query.get_or_404(lote_id)
    session['lote_id'] = lote.id  # Guardar el ID del lote en la sesión
    session['lote_nombre'] = lote.nombre  # Actualizar el nombre del lote en la sesión
    flash(f'Lote "{lote.nombre}" seleccionado correctamente.', 'success')
    return redirect(url_for('dashboard_lotes_empleado.dashboard'))  # Redirigir al dashboard del lote