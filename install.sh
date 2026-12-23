#!/bin/bash
# Zabbix Agent 2 for UGREEN NAS (UGOS Pro) Installer Script

set -euo pipefail

ZBX_SERVER=""
ZBX_SERVER_ACTIVE=""
ZBX_HOSTNAME="Ugreen-NAS"
ZBX_VERSION="latest"
ZBX_PORT="10055"
ZBX_PSK_ID=""
ZBX_PSK_KEY=""
BTRFS_VOLUMES=()

usage() {
  cat <<'EOF'
Usage: install.sh [options]

Options:
  --server <ip|fqdn>         Zabbix Server/Proxy for passive (and default active) checks
  --server-active <ip|fqdn>  Zabbix Server/Proxy for active checks (optional)
  --host <name>              Hostname registered in Zabbix Frontend (default: Ugreen-NAS)
  --version <tag>            Image branch tag: 6.0, 7.0, 7.4, 8.0, or latest (default: latest = 8.0)
  --port <port>              Agent ListenPort (default: 10055, avoids 10050 conflicts)
  --psk-id <identity>        Optional TLS-PSK identity
  --psk-key <hex>            Optional 64-char hex TLS-PSK key
  --btrfs-volume <path>      Mount a host volume read-only for Btrfs stats (repeatable, e.g. /volume1)
  -h, --help                 Show this help message
EOF
}

require_arg() {
  if [ "$#" -lt 2 ] || [ -z "$2" ] || [[ "$2" == -* ]]; then
    echo "Error: $1 requires a value." >&2
    exit 1
  fi
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --server)
      require_arg "$@"
      ZBX_SERVER="$2"
      shift 2
      ;;
    --server-active)
      require_arg "$@"
      ZBX_SERVER_ACTIVE="$2"
      shift 2
      ;;
    --host)
      require_arg "$@"
      ZBX_HOSTNAME="$2"
      shift 2
      ;;
    --version)
      require_arg "$@"
      ZBX_VERSION="$2"
      shift 2
      ;;
    --port)
      require_arg "$@"
      ZBX_PORT="$2"
      shift 2
      ;;
    --psk-id)
      require_arg "$@"
      ZBX_PSK_ID="$2"
      shift 2
      ;;
    --psk-key)
      require_arg "$@"
      ZBX_PSK_KEY="$2"
      shift 2
      ;;
    --btrfs-volume)
      require_arg "$@"
      BTRFS_VOLUMES+=("$2")
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$ZBX_VERSION" in
  6.0|7.0|7.4|8.0|latest)
    ;;
  *)
    echo "Error: unsupported --version '$ZBX_VERSION' (expected: 6.0, 7.0, 7.4, 8.0, or latest)." >&2
    exit 1
    ;;
esac

if [ -z "$ZBX_SERVER" ] && [ -z "$ZBX_SERVER_ACTIVE" ]; then
  echo "======================================================"
  echo "  UGREEN NAS (UGOS Pro) Zabbix Agent 2 Installer"
  echo "======================================================"
  echo "Note: image tag 'latest' tracks Zabbix 8.0 LTS."
  echo "Use --version 7.0 for Zabbix 7.0 LTS servers."
  read -r -p "Enter Zabbix Server / Proxy IP or FQDN: " ZBX_SERVER || true
fi

if [ -z "$ZBX_SERVER" ] && [ -z "$ZBX_SERVER_ACTIVE" ]; then
  echo "Error: --server or --server-active is required." >&2
  exit 1
fi

if { [ -n "$ZBX_PSK_ID" ] && [ -z "$ZBX_PSK_KEY" ]; } || { [ -z "$ZBX_PSK_ID" ] && [ -n "$ZBX_PSK_KEY" ]; }; then
  echo "Error: both --psk-id and --psk-key must be specified together." >&2
  exit 1
fi

