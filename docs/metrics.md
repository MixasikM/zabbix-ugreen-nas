# UGREEN NAS (UGOS Pro) Zabbix Agent 2 — Metrics, Templates & Platform Reference

[English README](../README.md) | [Русский README](../README.ru.md) | [Changelog](../CHANGELOG.md) | [Website](https://mixasikm.github.io/zabbix-ugreen-nas/)

Factual reference for `MixasikM/zabbix-ugreen-nas` — **Zabbix Agent 2** for **UGREEN NAS (UGOS Pro)** across Zabbix `6.0`, `7.0`, `7.4`, and `8.0` LTS. Update this file whenever `scripts/ugos-metrics.py`, `zabbix_agent2.d/ugos.conf`, `Dockerfile`, or templates change.

## 1. Repository Artifacts

| File | Purpose |
| :--- | :--- |
| [`Dockerfile`](../Dockerfile) | Parameterized `ARG ZBX_BRANCH=8.0` on `zabbix/zabbix-agent2:alpine-${ZBX_BRANCH}-latest`. Installs `python3`, `btrfs-progs`, and `nut` (`upsc`). Copies `scripts/ugos-metrics.py` to `/usr/local/bin/` and `ugos.conf` to `/etc/zabbix/zabbix_agent2.d/plugins.d/ugos.conf` only (matches default `Include=`). Includes OCI labels. |
| [`.github/workflows/build.yml`](../.github/workflows/build.yml) | Matrix build for `6.0`, `7.0`, `7.4`, and `8.0` (`linux/amd64,linux/arm64`). Publishes `:6.0`, `:7.0`, `:7.4`, `:8.0`, and `:latest` (`8.0`) to Docker Hub (`mixasikm/zabbix-ugreen-nas`) and GHCR (`ghcr.io/mixasikm/zabbix-ugreen-nas`) with identical multi-arch digests. Runs on push to `main`, weekly Monday `04:00 UTC` schedule, and manual dispatch. |
| [`scripts/ugos-metrics.py`](../scripts/ugos-metrics.py) | Stdlib-only Python helper invoked by `ugos.conf`. Avoids shell/regex interpolation bugs and exits non-zero with `ERROR: ...` on critical failures instead of silent fake values. |
| [`zabbix_agent2.d/ugos.conf`](../zabbix_agent2.d/ugos.conf) | Defines all `ugos.*` UserParameters loaded by Zabbix Agent 2. |
| [`docker-compose.yml`](../docker-compose.yml) | Example Compose config using `mixasikm/zabbix-ugreen-nas` (mirror: `ghcr.io/mixasikm/zabbix-ugreen-nas`) and official `zabbix/zabbix-agent2` variables (`ZBX_SERVER_HOST`, `ZBX_PASSIVESERVERS`, `ZBX_ACTIVESERVERS`, `ZBX_TLSPSK`), default port `10055`, optional `:ro` mounts for `/volume*` and `/etc/nut`. |
| [`install.sh`](../install.sh) | CLI installer supporting `--server`, `--server-active`, `--host`, `--version <6.0\|7.0\|7.4\|8.0\|latest>`, `--port`, `--btrfs-volume`, `--psk-id`, `--psk-key`. |
| [`templates/`](../templates/) | Zabbix `7.0` export templates (compatible with `7.0`, `7.4`, `8.0`; `72`-column dashboard grid). |
| [`templates/6.0/`](../templates/6.0/) | Zabbix `6.0` export templates (`groups:`, `24`-column dashboard grid, classic graphs). |

## 2. Official Base Images & Built Sizes (Dec 2026)

| Branch | Built Agent 2 version | Local amd64 image size | Base OS | EOL / Support |
| :--- | :--- | :--- | :--- | :--- |
| `6.0` | `6.0.49` | `~191 MiB` | `alpine:3.25` | EOL `2027-02-28` |
| `7.0` | `7.0.33` | `~197 MiB` | `alpine:3.25` | Full `2027-06-30`, EOL `2029-06-30` |
| `7.4` | `7.4.17` | `~201 MiB` | `alpine:3.25` | Security-only `2027-05-31` |
| `8.0` (`:latest`) | `8.0.1` | `~236 MiB` | `alpine:3.25` | Full `2029-11-30`, EOL `2031-11-30` |

* **Default container user in base image:** `USER 1997` (`zabbix`). Compose defaults to `user: "0:0"` + `privileged: true` for full DMI/SMART/fan/Btrfs/Docker access. Verified on DXP6800 Pro under `USER 1997` + `group_add` (`docker` GID) + `cap_add: [SYS_RAWIO]` + `network_mode: host` (no `privileged: true`): `OS_VERSION`, `mdadm`, Btrfs, `hwmon`, NUT UPS (`ups0`), and Docker work, while DMI serial, `/proc/it86/fan` (`[]`), and `smartctl` (`/dev/sda` `root:disk`, `/dev/nvme0` `root:root`) require `root`.
* **Entrypoint:** `6.0` = `["/sbin/tini","--","/usr/bin/docker-entrypoint.sh"]`, `7.0`/`7.4` = `["/usr/bin/docker-entrypoint.sh"]`, `8.0` = `["/usr/bin/docker-entrypoint"]`. Supported env vars on all 4 branches: `ZBX_SERVER_HOST` (defaults to `zabbix-server` if unset), `ZBX_SERVER_PORT`, `ZBX_PASSIVESERVERS`, `ZBX_ACTIVESERVERS`, `ZBX_PASSIVE_ALLOW`, `ZBX_ACTIVE_ALLOW`, `ZBX_TLSPSKIDENTITY`, `ZBX_TLSPSK`, `ZBX_TLSPSKFILE`.

## 3. `ugos.*` UserParameters

| Key | Source / behavior | In templates | Notes / requirements |
| :--- | :--- | :--- | :--- |
| `ugos.version` | `OS_VERSION=` in `/host/etc/os-release` (fallback `PRETTY_NAME`) | Yes (`OS_FULL`) | Reports actual UGOS Pro version (e.g. `1.21.1.0016`, `1.22.1.0022`). |
| `ugos.model` | `/host/sys/class/dmi/id/product_name` | Yes (`MODEL`) | e.g. `DXP4800 Plus`, `DXP6800 Pro`. |
| `ugos.serial` | `/host/sys/class/dmi/id/product_serial` | Yes (`SERIALNO_A`) | Typically requires root read access. |
| `ugos.vendor` | `/host/sys/class/dmi/id/sys_vendor` | Yes (`VENDOR`) | e.g. `UGREEN`. |
| `ugos.bios.date` | `/host/sys/class/dmi/id/bios_date` | Yes (`DATE_HW_INSTALL`) | BIOS release date. |
| `ugos.arch` | `uname -m` | Yes (`HARDWARE`) | `x86_64` or `aarch64`. |
| `ugos.kernel` | `uname -r` | Yes (`OS_SHORT`) | Linux kernel release. |
| `ugos.ip` | `ip route get 1.1.1.1` (fallback `ip route show default` + `ip addr`) | Yes (`OOB_IP`) | Works in offline/airgapped networks. |
| `ugos.gateway` | `ip route get 1.1.1.1` (fallback `ip route show default`) | Yes (`OOB_ROUTER`) | Works in offline/airgapped networks. |
| `ugos.mac` | `/host/sys/class/net/<dev>/address` via default route | Yes (`MACADDRESS_A`) | Works in offline/airgapped networks. |
| `ugos.fan.discovery` | `/host/proc/it86/fan` + fallback `/host/sys/class/hwmon/hwmon*/fan*_input` | Yes (LLD) | Verified on UGOS Pro kernel `6.18.15` (DXP6800 Pro): `/proc/it86/fan` shows mode `--w--w--w-` but **is readable as `root`**, discovering `cpufan`, `sysfan1`, `sysfan2`. Requires `user: "0:0"` (non-root returns `[]`). |
| `ugos.fan.speed[*]` | Exact key match against `it86` or `hwmon:<chip>:<sensor>` | Yes (LLD prototype) | Fails loudly (`ERROR: ...`) if key is missing/unreadable. |
| `ugos.temp.discovery` | Scans `/host/sys/class/hwmon/hwmon*/temp*_input` | Yes (LLD) | Skips empty/unreadable sensors (such as failed NVMe drives). |
| `ugos.board.temp[*]` | `1`/empty picks `coretemp` (`Package`) -> `k10temp` -> `zenpower` -> `spd5118` -> `acpitz` -> `thermal_zone0`; or accepts `{#SENSORID}` | Yes (`[1]` + LLD prototype) | Avoids frozen `acpitz` (`27.8°C`) and arbitrary `find \| head -n 1`. Warning trigger set to `>80°C` for 5m. |
| `ugos.mdstat.discovery` | Parses `/host/proc/mdstat` | Yes (LLD) | Fails loudly if `/proc/mdstat` is missing or unreadable. |
| `ugos.mdstat.degraded[*]` | Empty `[]` counts all degraded/inactive arrays; `[mdN]` checks exact array name (matches `inactive`, `[U_]*_[U_]*`, or `(F)`) | Yes (`[]` + LLD prototype) | Never returns silent `0` on read error. Exact match avoids `md1` colliding with `md10`. Handles `active (auto-read-only)` properly. |
| `ugos.btrfs.discovery` | Parses `/host/proc/mounts` for unique `/volumeN` (or `/host/volumeN`) Btrfs devices accessible inside container | Yes (LLD) | Mount volumes read-only (e.g. `/volume1:/host/volume1:ro`) to discover them; emitted `{#BTRFSVOL}` strips the `/host` prefix. |
| `ugos.btrfs.errors[*]` | Sums counters from `btrfs device stats <path>` (maps `/volumeN` -> `/host/volumeN`) | Yes (LLD prototype) | Fails loudly if `btrfs` is missing, path is not a mounted Btrfs filesystem, or command fails. |
| `ugos.ups.discovery[*]` | Runs `upsc -l [host]`; returns `[]` when no host argument is given and `/host/etc/nut/ups.conf` is absent/unmounted or has no `[ups]` sections | Yes (LLD `[]`) | Does **not** read Alpine's root-only `/etc/nut/ups.conf` stub. Mount `/etc/nut:/host/etc/nut:ro` for local discovery. Works under `USER 1997` with `network_mode: host`. |
| `ugos.ups.charge[*]` | `upsc <name>[@<host>] battery.charge` (`[ups]` or `[ups,host]`) | Yes (LLD prototype) | Uses two comma-separated args to avoid Zabbix's blocked `@` character (`UnsafeUserParameters=0`). |
| `ugos.ups.status[*]` | `upsc <name>[@<host>] ups.status` (`[ups]` or `[ups,host]`) | Yes (LLD prototype) | Alert triggers when status does not contain `OL`. Fails loudly on `upsc` errors and strips Alpine's benign `Init SSL without certificate database` notice. |
| `ugos.docker.ping` / `ugos.docker.info` | `Alias=` in `ugos.conf` forwarding to built-in `docker.ping` / `docker.info` | Active templates only | Feeds dependent `ugos.docker.containers.*` and `ugos.docker.images.total` items without colliding with `Docker by Zabbix agent 2` (`docker.*`). |

## 4. Templates & Dashboard Design

Assign **only one** template per host:

| Template | Zabbix versions | Linked parent templates | Dashboard grid | Docker mode |
| :--- | :--- | :--- | :--- | :--- |
| `templates/template_ugreen_nas.yaml` | `7.0`, `7.4`, `8.0` | `Linux by Zabbix agent`, `Docker by Zabbix agent 2` | `72` columns (`svggraph`, `gauge`, `item`, `problems`) | Passive via linked template |
| `templates/template_ugreen_nas_active.yaml` | `7.0`, `7.4`, `8.0` | `Linux by Zabbix agent active` | `72` columns (`svggraph`, `gauge`, `item`, `problems`) | Native `ZABBIX_ACTIVE` via `ugos.docker.*` aliases (no conflict with `Docker by Zabbix agent 2`) |
| `templates/6.0/template_ugreen_nas.yaml` | `6.0` LTS | `Linux by Zabbix agent`, `Docker by Zabbix agent 2` | `24` columns (`ITEM`, `GRAPH_CLASSIC`, `GRAPH_PROTOTYPE`) | Passive via linked template |
| `templates/6.0/template_ugreen_nas_active.yaml` | `6.0` LTS | `Linux by Zabbix agent active` | `24` columns (`ITEM`, `GRAPH_CLASSIC`, `GRAPH_PROTOTYPE`) | Native `ZABBIX_ACTIVE` via `ugos.docker.*` aliases + embedded `UGOS Docker: Containers` graph |

> **Import warning (upgraded Zabbix DBs from 5.0 or earlier):** Zabbix YAML `templates:` links match by `name:` only (UUID/hostid cannot be used). Because Zabbix does not rename built-in templates during upgrades, servers migrated from `5.0` or earlier may still carry `Template OS Linux by Zabbix agent [active]` or `Template App Docker`. Importing these files as-is will fail until you either update those built-in templates from the official Zabbix export (same UUIDs, updates in place — check older agent versions first) or edit the `templates:` block in the YAML before importing.

* **Zabbix 7.0+ graph patterns:** CPU uses `*CPU utilization` (matches both `Linux: CPU utilization` and older migrated `CPU utilization`); network uses `*Bits received` / `*Bits sent`.
* **No official active Docker template** exists in Zabbix `6.0`, `7.0`, or `8.0`, so both active templates include native `ZABBIX_ACTIVE` Docker items directly (no inbound agent port required).

### Expected Built-In Template Noise on UGOS Pro (Not `ugos.conf` Bugs)

* `system.sw.packages` becomes unsupported inside Alpine containers (host `dpkg` database is not present).
* `docker.kernel_mem.enabled` and `docker.kernel_mem_tcp.enabled` can fail JSON preprocessing on newer kernels (`6.18.15`).
* `docker.networks.*` can report `json: unsupported value: NaN.` on some containers, and short-lived Swarm task containers may briefly report `No such container`.

## 5. UGOS Pro Guardrails

* **Never bind-mount** host `/var/run/dbus` or `/run/dbus` into containers (breaks `app_serv.service` and hides UGOS desktop icons).
* **UGOS Container Manager SQLite DB** (`/volume1/@appstore/com.ugreen.docker/db/docker_info_log.db`): custom compose projects in table `compose` must have `app_id = NULL` (SQL `NULL`, never `''`).
* **Ports:** default Zabbix Agent 2 port `10050` may conflict with a host agent or Zabbix Proxy; repository defaults use `10055`.
