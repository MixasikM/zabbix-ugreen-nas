# Zabbix Agent 2 for UGREEN NAS (UGOS Pro)

[![Docker Hub](https://img.shields.io/badge/Docker%20Hub-amd64%20%7C%20arm64-2496ED)](https://hub.docker.com/r/mixasikm/zabbix-ugreen-nas)
[![GHCR Mirror](https://img.shields.io/badge/GHCR-mirror-blue)](https://github.com/MixasikM/zabbix-ugreen-nas/pkgs/container/zabbix-ugreen-nas)
[![Build](https://github.com/MixasikM/zabbix-ugreen-nas/actions/workflows/build.yml/badge.svg)](https://github.com/MixasikM/zabbix-ugreen-nas/actions/workflows/build.yml)
[![Zabbix](https://img.shields.io/badge/zabbix-6.0%20%7C%207.0%20LTS%20%7C%207.4%20%7C%208.0%20LTS-orange)](#image-tags--zabbix-compatibility)
[![UGOS Pro](https://img.shields.io/badge/UGOS%20Pro-Guardrails-green)](docs/metrics.md#5-ugos-pro-guardrails)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

**English** | [Русский](README.ru.md) | [Docs](docs/metrics.md) | [Changelog](CHANGELOG.md) | [Website](https://mixasikm.github.io/zabbix-ugreen-nas/) | [Issues](https://github.com/MixasikM/zabbix-ugreen-nas/issues)

Pre-configured **Zabbix Agent 2** Docker image and templates for **UGREEN NAS running UGOS Pro** (`amd64` and `arm64`, Zabbix `6.0`, `7.0`, `7.4`, and `8.0` LTS). Monitors **RAID (`mdadm`)**, Btrfs errors, **`hwmon` temperatures**, **fan speed**, **S.M.A.R.T.** disks, Docker containers, and NUT UPS units over optional **TLS PSK** — deployed through UGOS Container Manager with **no SSH**, no developer certificate (`ugdev.sig`), and no vendor telemetry.

> **Breaking tag change:** `:latest` now points to Zabbix `8.0` LTS. If your Zabbix Server runs `7.0 LTS`, pin `mixasikm/zabbix-ugreen-nas:7.0` (or mirror `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0`) before pulling.

## What Is Included

* **Multi-branch, multi-arch Docker image:** `mixasikm/zabbix-ugreen-nas` (mirror: `ghcr.io/mixasikm/zabbix-ugreen-nas`) built for `linux/amd64` and `linux/arm64` on Zabbix `6.0`, `7.0`, `7.4`, and `8.0` LTS (bundles `python3`, `btrfs-progs`, and `nut` for `upsc`, plus `smartmontools` from the base image).
* **UGOS Pro metrics helper & config:** [`scripts/ugos-metrics.py`](scripts/ugos-metrics.py) and [`zabbix_agent2.d/ugos.conf`](zabbix_agent2.d/ugos.conf) for `OS_VERSION` inventory, offline-safe IP/gateway/MAC detection, deterministic `hwmon` temperatures, fan discovery, `mdadm` RAID discovery and degradation checks, Btrfs error counters, and NUT UPS monitoring.
* **No fake healthy fallbacks:** failed RAID, Btrfs, temperature, or UPS checks return errors (`ERROR: ...`) instead of silent `0`, `100`, or `OL` values.

### Templates (Assign Only One Template per Host)

| Zabbix version | Mode | Template | Dashboard grid | Docker checks |
| :--- | :--- | :--- | :--- | :--- |
| `7.0`, `7.4`, `8.0` | Passive | [`templates/template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) | `72` columns | Links `Docker by Zabbix agent 2` |
| `7.0`, `7.4`, `8.0` | Active | [`templates/template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) | `72` columns | Built-in `ZABBIX_ACTIVE` Docker summary (`ugos.docker.*`) |
| `6.0` LTS | Passive | [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) | `24` columns | Links `Docker by Zabbix agent 2` |
| `6.0` LTS | Active | [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) | `24` columns | Built-in `ZABBIX_ACTIVE` Docker summary (`ugos.docker.*`) + graph |

> **Coexisting with official Docker/NUT templates:** active templates use `ugos.docker.*` aliases (`Alias=` in `ugos.conf`) and all UPS keys use `ugos.ups.*`, so you can also link official `Docker by Zabbix agent 2` (for per-container stats) or a NUT template on the same host with no key conflicts. Note: `ugos.docker.*` requires the updated container image containing the `Alias=` lines.

> **Import warning (Zabbix servers upgraded from 5.0 or earlier):** these templates link to `Linux by Zabbix agent`, `Linux by Zabbix agent active`, and `Docker by Zabbix agent 2` (standard names since Zabbix 5.4/6.0). Zabbix does not rename built-in templates during upgrades. If your server still has `Template OS Linux by Zabbix agent [active]` or `Template App Docker`, **import will fail** until you either update those built-in templates from the official Zabbix export (same UUIDs, updates in place) or change the names in the YAML `templates:` block before importing.

## Documentation

* [docs/metrics.md](docs/metrics.md) — full list of `ugos.*` metrics, host mounts, templates, and UGOS Pro guardrails
* [CHANGELOG.md](CHANGELOG.md) — release history and breaking tag changes
* [README.ru.md](README.ru.md) — Russian version
* [Website](https://mixasikm.github.io/zabbix-ugreen-nas/) — project overview and guides

## Image Tags & Zabbix Compatibility

Zabbix rule: **Agent 2 must not be newer than the Zabbix Server major version.**

| Image tag | Base image | Tested agent | Notes |
| :--- | :--- | :--- | :--- |
| `:8.0`, `:latest` | `zabbix/zabbix-agent2:alpine-8.0-latest` | `8.0.1` (~236 MiB) | Default `latest` tag; full support through 2029-11-30 |
| `:7.4` | `zabbix/zabbix-agent2:alpine-7.4-latest` | `7.4.17` (~201 MiB) | Security-only through 2027-05-31 |
| `:7.0` | `zabbix/zabbix-agent2:alpine-7.0-latest` | `7.0.33` (~197 MiB) | **Pin this tag for Zabbix 7.0 LTS servers** |
| `:6.0` | `zabbix/zabbix-agent2:alpine-6.0-latest` | `6.0.49` (~191 MiB) | Legacy; Zabbix 6.0 LTS reaches EOL on 2027-02-28 |

Images are rebuilt weekly via GitHub Actions to pick up upstream Zabbix patch releases and Alpine updates.

## Deployment via UGOS Container Manager (No SSH)

1. Open **Container Manager** in UGOS Pro -> **Project** -> **Create project**.
2. Set **Name** to `zabbix-agent2` and choose a storage folder (for example, `docker/zabbix-agent2`).
3. Paste [`docker-compose.yml`](docker-compose.yml) (or import it) and adjust the tag and server address:

```yaml
services:
  zabbix-agent2:
    image: mixasikm/zabbix-ugreen-nas:8.0  # Use :7.0 for Zabbix 7.0 LTS servers (mirror: ghcr.io/mixasikm/zabbix-ugreen-nas:8.0)
    container_name: zabbix-agent2
    user: "0:0"
    restart: always
    network_mode: host
    privileged: true
    cap_add:
      - SYS_RAWIO
    volumes:
      - /proc:/host/proc:ro
      - /sys:/host/sys:ro
      - /dev:/dev:ro
      - /etc/os-release:/host/etc/os-release:ro
      - /var/run/docker.sock:/var/run/docker.sock:ro
      # Optional: enable Btrfs device error discovery/checks
      # - /volume1:/host/volume1:ro
      # - /volume2:/host/volume2:ro
      # Optional: enable NUT UPS discovery
      # - /etc/nut:/host/etc/nut:ro
    environment:
      ZBX_SERVER_HOST: "zabbix.example.com"       # Primary server/proxy for passive & active checks
      # ZBX_PASSIVESERVERS: "192.168.1.10"        # Extra IPs/FQDNs for passive checks only
      # ZBX_ACTIVESERVERS: "zabbix.example.com"   # Extra targets for active checks
      ZBX_HOSTNAME: "Ugreen-NAS"                  # Exact Host name configured in Zabbix
      ZBX_LISTENPORT: 10055                       # Avoids port 10050 conflicts with proxy/host agent
      ZBX_TIMEOUT: 20

      # Optional TLS-PSK encryption
      # ZBX_TLSCONNECT: "psk"
      # ZBX_TLSACCEPT: "psk"
      # ZBX_TLSPSKIDENTITY: "PSK_Ugreen_NAS"
      # ZBX_TLSPSK: "replace_with_64_char_hex_key"
```

> **Separate passive/active servers:** if you omit `ZBX_SERVER_HOST`, the official Zabbix entrypoint prepends `zabbix-server` to both `Server=` and `ServerActive=`. Set `ZBX_SERVER_HOST: ""` when you want to configure `ZBX_PASSIVESERVERS` and `ZBX_ACTIVESERVERS` independently.

4. Click **Deploy**.
5. Import **one** matching template into Zabbix (**Data collection** -> **Templates** -> **Import**; see the legacy template-name warning above if your Zabbix DB was upgraded from `5.0` or earlier):
   * Zabbix `7.0` / `7.4` / `8.0`: [`template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) (passive) or [`template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) (active)
   * Zabbix `6.0` LTS: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) (passive) or [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) (active)
6. Link that template to your NAS host in Zabbix.

### Minimal Permissions Note

`user: "0:0"` + `privileged: true` is the default so DMI serial numbers, `/proc/it86/fan` speeds (readable as `root` even with mode `--w--w--w-` on kernel `6.18.15`), S.M.A.R.T., `mdadm`, Btrfs stats, NUT UPS, and `docker.sock` all work out of the box on UGOS Pro. Verified on DXP6800 Pro under non-root `USER 1997` with `group_add: ["<docker_gid>"]` (`getent group docker` on the NAS), `cap_add: [SYS_RAWIO]`, and `network_mode: host` (no `privileged: true`):

* **Works:** `OS_VERSION`, `mdadm`, Btrfs discovery/errors, `hwmon` temperatures, NUT UPS (`upsd` over `host` network), and Docker checks.
* **Requires `root`:** DMI serial, `/proc/it86/fan` speeds (returns `[]`), and S.M.A.R.T. (`/dev/sda` is `root:disk` and `/dev/nvme0` is `root:root`, so `smart.disk.discovery` returns `[]` and `smartctl` reports `Permission denied`).

### Important UGOS Pro Guardrail

Never bind-mount host `/var/run/dbus` or `/run/dbus` into containers on UGOS Pro. Doing so overwrites the host D-Bus socket and breaks `app_serv.service` (desktop icons disappear in the UGOS web UI).

## Alternative: CLI Installer (SSH)

```bash
# Zabbix 8.0 LTS (default: --version latest)
curl -fsSL https://raw.githubusercontent.com/MixasikM/zabbix-ugreen-nas/main/install.sh | bash -s -- --server 192.168.1.10 --host Ugreen-NAS

# Zabbix 7.0 LTS with Btrfs volume mount and TLS-PSK
curl -fsSL https://raw.githubusercontent.com/MixasikM/zabbix-ugreen-nas/main/install.sh | bash -s -- \
  --version 7.0 \
  --server 192.168.1.10 \
  --host Ugreen-NAS \
  --port 10055 \
  --btrfs-volume /volume1 \
  --psk-id PSK_Ugreen_NAS \
  --psk-key replace_with_64_char_hex_key
```

Supported flags: `--server`, `--server-active`, `--host`, `--version <6.0|7.0|7.4|8.0|latest>`, `--port`, `--btrfs-volume` (repeatable), `--psk-id`, `--psk-key`.

## Monitoring Setup Examples

### Volumes & Btrfs Error Monitoring

1. List your Btrfs storage pools on the NAS (if you have SSH) or check your volume numbers in UGOS Storage Manager (`/volume1`, `/volume2`, ...):

```bash
awk '$3 == "btrfs" && $2 ~ /^\/volume[0-9]+$/ { print $1, $2 }' /proc/mounts
```

2. Add each volume read-only under `volumes:` in `docker-compose.yml` (or pass repeatable `--btrfs-volume /volume1 --btrfs-volume /volume2` to `install.sh`):

```yaml
    volumes:
      - /volume1:/host/volume1:ro
      - /volume2:/host/volume2:ro
```

3. Redeploy the project. The template runs `ugos.btrfs.discovery` (returns `[{"{#BTRFSVOL}": "/volume1"}, ...]`) and creates `ugos.btrfs.errors[{#BTRFSVOL}]` summing `btrfs device stats` counters (`0` = healthy; any non-zero count triggers an alert).

Quick check inside the container:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t ugos.btrfs.discovery
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.btrfs.errors[/volume1]'
```

* If a volume is not mounted into the container, discovery skips it instead of reporting fake `0` errors.
* Calling `ugos.btrfs.errors[1]` (an old non-path argument) or pointing at an unmounted path returns `ERROR: ...` so Zabbix marks it `Unsupported`.

### UPS Monitoring (NUT)

**Local USB UPS connected to the NAS (via UGOS UPS / NUT service):**

1. Mount `/etc/nut` read-only and keep `network_mode: host` so `upsc` can reach `127.0.0.1:3493`:

```yaml
    network_mode: host
    volumes:
      - /etc/nut:/host/etc/nut:ro
```

2. Verify inside the container:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.discovery[]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.status[ups0]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.charge[ups0]'
```

**Remote NUT server (on another NAS or Raspberry Pi):**

No `/etc/nut` mount is needed. Pass the remote host/IP as a **second comma-separated parameter** (Zabbix blocks `@` in item keys when `UnsafeUserParameters=0`):

```bash
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.discovery[192.168.1.50]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.status[ups0,192.168.1.50]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.charge[ups0,192.168.1.50]'
```

* If `/etc/nut/ups.conf` is not mounted or has no `[ups]` entries, `ugos.ups.discovery[]` safely returns `[]`.
* If `upsd` reports `Error: Data stale` or `Connection refused`, the item fails loudly as `ERROR: ...` instead of returning a fake `OL` / `100%` value. Fix the USB/NUT driver on the host before enabling alerts.
* All UPS keys use the `ugos.ups.*` prefix, so they do not conflict with official or community NUT templates.

### Docker Monitoring

Always mount the Docker socket read-only (and add `group_add: ["<docker_gid>"]` if running non-root `USER 1997`):

```yaml
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
```

Choose the monitoring depth you need:

| Setup | Templates linked to the NAS host | What you get | Inbound port |
| :--- | :--- | :--- | :--- |
| **Summary only (active)** | `UGREEN NAS UGOS Pro by Zabbix agent active` | `ugos.docker.ping`, `ugos.docker.containers.*` (running/stopped/paused/total), `ugos.docker.images.total`, daemon-down trigger, Docker tab | Not required |
| **Full per-container (passive)** | `UGREEN NAS UGOS Pro by Zabbix agent` | Everything from official `Docker by Zabbix agent 2` (per-container CPU/RAM/state discovery) + all `ugos.*` metrics | Required (`10055`) |
| **Active `ugos.*` + full per-container Docker** | `UGREEN NAS UGOS Pro by Zabbix agent active` **+** `Docker by Zabbix agent 2` | Best of both: active `ugos.*` checks plus per-container stats from the official Docker template, **with zero key conflicts** | Required for passive Docker |

Quick check inside the container:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t ugos.docker.ping
docker exec zabbix-agent2 zabbix_agent2 -t docker.ping
```

* The active templates use `Alias=ugos.docker.ping:docker.ping` and `Alias=ugos.docker.info:docker.info` in `ugos.conf`. Make sure your container image includes those lines before importing the updated active template.
* When using `Docker by Zabbix agent 2` on newer UGOS kernels (`6.18.x`), `docker.kernel_mem.enabled` and `docker.kernel_mem_tcp.enabled` commonly turn `Unsupported` because Docker omits `$.KernelMemory*` from `/info` JSON. That is expected upstream template noise.

## Planned Updates

* Add Zabbix `8.0`-specific standalone dashboard exports later if needed.

## License

This repository's scripts, configurations, templates, and documentation are released under the [MIT License](LICENSE). The built Docker images are derived from official `zabbix/zabbix-agent2` images, whose Zabbix software remains licensed under AGPL-3.0.

## Tested Hardware & Scope

* **Hardware:** UGREEN NAS running UGOS Pro — tested on `DXP4800 Plus` and `DXP6800 Pro` (`linux/amd64` runtime verified; `linux/arm64` built via CI multi-arch Buildx/QEMU).
* **Zabbix versions:** `6.0 LTS`, `7.0 LTS`, `7.4`, and `8.0 LTS` (both passive and active-only templates tested end-to-end against matching Zabbix servers on `amd64`).
* **Monitoring scope:** `OS_VERSION` and DMI inventory, `mdadm` RAID discovery/degradation, Btrfs device error counters, `hwmon` temperatures, `/proc/it86/fan` speeds, S.M.A.R.T. disks, Docker containers/images, and NUT UPS units.
