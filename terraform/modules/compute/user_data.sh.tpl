#!/bin/bash
set -e

# --- Instalacion de Docker (equivalente al playbook de Ansible del EVA2, aqui automatizado en el bootstrap) ---
apt-get update -y
apt-get install -y ca-certificates curl gnupg git
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

systemctl enable docker
systemctl start docker

# --- Clonar el repositorio de la aplicacion y construir la imagen ---
mkdir -p /opt/kevission
cd /opt/kevission
git clone --branch ${repo_branch} ${repo_url} app
cd app

cat > .env <<EOF
SECRET_KEY=${secret_key}
DATABASE_URI=mysql+pymysql://${db_username}:${db_password}@${db_endpoint}/${db_name}
STORAGE_TYPE=${storage_type}
AZURE_STORAGE_CONNECTION_STRING=${azure_conn_str}
AZURE_STORAGE_CONTAINER=${azure_container}
OPENWEATHER_KEY=${openweather_key}
EOF

docker build -t kevission-app .
docker rm -f kevission-app 2>/dev/null || true
docker run -d \
  --name kevission-app \
  --restart unless-stopped \
  --env-file .env \
  -p ${app_port}:5000 \
  kevission-app
