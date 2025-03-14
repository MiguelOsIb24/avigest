from flask import Blueprint, render_template
from flask_login import login_required

empleado = Blueprint('empleado', __name__)

@empleado.route('/empleado/dashboard')
@login_required
def dashboard():
    return render_template('empleado/dashboard.html')
