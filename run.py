from avigest import create_app
from avigest.routes.modulo_reportes import modulo_reportes_bp
from avigest.routes.modulo_reportes.reporte_general import reporte_general_bp
from avigest.routes.modulo_reportes.reporte_mortalidad import reporte_mortalidad_bp

app = create_app()
app.register_blueprint(modulo_reportes_bp)
app.register_blueprint(reporte_general_bp, url_prefix='/modulo_reportes/reporte_general')
app.register_blueprint(reporte_mortalidad_bp, url_prefix='/modulo_reportes/reporte_mortalidad')

if __name__ == '__main__':
    app.run(debug=True)

# Crear tablas solo manualmente cuando sea necesario
# Ejecutar en otro archivo o directamente en Python interactivo:
# with app.app_context():
#     from avigest.extensions import db
#     db.create_all()
