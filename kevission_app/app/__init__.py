from flask import Flask, render_template, session, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
import os
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # 1. Registrar Módulo de Autenticación
    from .routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    # 2. Registrar Módulo del Armario (Lo crearemos en el siguiente paso)
    from .routes.wardrobe import wardrobe_bp
    app.register_blueprint(wardrobe_bp)

    # 3. Registrar Módulo del Clima
    from .routes.weather import weather_bp
    app.register_blueprint(weather_bp)

    # 4. Registrar Módulo de Recomendación
    from .routes.outfit import outfit_bp
    app.register_blueprint(outfit_bp)

    from . import models
    with app.app_context():
        db.create_all()

    # --- HELPER: resolver URL de imagen (local vs Azure Blob) ---
    @app.template_global()
    def imagen_url(ruta):
        if ruta and (ruta.startswith('http://') or ruta.startswith('https://')):
            return ruta
        return url_for('static', filename=ruta)

    # --- HEALTH CHECK (usado por el Target Group del Load Balancer) ---
    @app.route('/health')
    def health():
        return {'status': 'ok'}, 200

    # --- LA RUTA PRINCIPAL (DASHBOARD) ---
    @app.route('/')
    def dashboard():
        # Si no hay sesión, lo mandamos al login
        if 'usuario_id' not in session:
            return redirect(url_for('auth.login'))

        import requests
        from .models import HistorialOutfit

        WARDROBE_SERVICE_URL = os.getenv('WARDROBE_SERVICE_URL', 'http://wardrobe_service:5002')
        WEATHER_SERVICE_URL = os.getenv('WEATHER_SERVICE_URL', 'http://weather_service:5003')

        # Si el usuario mandó una ciudad nueva por el formulario, la guardamos en su sesión
        ciudad_nueva = request.args.get('ciudad')
        if ciudad_nueva:
            session['ciudad_clima'] = ciudad_nueva.strip()
            return redirect(url_for('dashboard'))

        ciudad_actual = session.get('ciudad_clima', 'Temuco')

        # --- Llamada real al Wardrobe Service ---
        try:
            resp_prendas = requests.get(
                f"{WARDROBE_SERVICE_URL}/prendas",
                headers={'Authorization': f"Bearer {session.get('jwt', '')}"},
                timeout=5,
            )
            prenda_count = len(resp_prendas.json()) if resp_prendas.status_code == 200 else 0
        except Exception:
            prenda_count = 0

        historial_bd = (
            HistorialOutfit.query
            .filter_by(usuario_id=session['usuario_id'])
            .order_by(HistorialOutfit.fecha.desc())
            .limit(3)
            .all()
        )
        ultimos_outfits = []
        for h in historial_bd:
            imgs = h.imagenes.split(',') if h.imagenes else []
            ultimos_outfits.append({
                "estilo": h.estilo,
                "fecha": h.fecha.strftime('%d/%m/%Y %H:%M'),
                "cantidad_prendas": len(imgs),
            })

        # --- Llamada real al Weather Service ---
        try:
            resp_clima = requests.get(f"{WEATHER_SERVICE_URL}/clima", params={'ciudad': ciudad_actual}, timeout=5)
            clima = resp_clima.json()
        except Exception:
            clima = {"temperatura": 12, "ciudad": ciudad_actual, "error": True}

        return render_template(
            'dashboard.html',
            nombre=session.get('usuario_nombre'),
            prenda_count=prenda_count,
            ultimos_outfits=ultimos_outfits,
            clima=clima,
        )

    return app