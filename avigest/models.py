from avigest import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from avigest.extensions import db
from flask_login import UserMixin

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre_usuario = db.Column(db.String(50), unique=True, nullable=False)
    contraseña = db.Column(db.String(255), nullable=False)
    estado = db.Column(db.String(10), default='activo')  # activo o inactivo
    rol = db.Column(db.String(20), nullable=False, default='empleado')

    def set_password(self, password):
        self.contraseña = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.contraseña, password)

    # Método para definir si el usuario está activo
    @property
    def is_active(self):
        return self.estado == 'activo'



class Lote(db.Model):
    __tablename__ = 'lotes'  # Asegúrate de que coincida con el nombre de tu tabla

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)  # Añade esta línea
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    fecha_ingreso = db.Column(db.Date, nullable=False)
    cantidad_aves = db.Column(db.Integer, nullable=False)
    fecha_egreso = db.Column(db.Date, nullable=True)
    numero_de_decesos = db.Column(db.Integer, default=0, nullable=False)
    tasa_mortalidad = db.Column(db.Float, nullable=True)

class Mortalidad(db.Model):
    __tablename__ = 'mortalidad'
    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False, default=datetime.utcnow)
    cantidad = db.Column('numero_decesos', db.Integer, nullable=False)  # Aquí vinculas la columna
    observaciones = db.Column(db.String(255))
    lote = db.relationship('Lote', backref=db.backref('mortalidades', lazy=True))
 
# # - - - - - - Miguel - - - - - - -

# class Alimentacion(db.Model):
#     __tablename__ = 'alimentacion'
#     id = db.Column(db.Integer, primary_key=True)
#     lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
#     fecha = db.Column(db.Date, nullable=False)
#     cantidad_alimento = db.Column(db.Float, nullable=False)
#     tipo = db.Column(db.String(100), nullable=True)
#     observaciones = db.Column(db.Text, nullable=True)

#     lote = db.relationship('Lote', backref=db.backref('alimentacion', cascade="all, delete-orphan"))

class Inventario(db.Model):
    __tablename__ = 'inventario'

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    unidad = db.Column(db.String(50), nullable=False)  # Nuevo campo
    tipo = db.Column(db.Enum('alimentacion', 'medicamentos', 'suministros'), nullable=False)
    cantidad_disponible = db.Column(db.Integer, nullable=False)
    fecha_ingreso = db.Column(db.Date, nullable=False)
    fecha_caducidad = db.Column(db.Date, nullable=True)
    observaciones = db.Column(db.Text, nullable=True)
    activo = db.Column(db.Boolean, default=True)  # Nuevo campo para activar/inactivar

class Asignaciones(db.Model):
    __tablename__ = 'asignaciones'

    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    inventario_id = db.Column(db.Integer, db.ForeignKey('inventario.id'), nullable=False)
    cantidad_asignada = db.Column(db.Integer, nullable=False)
    fecha_asignacion = db.Column(db.Date, nullable=False)
    observaciones = db.Column(db.Text, nullable=True)

    lote = db.relationship('Lote', backref='asignaciones')
    inventario = db.relationship('Inventario', backref='asignaciones')