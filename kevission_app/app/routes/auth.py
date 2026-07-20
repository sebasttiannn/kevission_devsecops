import os
import requests
from flask import Blueprint, render_template, request, redirect, url_for, flash, session

auth_bp = Blueprint('auth', __name__)

AUTH_SERVICE_URL = os.getenv('AUTH_SERVICE_URL', 'http://auth_service:5001')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            resp = requests.post(
                f"{AUTH_SERVICE_URL}/register",
                json={'nombre': nombre, 'email': email, 'password': password},
                timeout=5,
            )
        except Exception:
            flash('No se pudo contactar al servicio de autenticación. Intenta más tarde.', 'danger')
            return redirect(url_for('auth.register'))

        if resp.status_code == 201:
            datos = resp.json()
            session['jwt'] = datos['token']
            session['usuario_id'] = datos['usuario_id']
            session['usuario_nombre'] = datos['nombre']
            flash('Registro exitoso.', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(resp.json().get('error', 'No se pudo registrar.'), 'danger')
            return redirect(url_for('auth.register'))

    return render_template('auth/register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            resp = requests.post(
                f"{AUTH_SERVICE_URL}/login",
                json={'email': email, 'password': password},
                timeout=5,
            )
        except Exception:
            flash('No se pudo contactar al servicio de autenticación. Intenta más tarde.', 'danger')
            return redirect(url_for('auth.login'))

        if resp.status_code == 200:
            datos = resp.json()
            session['jwt'] = datos['token']
            session['usuario_id'] = datos['usuario_id']
            session['usuario_nombre'] = datos['nombre']
            return redirect(url_for('dashboard'))
        else:
            flash('Error en las credenciales. Inténtalo de nuevo.', 'danger')

    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))
