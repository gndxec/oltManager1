#!/bin/bash
set -e

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
ok()   { echo -e "${GREEN}[OK]${NC} $1"; }
info() { echo -e "${YELLOW}[>>]${NC} $1"; }

echo -e "\n${YELLOW}══════════════════════════════════════════${NC}"
echo -e "${YELLOW}   OLT Manager — Limpieza total y arranque ${NC}"
echo -e "${YELLOW}══════════════════════════════════════════${NC}\n"

# 1. Bajar compose actual (ignora errores)
info "Bajando servicios actuales..."
docker-compose down --remove-orphans 2>/dev/null || true

# 2. Matar TODOS los contenedores cuyo nombre empiece con "olt_"
info "Eliminando contenedores del proyecto (olt_*)..."
docker ps -a --format '{{.ID}} {{.Names}}' | grep ' olt_' | awk '{print $1}' | xargs -r docker rm -f 2>/dev/null && ok "Contenedores olt_* eliminados" || true

# 3. Eliminar por nombres exactos del compose (por si acaso el prefijo difiere)
for name in web celery_worker celery_beat trap_listener db redis; do
  # busca cualquier contenedor que contenga el nombre del proyecto + servicio
  docker ps -a --format '{{.ID}} {{.Names}}' | grep -E "_(${name})$" | awk '{print $1}' | xargs -r docker rm -f 2>/dev/null || true
done
ok "Contenedores de servicios eliminados"

# 4. Purga general de contenedores detenidos (los que causan el KeyError ContainerConfig)
info "Purgando contenedores detenidos..."
docker container prune -f
ok "Contenedores detenidos purgados"

# 5. Eliminar imágenes del proyecto para rebuild 100% limpio
info "Eliminando imágenes del proyecto..."
docker images --format '{{.ID}} {{.Repository}}' \
  | grep -E 'olt_manager|olt-manager' \
  | awk '{print $1}' \
  | xargs -r docker rmi -f 2>/dev/null && ok "Imágenes del proyecto eliminadas" || info "Sin imágenes previas del proyecto"

# 6. Limpiar volúmenes huérfanos (NO elimina postgres_data si está en uso)
info "Limpiando volúmenes huérfanos..."
docker volume prune -f
ok "Volúmenes huérfanos eliminados"

# 7. Limpiar build cache
info "Limpiando build cache..."
docker builder prune -f 2>/dev/null || true
ok "Build cache limpiado"

echo ""
echo -e "${YELLOW}══════════════════════════════════════════${NC}"
echo -e "${YELLOW}   Construyendo y levantando servicios... ${NC}"
echo -e "${YELLOW}══════════════════════════════════════════${NC}\n"

docker-compose up --build --force-recreate
