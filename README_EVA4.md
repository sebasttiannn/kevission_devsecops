# KeVission — EVA 4: Módulos DevSecOps

## Arquitectura (coherente con lo prometido en el informe EVA2)

```
Usuario → Gateway (Flask, templates, orquestador — el mismo de la EVA3)
              │
              ├──HTTP──▶ Auth Service (5001)      → login/registro, emite JWT
              ├──HTTP──▶ Wardrobe Service (5002)   → CRUD de prendas, sube a Azure Blob
              ├──HTTP──▶ Weather Service (5003)    → envuelve OpenWeather
              └──HTTP──▶ AI Service (5004)         → motor de recomendación
                              │
                              ├──HTTP──▶ Wardrobe Service (le pide las prendas)
                              └──HTTP──▶ Weather Service (le pide el clima)
```

El Gateway (tu app de siempre) ya NO hace login, ni sube imágenes, ni llama a OpenWeather,
ni arma las recomendaciones directamente — todo eso se lo pide a los 4 microservicios por
HTTP. El Gateway solo renderiza HTML y guarda el historial de outfits.

Todos comparten la misma base de datos MySQL (simplificación razonable para el alcance de
este proyecto — separar bases de datos por servicio habría significado desplegar 4 RDS
distintas, fuera de tiempo para el plazo del domingo).

## Probar todo local con Docker

Desde la raíz del repo (`kevission_app/`, la carpeta que tiene el `docker-compose.yml` nuevo):

```bash
cp kevission_app/.env.example .env   # o crea uno con tus variables (ver docker-compose.yml)
docker compose up --build
```

Esto levanta 6 contenedores: `db`, `auth_service`, `wardrobe_service`, `weather_service`,
`ai_service`, `gateway`. Entra a `http://localhost:5000` — todo debería funcionar exactamente
igual que antes, pero ahora cada pieza vive en su propio contenedor y se comunican por HTTP.

Para **ver la comunicación real** entre módulos (útil para el video):

```bash
docker compose logs -f ai_service
```

Genera una recomendación desde la app, y vas a ver en el log del `ai_service` las llamadas
salientes a `wardrobe_service` y `weather_service`.

## Pipelines DevSecOps (GitHub Actions)

En `.github/workflows/` hay **4 archivos independientes**, uno por módulo
(`auth_service.yml`, `wardrobe_service.yml`, `weather_service.yml`, `ai_service.yml`).

Cada uno corre, en orden, cuando se hace push a `main` (solo si cambió su propia carpeta):

1. **SAST** — Bandit analiza el código Python en busca de fallos de seguridad.
2. **SCA** — pip-audit escanea `requirements.txt` en busca de CVEs conocidos.
3. **Secret Scanning** — Gitleaks revisa que no se haya subido ninguna credencial.
4. **IaC Scanning** — Trivy escanea el `Dockerfile` de cada módulo en busca de malas
   prácticas de configuración.
5. Si los 4 pasan, recién ahí se construye y sube la imagen Docker (a Docker Hub).

### Para que el build_and_push funcione (opcional para el video)

Necesitas 2 secretos en GitHub: **Settings → Secrets and variables → Actions**:
- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (un access token de Docker Hub, no tu contraseña)

Si no quieres usar Docker Hub, puedes mostrar en el video solo las 4 fases de seguridad
corriendo (que es lo que pide explícitamente la rúbrica) sin necesidad de que el push a
Docker Hub esté configurado — el pipeline igual se ve ejecutándose de punta a punta.

## Qué mostrar en el video de la EVA4

1. **Arquitectura**: diagrama de los 4 módulos + cómo se comunican (usa el diagrama de
   arriba o el de la EVA2).
2. **Un push real** a GitHub que dispare uno de los 4 pipelines.
3. **Los 4 controles de seguridad ejecutándose en vivo** en la pestaña "Actions" de GitHub,
   mostrando los reportes (aunque encuentren advertencias — eso demuestra que sí están
   interceptando cosas, no que el código sea perfecto).
4. Docker Compose corriendo los 5 servicios localmente, y una llamada real entre módulos
   (ej. generar una recomendación y mostrar en los logs cómo el AI Service le pregunta al
   Wardrobe Service y al Weather Service).
