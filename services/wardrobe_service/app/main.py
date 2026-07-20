import os
import uuid
import jwt
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from functools import wraps

db = SQLAlchemy()
SECRET_KEY = os.getenv('JWT_SECRET', 'cambia-esta-clave')
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    class Prenda(db.Model):
        __tablename__ = 'prenda'
        id = db.Column(db.Integer, primary_key=True)
        usuario_id = db.Column(db.Integer, nullable=False)
        imagen_ruta = db.Column(db.String(255), nullable=False)
        categoria = db.Column(db.String(50))
        color = db.Column(db.String(50))
        marca = db.Column(db.String(100))
        talla = db.Column(db.String(20))
        estilo = db.Column(db.String(50))

        def to_dict(self):
            return {
                'id': self.id,
                'usuario_id': self.usuario_id,
                'imagen_ruta': self.imagen_ruta,
                'categoria': self.categoria,
                'color': self.color,
                'marca': self.marca,
                'talla': self.talla,
                'estilo': self.estilo,
            }

    with app.app_context():
        db.create_all()

    def requiere_token(f):
        @wraps(f)
        def decorado(*args, **kwargs):
            auth_header = request.headers.get('Authorization', '')
            if not auth_header.startswith('Bearer '):
                return jsonify({'error': 'Token no provisto'}), 401
            token = auth_header.split(' ', 1)[1]
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
                request.usuario_id = payload['usuario_id']
            except jwt.InvalidTokenError:
                return jsonify({'error': 'Token inválido o expirado'}), 401
            return f(*args, **kwargs)
        return decorado

    def subir_a_azure_blob(file, filename):
        from azure.storage.blob import BlobServiceClient, ContentSettings
        from azure.core.exceptions import ResourceExistsError

        connection_string = os.getenv('AZURE_STORAGE_CONNECTION_STRING')
        container_name = os.getenv('AZURE_STORAGE_CONTAINER', 'kevission-prendas')

        blob_service_client = BlobServiceClient.from_connection_string(connection_string)
        container_client = blob_service_client.get_container_client(container_name)
        try:
            container_client.create_container()
        except ResourceExistsError:
            pass  # el contenedor ya existe, es esperable e inofensivo

        blob_name = f"{uuid.uuid4().hex}_{filename}"
        blob_client = container_client.get_blob_client(blob_name)
        file.stream.seek(0)
        blob_client.upload_blob(
            file.stream, overwrite=True,
            content_settings=ContentSettings(content_type=file.mimetype or 'application/octet-stream')
        )
        return blob_client.url

    @app.route('/health')
    def health():
        return {'status': 'ok', 'service': 'wardrobe'}, 200

    @app.route('/static/uploads/<path:filename>')
    def uploads(filename):
        return send_from_directory(UPLOAD_FOLDER, filename)

    @app.route('/prendas', methods=['GET'])
    @requiere_token
    def listar_prendas():
        prendas = Prenda.query.filter_by(usuario_id=request.usuario_id).all()
        return jsonify([p.to_dict() for p in prendas]), 200

    @app.route('/prendas', methods=['POST'])
    @requiere_token
    def crear_prenda():
        storage_type = request.form.get('storage_type', 'azure')
        file = request.files.get('imagen')
        imagen_url_directa = request.form.get('imagen_url')  # atajo para seeding/testing

        if imagen_url_directa:
            ruta = imagen_url_directa
        elif file:
            if storage_type == 'azure':
                try:
                    ruta = subir_a_azure_blob(file, file.filename)
                except Exception as e:
                    return jsonify({'error': f'Error subiendo a Azure: {e}'}), 502
            else:
                filename = f"{uuid.uuid4().hex}_{file.filename}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                public_host = os.getenv('WARDROBE_SERVICE_PUBLIC_URL', 'http://localhost:5002')
                ruta = f"{public_host}/static/uploads/{filename}"
        else:
            return jsonify({'error': 'Falta la imagen'}), 400

        estilos = request.form.getlist('estilo')
        nueva = Prenda(
            usuario_id=request.usuario_id,
            imagen_ruta=ruta,
            categoria=request.form.get('categoria'),
            color=request.form.get('color'),
            marca=request.form.get('marca'),
            talla=request.form.get('talla'),
            estilo=",".join(estilos) if estilos else request.form.get('estilo', 'casual'),
        )
        db.session.add(nueva)
        db.session.commit()
        return jsonify(nueva.to_dict()), 201

    @app.route('/prendas/<int:prenda_id>', methods=['PUT'])
    @requiere_token
    def editar_prenda(prenda_id):
        prenda = Prenda.query.get_or_404(prenda_id)
        if prenda.usuario_id != request.usuario_id:
            return jsonify({'error': 'No autorizado'}), 403

        datos = request.get_json(force=True)
        for campo in ['categoria', 'color', 'marca', 'talla', 'estilo']:
            if campo in datos:
                setattr(prenda, campo, datos[campo])
        db.session.commit()
        return jsonify(prenda.to_dict()), 200

    @app.route('/prendas/<int:prenda_id>', methods=['DELETE'])
    @requiere_token
    def borrar_prenda(prenda_id):
        prenda = Prenda.query.get_or_404(prenda_id)
        if prenda.usuario_id != request.usuario_id:
            return jsonify({'error': 'No autorizado'}), 403
        db.session.delete(prenda)
        db.session.commit()
        return '', 204

    return app


app = create_app()

if __name__ == '__main__':
    # nosec B104 -- bind necesario: el servicio corre en un contenedor Docker aislado,
    # expuesto solo via la red interna de docker-compose o el Security Group de AWS.
    app.run(host='0.0.0.0', port=5002)  # nosec B104
