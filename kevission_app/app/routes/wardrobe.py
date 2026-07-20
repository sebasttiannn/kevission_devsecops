import os
import requests
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

wardrobe_bp = Blueprint('wardrobe', __name__, url_prefix='/armario')

WARDROBE_SERVICE_URL = os.getenv('WARDROBE_SERVICE_URL', 'http://wardrobe_service:5002')


def _auth_headers():
    return {'Authorization': f"Bearer {session.get('jwt', '')}"}


@wardrobe_bp.route('/')
def index():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    try:
        resp = requests.get(f"{WARDROBE_SERVICE_URL}/prendas", headers=_auth_headers(), timeout=5)
        prendas_bd = resp.json() if resp.status_code == 200 else []
    except Exception:
        prendas_bd = []
        flash('No se pudo contactar al Wardrobe Service.', 'danger')

    prendas_agrupadas = {}
    for prenda in prendas_bd:
        cat = prenda.get('categoria')
        prendas_agrupadas.setdefault(cat, []).append(prenda)

    return render_template('wardrobe/index.html', prendas_agrupadas=prendas_agrupadas, total_prendas=len(prendas_bd))


@wardrobe_bp.route('/subir', methods=['POST'])
def upload():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    if 'imagen' not in request.files:
        flash('No seleccionaste ninguna imagen.', 'danger')
        return redirect(url_for('wardrobe.index'))

    file = request.files['imagen']
    tipo_storage = os.getenv('STORAGE_TYPE', 'azure')

    try:
        resp = requests.post(
            f"{WARDROBE_SERVICE_URL}/prendas",
            headers=_auth_headers(),
            data={
                'categoria': request.form.get('categoria'),
                'color': request.form.get('color'),
                'marca': request.form.get('marca'),
                'talla': request.form.get('talla'),
                'estilo': request.form.getlist('estilo'),
                'storage_type': tipo_storage,
            },
            files={'imagen': (file.filename, file.stream, file.mimetype)},
            timeout=15,
        )
    except Exception as e:
        flash(f'No se pudo contactar al Wardrobe Service: {e}', 'danger')
        return redirect(url_for('wardrobe.index'))

    if resp.status_code == 201:
        flash('Prenda subida exitosamente.', 'success')
    else:
        flash(resp.json().get('error', 'No se pudo subir la prenda.'), 'danger')

    return redirect(url_for('wardrobe.index'))


@wardrobe_bp.route('/eliminar/<int:prenda_id>', methods=['POST'])
def eliminar(prenda_id):
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    try:
        resp = requests.delete(f"{WARDROBE_SERVICE_URL}/prendas/{prenda_id}", headers=_auth_headers(), timeout=5)
        if resp.status_code == 204:
            flash('Prenda eliminada de tu armario.', 'success')
        else:
            flash('No tienes permiso para eliminar esto.', 'danger')
    except Exception as e:
        flash(f'No se pudo contactar al Wardrobe Service: {e}', 'danger')

    return redirect(url_for('wardrobe.index'))


@wardrobe_bp.route('/editar/<int:prenda_id>', methods=['POST'])
def editar(prenda_id):
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    estilos_seleccionados = request.form.getlist('estilo')
    payload = {
        'categoria': request.form.get('categoria'),
        'color': request.form.get('color'),
        'marca': request.form.get('marca'),
        'talla': request.form.get('talla'),
        'estilo': ",".join(estilos_seleccionados) if estilos_seleccionados else "casual",
    }

    try:
        resp = requests.put(f"{WARDROBE_SERVICE_URL}/prendas/{prenda_id}", headers=_auth_headers(), json=payload, timeout=5)
        if resp.status_code == 200:
            flash('Datos de la prenda actualizados.', 'success')
        else:
            flash('No se pudo actualizar la prenda.', 'danger')
    except Exception as e:
        flash(f'No se pudo contactar al Wardrobe Service: {e}', 'danger')

    return redirect(url_for('wardrobe.index'))


# --- RUTA TEMPORAL: CARGAR PRENDAS DE PRUEBA (solo para testing/demo) ---
@wardrobe_bp.route('/seed_demo')
def seed_demo():
    if 'usuario_id' not in session:
        return redirect(url_for('auth.login'))

    prendas_demo = [
        ('poleras', 'Negro', 'Nike', 'M', 'casual,deporte', 'top1'),
        ('poleras', 'Blanco', 'Adidas', 'M', 'casual', 'top2'),
        ('camisas', 'Celeste', 'Zara', 'M', 'formal,casual', 'top3'),
        ('camisas', 'Blanco', 'Hugo Boss', 'L', 'formal', 'top4'),
        ('poleras', 'Rojo', 'Puma', 'M', 'deporte', 'top5'),
        ('poleras', 'Negro', 'Zara', 'S', 'fiesta,casual', 'top6'),
        ('pantalones', 'Azul', 'Levis', 'M', 'casual,fiesta', 'pant1'),
        ('pantalones', 'Negro', 'Zara', 'M', 'formal,fiesta', 'pant2'),
        ('pantalones', 'Gris', 'Nike', 'M', 'deporte,casual', 'pant3'),
        ('pantalones', 'Beige', 'Dockers', 'M', 'formal', 'pant4'),
        ('pantalones', 'Negro', 'Adidas', 'M', 'deporte', 'pant5'),
        ('zapatillas', 'Blanco', 'Nike', '42', 'casual,deporte', 'shoe1'),
        ('zapatillas', 'Negro', 'Adidas', '42', 'deporte,fiesta', 'shoe2'),
        ('zapatillas', 'Café', 'Clarks', '42', 'formal', 'shoe3'),
        ('chaquetas', 'Negro', 'The North Face', 'M', 'casual,formal', 'jacket1'),
        ('chaquetas', 'Azul', 'Columbia', 'M', 'deporte,casual', 'jacket2'),
        ('accesorios', 'Negro', 'Ray-Ban', 'Única', 'casual,fiesta', 'acc1'),
        ('accesorios', 'Plata', 'Casio', 'Única', 'formal,casual', 'acc2'),
    ]

    creadas = 0
    for categoria, color, marca, talla, estilo, semilla in prendas_demo:
        try:
            resp = requests.post(
                f"{WARDROBE_SERVICE_URL}/prendas",
                headers=_auth_headers(),
                data={
                    'categoria': categoria, 'color': color, 'marca': marca,
                    'talla': talla, 'estilo': estilo,
                    'imagen_url': f'https://picsum.photos/seed/{semilla}/400/400',
                },
                timeout=10,
            )
            if resp.status_code == 201:
                creadas += 1
        except Exception:
            pass

    flash(f'{creadas} prendas de prueba agregadas a tu armario.', 'success')
    return redirect(url_for('wardrobe.index'))