IMAGE="mixasikm/zabbix-ugreen-nas:${ZBX_VERSION}"
# Mirror: ghcr.io/mixasikm/zabbix-ugreen-nas:${ZBX_VERSION}

if [ "$ZBX_VERSION" = "latest" ]; then
  echo "Note: tag 'latest' targets Zabbix 8.0 LTS. Use --version 7.0 if your server runs 7.0 LTS."
fi

echo "--> Pulling ${IMAGE}..."
docker pull "$IMAGE"

echo "--> Stopping existing zabbix-agent2 container if present..."
docker stop zabbix-agent2 2>/dev/null || true
docker rm zabbix-agent2 2>/dev/null || true

ENV_FLAGS=(
  -e "ZBX_HOSTNAME=${ZBX_HOSTNAME}"
  -e "ZBX_LISTENPORT=${ZBX_PORT}"
  -e "ZBX_TIMEOUT=20"
)

if [ -n "$ZBX_SERVER" ] && { [ -z "$ZBX_SERVER_ACTIVE" ] || [ "$ZBX_SERVER_ACTIVE" = "$ZBX_SERVER" ]; }; then
  # Single server handles both passive and active checks
  ENV_FLAGS+=(-e "ZBX_SERVER_HOST=${ZBX_SERVER}")
elif [ -n "$ZBX_SERVER" ] && [ -n "$ZBX_SERVER_ACTIVE" ]; then
  # Clear ZBX_SERVER_HOST so the entrypoint does not prepend default "zabbix-server"
  ENV_FLAGS+=(
    -e "ZBX_SERVER_HOST="
    -e "ZBX_PASSIVESERVERS=${ZBX_SERVER}"
    -e "ZBX_ACTIVESERVERS=${ZBX_SERVER_ACTIVE}"
  )
else
  # Active-only mode
  ENV_FLAGS+=(
    -e "ZBX_SERVER_HOST="
    -e "ZBX_PASSIVE_ALLOW=false"
    -e "ZBX_ACTIVESERVERS=${ZBX_SERVER_ACTIVE}"
  )
fi

if [ -n "$ZBX_PSK_ID" ] && [ -n "$ZBX_PSK_KEY" ]; then
  ENV_FLAGS+=(
    -e "ZBX_TLSCONNECT=psk"
    -e "ZBX_TLSACCEPT=psk"
    -e "ZBX_TLSPSKIDENTITY=${ZBX_PSK_ID}"
    -e "ZBX_TLSPSK=${ZBX_PSK_KEY}"
  )
fi

VOLUME_FLAGS=(
  -v /proc:/host/proc:ro
  -v /sys:/host/sys:ro
  -v /dev:/dev:ro
  -v /etc/os-release:/host/etc/os-release:ro
  -v /var/run/docker.sock:/var/run/docker.sock:ro
)

for vol in "${BTRFS_VOLUMES[@]}"; do
  clean_vol="/${vol#/}"
  VOLUME_FLAGS+=(-v "${clean_vol}:/host${clean_vol}:ro")
done

echo "--> Launching Zabbix Agent 2 container..."
docker run -d \
  --name zabbix-agent2 \
  --user 0:0 \
  --restart always \
  --net host \
  --privileged \
  --cap-add SYS_RAWIO \
  "${VOLUME_FLAGS[@]}" \
  "${ENV_FLAGS[@]}" \
  "$IMAGE"

echo "======================================================"
echo " Zabbix Agent 2 is running on UGREEN NAS"
echo " Image         : ${IMAGE}"
echo " Passive Server: ${ZBX_SERVER:-disabled}"
echo " Active Server : ${ZBX_SERVER_ACTIVE:-${ZBX_SERVER}}"
echo " Hostname      : ${ZBX_HOSTNAME}"
echo " Listen Port   : ${ZBX_PORT}"
if [ -n "$ZBX_PSK_ID" ]; then
  echo " PSK Identity  : ${ZBX_PSK_ID}"
fi
echo "======================================================"
