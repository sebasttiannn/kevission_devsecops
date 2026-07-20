# KeVission — EVA 3: Implementación Multicloud y Alta Disponibilidad

Repositorio con: código de la app (`kevission_app/`) y la infraestructura como código (`terraform/`).

## 1. Requisitos previos

- Cuenta AWS con credenciales configuradas (`aws configure`).
- Cuenta Azure con `az login` hecho (o Service Principal exportado como variables `ARM_*`).
- Terraform >= 1.5.
- Un Key Pair EC2 ya creado en la consola de AWS (solo se usa para SSH de emergencia, **no** para desplegar).
- Este repo pusheado a GitHub (Terraform hace `git clone` de él en cada instancia — ver `repo_url`).

## 2. Probar la app en local con Docker (antes de tocar la nube)

```bash
cd kevission_app
cp .env.example .env          # ajusta si quieres, por defecto usa MySQL local
docker compose up --build
```

Abre `http://localhost:5000`. Esto valida que el `Dockerfile` y la conexión a una base de datos tipo
MySQL funcionan antes de desplegar en AWS (evita perder tiempo debuggeando en la nube).

## 3. Desplegar la infraestructura (AWS + Azure) con Terraform

```bash
cd terraform/environments/dev
cp terraform.tfvars.example terraform.tfvars
# edita terraform.tfvars: tu IP, key_name, repo_url, passwords, etc.

terraform init
terraform plan
terraform apply
```

Al terminar, `terraform output app_url` te da la URL pública del Load Balancer. Dale 2-3 minutos:
las instancias tardan en bootstrapear (instalar Docker, clonar el repo, levantar el contenedor).

Esto cumple el **Criterio 1 (IaC)**: VPC, subredes en 2 AZ, security groups, RDS, ALB y ASG salen
100% de `terraform apply`, sin pasos manuales en la consola.

## 4. Qué queda desplegado (mapeo a la rúbrica)

| Módulo Terraform | Qué resuelve | Criterio |
|---|---|---|
| `networking` | VPC + subredes públicas/privadas en 2 AZ | 1, 3 |
| `security` | SGs con mínimo privilegio (ALB→App→DB) | 1 |
| `database` | RDS MySQL en subred privada, sin IP pública | 2 |
| `storage_azure` | Storage Account + contenedor Blob (multicloud real) | 2 |
| `compute` | Launch Template + ASG (2 instancias mín., 2 AZ), bootstrap Docker | 2, 3 |
| `loadbalancer` | ALB + Target Group con health check en `/health` | 3 |

## 5. Plan de pruebas para el video (Criterio 4)

El video (máx. 20 min) debe **demostrar en vivo**, no solo explicar:

1. **Mostrar el `terraform apply`** corriendo (o el resultado ya aplicado + `terraform plan` sin cambios,
   para no esperar los ~5 min en cámara).
2. **Abrir la app** desde la URL del ALB (`terraform output app_url`), loguearse, subir una prenda y
   mostrar que la imagen quedó en Azure Blob Storage (abrir el portal de Azure y mostrar el blob).
3. **Prueba de conexión a BD gestionada**: mostrar en la consola de RDS que la instancia está activa
   y que la app está leyendo/escribiendo datos reales (crear una prenda y refrescar).
4. **Prueba de Alta Disponibilidad (la parte que más pondera)**:
   - Ir a EC2 → Instances, identificar las 2 instancias del Auto Scaling Group.
   - **Terminar una instancia manualmente** (o hacer `docker stop kevission-app` por SSH dentro de una).
   - Mientras se cae, refrescar la app varias veces seguidas y mostrar que **sigue respondiendo**
     (el ALB enruta a la instancia sana).
   - Mostrar en el Target Group cómo la instancia caída queda `unhealthy` y luego el ASG la reemplaza
     automáticamente (`Desired capacity` se mantiene en 2).
5. Cerrar explicando brevemente la arquitectura (usa el diagrama del informe EVA2) y las decisiones
   de seguridad (SG, subred privada para RDS, IAM).

## 6. Antes de enviar el correo (Criterio 5)

- Verifica que el repo sea público o el profesor tenga acceso (link no privado).
- Video subido sin restricciones de visualización (YouTube "no listado" está bien).
- Enlace al repo con: código app + `Dockerfile` + `terraform/` — todo dentro de este repositorio ya cumple eso.
- Revisa que el video no exceda 20 minutos.

## 7. Notas de costo/limpieza

Para no gastar de más en la prueba: usa `t3.micro`/`db.t3.micro` (ya son el default), y **cuando
termines de grabar el video**, corre:

```bash
terraform destroy
```

para eliminar todo lo desplegado en AWS y Azure.
