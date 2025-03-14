from flask import Blueprint, render_template, session, redirect, url_for

main = Blueprint('main', __name__)

@main.route('/')
def index():
    if 'user_id' in session:
        if session.get('rol') == 'administrador':
            return redirect(url_for('admin.dashboard'))
        else:
            return redirect(url_for('empleado.dashboard'))
    return render_template('index.html')
