import os
import requests
from flask import Blueprint, render_template, request

weather_bp = Blueprint('weather', __name__, url_prefix='/clima')

WEATHER_SERVICE_URL = os.getenv('WEATHER_SERVICE_URL', 'http://weather_service:5003')


@weather_bp.route('/', methods=['GET', 'POST'])
def index():
    ciudad = 'Temuco'
    clima_data = None
    error = None

    if request.method == 'POST':
        ciudad = request.form.get('ciudad')

    try:
        resp = requests.get(f"{WEATHER_SERVICE_URL}/clima", params={'ciudad': ciudad}, timeout=5)
        datos = resp.json()
        clima_data = {
            'ciudad': datos.get('ciudad', ciudad),
            'temperatura': datos.get('temperatura', 12),
            'descripcion': datos.get('descripcion', 'Sin datos').capitalize(),
            'sensacion_termica': datos.get('sensacion_termica'),
            'humedad': datos.get('humedad'),
            'viento_kmh': datos.get('viento_kmh'),
        }
        if datos.get('error'):
            error = f"Aviso: {datos.get('detalle', 'Mostrando datos de prueba')}"
    except Exception:
        error = "No se pudo contactar al Weather Service."
        clima_data = {'ciudad': ciudad, 'temperatura': 12, 'descripcion': 'Sin datos'}

    return render_template('weather/index.html', clima=clima_data, error=error)
