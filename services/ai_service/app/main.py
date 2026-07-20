import os
import random
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

WARDROBE_SERVICE_URL = os.getenv('WARDROBE_SERVICE_URL', 'http://wardrobe_service:5002')
WEATHER_SERVICE_URL = os.getenv('WEATHER_SERVICE_URL', 'http://weather_service:5003')

NOMBRES_ESTILOS = {
    'formal': ['Formal Clásico', 'Ejecutivo', 'Smart Casual'],
    'casual': ['Día a Día', 'Urbano Relajado', 'Minimalista'],
    'deporte': ['Modo Gym', 'Running', 'Sportswear'],
    'fiesta': ['Fiesta Urbana', 'Nocturno', 'Drip'],
}


def _nivel_abrigo(temperatura):
    if temperatura <= 10:
        return "frio"
    elif temperatura <= 18:
        return "templado"
    return "calor"


@app.route('/health')
def health():
    return {'status': 'ok', 'service': 'ai'}, 200


@app.route('/recomendar', methods=['POST'])
def recomendar():
    datos = request.get_json(force=True)
    ocasion = datos.get('ocasion', 'casual')
    ciudad = datos.get('ciudad', 'Temuco')
    auth_header = request.headers.get('Authorization', '')

    # --- Llamada real al Weather Service ---
    try:
        resp_clima = requests.get(f"{WEATHER_SERVICE_URL}/clima", params={'ciudad': ciudad}, timeout=5)
        clima = resp_clima.json()
    except Exception as e:
        return jsonify({'error': f'No se pudo contactar al Weather Service: {e}'}), 502

    # --- Llamada real al Wardrobe Service (reenviando el token del usuario) ---
    try:
        resp_prendas = requests.get(
            f"{WARDROBE_SERVICE_URL}/prendas",
            headers={'Authorization': auth_header},
            timeout=5,
        )
        if resp_prendas.status_code != 200:
            return jsonify({'error': 'No se pudo obtener el armario del usuario'}), resp_prendas.status_code
        prendas = resp_prendas.json()
    except Exception as e:
        return jsonify({'error': f'No se pudo contactar al Wardrobe Service: {e}'}), 502

    temperatura = clima.get('temperatura', 12)
    nivel = _nivel_abrigo(temperatura)

    prendas_filtradas = [p for p in prendas if p.get('estilo') and ocasion in p['estilo'].split(',')]
    if not prendas_filtradas:
        return jsonify({
            'error_ia': f"No tienes ropa asociada al estilo '{ocasion}'. ¡Agrega prendas con este estilo!",
            'clima': clima,
        }), 200

    tops = [p for p in prendas_filtradas if p['categoria'] in ('poleras', 'camisas')]
    pantalones = [p for p in prendas_filtradas if p['categoria'] == 'pantalones']
    zapatillas = [p for p in prendas_filtradas if p['categoria'] == 'zapatillas']
    accesorios = [p for p in prendas_filtradas if p['categoria'] == 'accesorios']
    chaquetas = [p for p in prendas_filtradas if p['categoria'] == 'chaquetas']

    if not tops or not pantalones:
        return jsonify({
            'error_ia': f"Te falta ropa superior o inferior marcada con el estilo '{ocasion}'.",
            'clima': clima,
        }), 200

    permitir_chaqueta = nivel in ('frio', 'templado')
    estilos = NOMBRES_ESTILOS.get(ocasion, NOMBRES_ESTILOS['casual'])
    frases_clima = {
        "frio": f"hace frío ({temperatura}°C), así que priorizamos abrigo",
        "templado": f"el clima está templado ({temperatura}°C), así que sumamos una capa opcional",
        "calor": f"hace calor ({temperatura}°C), así que mantuvimos el outfit liviano",
    }

    opciones = []
    for i in range(3):
        top = random.choice(tops)
        bot = random.choice(pantalones)
        zap = random.choice(zapatillas) if zapatillas else None
        acc = random.choice(accesorios) if accesorios else None

        chaq = None
        if chaquetas and permitir_chaqueta and (nivel == "frio" or random.random() < 0.5):
            chaq = random.choice(chaquetas)

        imagenes = [top['imagen_ruta'], bot['imagen_ruta']]
        if chaq:
            imagenes.append(chaq['imagen_ruta'])
        if zap:
            imagenes.append(zap['imagen_ruta'])
        if acc:
            imagenes.append(acc['imagen_ruta'])

        opciones.append({
            'estilo': estilos[i],
            'descripcion': f"Look {ocasion} destacando {top.get('marca') or 'tu prenda principal'}.",
            'motivo': f"Elegimos estas piezas porque tienen el estilo '{ocasion}' y {frases_clima[nivel]}.",
            'imagenes': imagenes,
        })

    return jsonify({'recomendaciones': opciones, 'clima': clima}), 200


if __name__ == '__main__':
    # nosec B104 -- bind necesario: el servicio corre en un contenedor Docker aislado,
    # expuesto solo via la red interna de docker-compose o el Security Group de AWS.
    app.run(host='0.0.0.0', port=5004)  # nosec B104
