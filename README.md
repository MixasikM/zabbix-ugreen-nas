# Zabbix Agent 2 for UGREEN NAS (UGOS Pro)

[![Docker Multi-Arch](https://img.shields.io/badge/docker-amd64%20%7C%20arm64-blue)](https://github.com/MixasikM/zabbix-ugreen-nas/pkgs/container/zabbix-ugreen-nas)
[![Zabbix](https://img.shields.io/badge/zabbix-6.0%20%7C%207.0%20LTS%20%7C%207.4%20%7C%208.0%20LTS-orange)](#image-tags--zabbix-compatibility)
[![UGOS Pro](https://img.shields.io/badge/UGOS%20Pro-Supported-green)](https://www.ugreen.com)

**English** | [Русский](README.ru.md)

Pre-configured **Zabbix Agent 2** Docker image and templates for **UGREEN NAS running UGOS Pro** (tested on DXP4800 Plus and DXP6800 Pro, `amd64` and `arm64`). Deploys through UGOS Container Manager without SSH, developer certificates (`ugdev.sig`), or sending serial numbers/MAC addresses to the vendor.

## What Is Included

* **Multi-branch, multi-arch Docker image:** `ghcr.io/mixasikm/zabbix-ugreen-nas` built for `linux/amd64` and `linux/arm64` on Zabbix `6.0`, `7.0`, `7.4`, and `8.0` LTS (bundles `python3`, `btrfs-progs`, and `nut` for `upsc`, plus `smartmontools` from the base image).
* **UGOS Pro metrics helper & config:** [`scripts/ugos-metrics.py`](scripts/ugos-metrics.py) and [`zabbix_agent2.d/ugos.conf`](zabbix_agent2.d/ugos.conf) for `OS_VERSION` inventory, offline-safe IP/gateway/MAC detection, deterministic `hwmon` temperatures, fan discovery, `mdadm` RAID discovery and degradation checks, Btrfs error counters, and NUT UPS monitoring.
* **No fake healthy fallbacks:** failed RAID, Btrfs, temperature, or UPS checks return errors (`ERROR: ...`) instead of silent `0`, `100`, or `OL` values.
* **Templates for Zabbix 7.0+ (7.0 / 7.4 / 8.0) and Zabbix 6.0 LTS (assign only one template per host):**
  * Zabbix `7.0` / `7.4` / `8.0` (`72`-column dashboard):
    * Passive: [`templates/template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml)
    * Active (includes native `ZABBIX_ACTIVE` Docker items): [`templates/template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml)
  * Zabbix `6.0` LTS (`24`-column dashboard, classic graphs):
    * Passive: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml)
    * Active (includes native `ZABBIX_ACTIVE` Docker items): [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml)

## Documentation

* [docs/metrics.md](docs/metrics.md) — full list of `ugos.*` metrics, host mounts, templates, and UGOS Pro limitations
* [CHANGELOG.md](CHANGELOG.md) — release history and breaking tag changes
* [README.ru.md](README.ru.md) — Russian version

## Image Tags & Zabbix Compatibility

Zabbix rule: **Agent 2 must not be newer than the Zabbix Server major version.**

| Image tag | Base image | Tested agent | Notes |
| :--- | :--- | :--- | :--- |
| `:8.0`, `:latest` | `zabbix/zabbix-agent2:alpine-8.0-latest` | `8.0.1` (~236 MiB) | Default `latest` tag; full support through 2029-11-30 |
| `:7.4` | `zabbix/zabbix-agent2:alpine-7.4-latest` | `7.4.17` (~201 MiB) | Security-only through 2027-05-31 |
| `:7.0` | `zabbix/zabbix-agent2:alpine-7.0-latest` | `7.0.33` (~197 MiB) | **Pin this tag for Zabbix 7.0 LTS servers** |
| `:6.0` | `zabbix/zabbix-agent2:alpine-6.0-latest` | `6.0.49` (~191 MiB) | Legacy; Zabbix 6.0 LTS reaches EOL on 2027-02-28 |

> **Upgrading from an older `:latest` image:** `:latest` now targets Zabbix `8.0` LTS. If your Zabbix Server runs `7.0 LTS`, change your image tag to `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0` before pulling.

Images are rebuilt weekly via GitHub Actions to pick up upstream Zabbix patch releases and Alpine updates.

## Deployment via UGOS Container Manager (No SSH)

1. Open **Container Manager** in UGOS Pro -> **Project** -> **Create project**.
2. Set **Name** to `zabbix-agent2` and choose a storage folder (for example, `docker/zabbix-agent2`).
3. Paste [`docker-compose.yml`](docker-compose.yml) (or import it) and adjust the tag and server address:

```yaml
services:
  zabbix-agent2:
    image: ghcr.io/mixasikm/zabbix-ugreen-nas:8.0  # Use :7.0 for Zabbix 7.0 LTS servers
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
5. Import **one** matching template into Zabbix (**Data collection** -> **Templates** -> **Import**):
   * Zabbix `7.0` / `7.4` / `8.0`: [`template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) (passive) or [`template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) (active)
   * Zabbix `6.0` LTS: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) (passive) or [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) (active)
6. Link that template to your NAS host in Zabbix.

### Minimal Permissions Note

`user: "0:0"` + `privileged: true` is the default so DMI serial numbers, `/proc/it86/fan` speeds (readable as `root` even with mode `--w--w--w-` on kernel `6.18.15`), S.M.A.R.T., `mdadm`, Btrfs stats, and `docker.sock` all work out of the box on UGOS Pro. Under non-root `USER 1997` with `group_add: ["<docker_gid>"]` (`getent group docker` on the NAS), `OS_VERSION`, model, `mdadm`, Btrfs stats, `hwmon` temperatures, and Docker checks still work, while DMI serial and `/proc/it86/fan` are unavailable.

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

## Planned Updates

* Enable optional Docker Hub mirror (`DOCKERHUB_USERNAME` / `DOCKERHUB_TOKEN` in GitHub Actions) for native UGOS Container Manager search alongside GHCR.
* Verify minimal-privilege behavior for `smartctl` and NUT over `--net host` without `privileged: true`.
* Add Zabbix `8.0`-specific standalone dashboard exports later if needed.

## License

This repository's scripts, configurations, templates, and documentation are released under the [MIT License](LICENSE). The built Docker images are derived from official `zabbix/zabbix-agent2` images, whose Zabbix software remains licensed under AGPL-3.0.

## Keywords & Scope

UGREEN NAS monitoring, UGOS Pro, DXP4800 Plus, DXP6800 Pro, Zabbix Agent 2 Docker, Zabbix 6.0 LTS, Zabbix 7.0 LTS, Zabbix 7.4, Zabbix 8.0 LTS, multi-arch `amd64`/`arm64`, Linux `mdadm` RAID monitoring, Btrfs errors, `hwmon` temperatures, S.M.A.R.T., Docker active checks, NUT UPS.
