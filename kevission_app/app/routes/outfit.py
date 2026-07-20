import os
import requests
from flask import Blueprint, render_template, request, session, redirect, url_for, jsonify

outfit_bp = Blueprint('outfit', __name__, url_prefix='/recomendacion')

AI_SERVICE_URL = os.getenv('AI_SERVICE_URL', 'http://ai_service:5004')


def _auth_headers():
    return {'Authorization': f"Bearer {session.get('jwt', '')}"}


@outfit_bp.route('/', methods=['GET', 'POST'])
def index():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    recomendaciones = None
    prompt_debug = None

    if request.method == 'POST':
        ocasion = request.form.get('ocasion')
        ciudad_actual = session.get('ciudad_clima', 'Temuco')

        try:
            resp = requests.post(
                f"{AI_SERVICE_URL}/recomendar",
                headers=_auth_headers(),
                json={'ocasion': ocasion, 'ciudad': ciudad_actual},
                timeout=10,
            )
            datos = resp.json()
        except Exception as e:
            prompt_debug = {"error": f"No se pudo contactar al AI Service: {e}"}
            return render_template('outfit/index.html', recomendaciones=None, prompt_debug=prompt_debug)

        if 'error_ia' in datos:
            prompt_debug = {"error_ia": datos['error_ia']}
        elif 'error' in datos:
            prompt_debug = {"error": datos['error']}
        else:
            recomendaciones = datos.get('recomendaciones')
            clima = datos.get('clima', {})
            prompt_debug = {
                "system": "AI Service — motor de reglas basado en ocasión + clima",
                "user": f"Ocasión: {ocasion} | Ciudad: {clima.get('ciudad')} | Temp: {clima.get('temperatura')}°C",
            }
            for opcion in recomendaciones:
                opcion.setdefault('icono', 'bi-check-circle-fill')

    return render_template('outfit/index.html', recomendaciones=recomendaciones, prompt_debug=prompt_debug)


# --- RUTA OCULTA PARA GUARDAR EL HISTORIAL (se mantiene en el gateway) ---
@outfit_bp.route('/guardar_eleccion', methods=['POST'])
def guardar_eleccion():
    if 'usuario_id' not in session:
        return jsonify({"error": "No authorized"}), 401
    datos = request.get_json()
    estilo = datos.get('estilo')
    imagenes_lista = datos.get('imagenes', [])

    imagenes_str = ",".join(imagenes_lista)
    from ..models import HistorialOutfit
    from .. import db
    nuevo_historial = HistorialOutfit(
        usuario_id=session['usuario_id'],
        estilo=estilo,
        imagenes=imagenes_str
    )

    db.session.add(nuevo_historial)
    db.session.commit()
    return jsonify({"mensaje": "Guardado correctamente", "status": "success"})


# --- NUEVA RUTA: PARA VER LA PANTALLA DEL HISTORIAL (se mantiene en el gateway) ---
@outfit_bp.route('/historial')
def historial():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    from ..models import HistorialOutfit
    historial_bd = HistorialOutfit.query.filter_by(usuario_id=session['usuario_id']).order_by(HistorialOutfit.fecha.desc()).all()

    historial_procesado = []
    for h in historial_bd:
        historial_procesado.append({
            "id": h.id,
            "fecha": h.fecha.strftime('%d/%m/%Y %H:%M'),
            "estilo": h.estilo,
            "imagenes": h.imagenes.split(',') if h.imagenes else []
        })

    return render_template('outfit/history.html', historial=historial_procesado)
