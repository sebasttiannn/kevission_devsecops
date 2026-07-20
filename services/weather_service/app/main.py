import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route('/health')
def health():
    return {'status': 'ok', 'service': 'weather'}, 200


@app.route('/clima', methods=['GET'])
def clima():
    ciudad = request.args.get('ciudad', 'Temuco')
    api_key = os.getenv('OPENWEATHER_KEY')

    resultado = {'temperatura': 12, 'ciudad': ciudad, 'error': False}

    if not api_key or api_key == 'tu_clave_api_aqui':
        resultado['error'] = True
        resultado['detalle'] = 'OPENWEATHER_KEY no configurada'
        return jsonify(resultado), 200

    try:
        url = (
            "http://api.openweathermap.org/data/2.5/weather"
            f"?q={ciudad}&appid={api_key}&units=metric&lang=es"
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            datos = resp.json()
            resultado = {
                'temperatura': round(datos['main']['temp']),
                'ciudad': datos['name'],
                'sensacion_termica': round(datos['main'].get('feels_like', datos['main']['temp'])),
                'humedad': datos['main'].get('humidity'),
                'descripcion': datos.get('weather', [{}])[0].get('description', ''),
                'viento_kmh': round(datos.get('wind', {}).get('speed', 0) * 3.6),
                'error': False,
            }
        else:
            resultado['error'] = True
            resultado['detalle'] = f'OpenWeather respondió {resp.status_code}'
    except Exception as e:
        resultado['error'] = True
        resultado['detalle'] = str(e)

    return jsonify(resultado), 200


if __name__ == '__main__':
    # nosec B104 -- bind necesario: el servicio corre en un contenedor Docker aislado,
    # expuesto solo via la red interna de docker-compose o el Security Group de AWS.
    app.run(host='0.0.0.0', port=5003)  # nosec B104
