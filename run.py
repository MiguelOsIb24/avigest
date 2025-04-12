from avigest import create_app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True)

# Crear tablas solo manualmente cuando sea necesario
# Ejecutar en otro archivo o directamente en Python interactivo:
# with app.app_context():
#     from avigest.extensions import db
#     db.create_all()
