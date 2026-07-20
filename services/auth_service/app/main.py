import os
import datetime
import jwt
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    SECRET_KEY = os.getenv('JWT_SECRET', 'cambia-esta-clave')

    class Usuario(db.Model):
        __tablename__ = 'usuario'
        id = db.Column(db.Integer, primary_key=True)
        nombre = db.Column(db.String(100), nullable=False)
        email = db.Column(db.String(100), unique=True, nullable=False)
        password_hash = db.Column(db.String(200), nullable=False)

        def set_password(self, password):
            self.password_hash = generate_password_hash(password)

        def check_password(self, password):
            return check_password_hash(self.password_hash, password)

    with app.app_context():
        db.create_all()

    def generar_token(usuario):
        payload = {
            'usuario_id': usuario.id,
            'nombre': usuario.nombre,
            'email': usuario.email,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=8),
        }
        return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

    @app.route('/health')
    def health():
        return {'status': 'ok', 'service': 'auth'}, 200

    @app.route('/register', methods=['POST'])
    def register():
        datos = request.get_json(force=True)
        nombre = datos.get('nombre')
        email = datos.get('email')
        password = datos.get('password')

        if not nombre or not email or not password:
            return jsonify({'error': 'Faltan campos obligatorios'}), 400

        if Usuario.query.filter_by(email=email).first():
            return jsonify({'error': 'Ese email ya está registrado'}), 409

        nuevo = Usuario(nombre=nombre, email=email)
        nuevo.set_password(password)
        db.session.add(nuevo)
        db.session.commit()

        token = generar_token(nuevo)
        return jsonify({'token': token, 'usuario_id': nuevo.id, 'nombre': nuevo.nombre}), 201

    @app.route('/login', methods=['POST'])
    def login():
        datos = request.get_json(force=True)
        email = datos.get('email')
        password = datos.get('password')

        usuario = Usuario.query.filter_by(email=email).first()
        if not usuario or not usuario.check_password(password):
            return jsonify({'error': 'Credenciales inválidas'}), 401

        token = generar_token(usuario)
        return jsonify({'token': token, 'usuario_id': usuario.id, 'nombre': usuario.nombre}), 200

    @app.route('/verify', methods=['GET'])
    def verify():
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Token no provisto'}), 401
        token = auth_header.split(' ', 1)[1]
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
            return jsonify({'valid': True, 'usuario_id': payload['usuario_id'], 'nombre': payload['nombre']}), 200
        except jwt.ExpiredSignatureError:
            return jsonify({'valid': False, 'error': 'Token expirado'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'valid': False, 'error': 'Token inválido'}), 401

    return app


app = create_app()

if __name__ == '__main__':
    # nosec B104 -- bind necesario: el servicio corre en un contenedor Docker aislado,
    # expuesto solo via la red interna de docker-compose o el Security Group de AWS.
    app.run(host='0.0.0.0', port=5001)  # nosec B104
