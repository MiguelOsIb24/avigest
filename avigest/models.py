from avigest import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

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
# class Usuario(db.Model):
#     __tablename__ = 'usuarios'

#     id = db.Column(db.Integer, primary_key=True)
#     nombre_usuario = db.Column(db.String(50), nullable=False, unique=True)
#     contraseña = db.Column(db.String(255), nullable=False)

#     rol = db.Column(db.Enum('administrador', 'empleado'), nullable=False)
#     fecha_registro = db.Column(db.DateTime, default=db.func.current_timestamp())
#     estado = db.Column(db.Enum('activo', 'inactivo'), default='activo')

#     def set_password(self, password):
#         self.contraseña = generate_password_hash(password)

#     def check_password(self, password):
#         return check_password_hash(self.contraseña, password)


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
    # @property
    # def porcentaje_mortalidad(self):
    #     # Calcula el porcentaje acumulado
    #     total_acumulado = sum(m.cantidad for m in self.lote.mortalidades)
    #     if self.lote.cantidad_aves > 0:
    #         return (total_acumulado / self.lote.cantidad_aves) * 100
    #     return 0.0

# - - - - - - Miguel - - - - - - -

class Alimentacion(db.Model):
    __tablename__ = 'alimentacion'
    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    cantidad_alimento = db.Column(db.Float, nullable=False)
    tipo = db.Column(db.String(100), nullable=True)
    observaciones = db.Column(db.Text, nullable=True)

    lote = db.relationship('Lote', backref=db.backref('alimentacion', cascade="all, delete-orphan"))

