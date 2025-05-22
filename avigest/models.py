from avigest import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from avigest.extensions import db
from flask_login import UserMixin
from sqlalchemy import Column, String, Enum, text

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    documento = db.Column(db.String(20), unique=True, nullable=False)
    nombre_usuario = db.Column(db.String(50), unique=True, nullable=False)
    contraseña = db.Column(db.String(255), nullable=False)
    correo = db.Column(String(120), unique=True, nullable=False)
    estado = db.Column(db.Integer, default=1)  # activo o inactivo
    rol = db.Column(db.String(20), nullable=False, default='empleado')
    temporal = db.Column(db.Boolean, default=False)
    estado_en_linea = db.Column(db.Boolean, default=False)  # Track online status
    ultima_conexion = db.Column(db.DateTime, nullable=True)  # Track last connection time

    def set_password(self, password):
        self.contraseña = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.contraseña, password)

    # Método para definir si el usuario está activo
    @property
    def is_active(self):
        return self.estado == 1  # Activo

class Lote(db.Model):
    __tablename__ = 'lotes'

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    fecha_ingreso = db.Column(db.Date, nullable=False)
    cantidad_aves = db.Column(db.Integer, nullable=False)
    fecha_egreso = db.Column(db.Date, nullable=True)
    numero_de_decesos = db.Column(db.Integer, default=0, nullable=False)
    tasa_mortalidad = db.Column(db.Float, nullable=True)
    activo = db.Column(db.Boolean, default=True)

    # Relaciones con cascade
    asignaciones = db.relationship('Asignaciones', backref='lote', cascade='all, delete-orphan')
    mortalidad = db.relationship('Mortalidad', backref='lote', cascade='all, delete-orphan')
    peso_promedio = db.relationship('PesoPromedio', backref='lote', cascade='all, delete-orphan')
    enfermedades = db.relationship('Enfermedades', backref='lote', cascade='all, delete-orphan')

class Inventario(db.Model):
    __tablename__ = 'inventario'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    asignaciones = db.relationship('Asignaciones', backref='producto_asignaciones', cascade='all, delete-orphan', overlaps="asignaciones,inventario")  # Evitar advertencia de overlaps
    unidad = db.Column(db.String(50), nullable=False)
    tipo = db.Column(Enum('alimentacion', 'medicamentos', 'suministros', name='tipo_inventario'), nullable=False)
    cantidad_inicial = db.Column(db.Integer, nullable=False)  # Campo para la cantidad inicial
    cantidad_disponible = db.Column(db.Integer, nullable=False)
    fecha_ingreso = db.Column(db.Date, nullable=False)
    observaciones = db.Column(db.Text, nullable=True)
    activo = db.Column(db.Boolean, default=True)

class Asignaciones(db.Model):
    __tablename__ = 'asignaciones'

    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    inventario_id = db.Column(db.Integer, db.ForeignKey('inventario.id'), nullable=False)
    cantidad_asignada = db.Column(db.Integer, nullable=False)
    fecha_asignacion = db.Column(db.Date, nullable=False)
    observaciones = db.Column(db.Text, nullable=True)

    # Relaciones
    inventario = db.relationship('Inventario')

class Mortalidad(db.Model):
    __tablename__ = 'mortalidad'

    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    numero_decesos = db.Column(db.Integer, nullable=False)
    peso_promedio = db.Column(db.Float, nullable=True)
    observaciones = db.Column(db.Text, nullable=True)

class PesoPromedio(db.Model):
    __tablename__ = 'peso_promedio'

    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    fecha_registro = db.Column(db.Date, nullable=False)
    peso_promedio = db.Column(db.Float, nullable=False)
    responsable = db.Column(db.String(100), nullable=False)

    # Relación con PesoAve
    pesos_aves = db.relationship('PesoAve', backref='peso_promedio', cascade='all, delete-orphan')

class PesoAve(db.Model):
    __tablename__ = 'pesos_aves'

    id = db.Column(db.Integer, primary_key=True)
    peso_promedio_id = db.Column(db.Integer, db.ForeignKey('peso_promedio.id'), nullable=False)
    peso = db.Column(db.Float, nullable=False)

class Enfermedades(db.Model):
    __tablename__ = 'enfermedades'

    id = db.Column(db.Integer, primary_key=True)
    lote_id = db.Column(db.Integer, db.ForeignKey('lotes.id'), nullable=False)
    enfermedad = db.Column(db.String(255), nullable=False)
    sintomas = db.Column(db.Text, nullable=False)
    acciones_correctivas = db.Column(db.Text, nullable=True)
    fecha = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

class LogModificaciones(db.Model):
    __tablename__ = 'log_modificaciones'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    modulo = db.Column(db.String(50), nullable=False)
    submodulo = db.Column(db.String(50), nullable=False)
    accion = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=db.func.current_timestamp())
    usuario = db.relationship('Usuario', backref='logs')

class RegistroConexiones(db.Model):
    __tablename__ = 'registro_conexiones'
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    accion = db.Column(Enum('inicio_sesion', 'cierre_sesion', name='tipo_accion'), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    usuario = db.relationship('Usuario', backref='conexiones')