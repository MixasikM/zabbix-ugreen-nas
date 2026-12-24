# Changelog

[English README](README.md) | [Русский README](README.ru.md) | [Metrics Reference](docs/metrics.md) | [Website](https://mixasikm.github.io/zabbix-ugreen-nas/)

All notable changes to this project are documented here.

## 2026-12-24 — Non-Conflicting Active Docker Aliases (`ugos.docker.*`)

### Breaking Changes
* Active templates now use `ugos.docker.ping`, `ugos.docker.info`, `ugos.docker.containers.*`, and `ugos.docker.images.total` (via `Alias=ugos.docker.ping:docker.ping` and `Alias=ugos.docker.info:docker.info` in `ugos.conf`) so the official `Docker by Zabbix agent 2` template can be linked on the same host without key collisions. Update the container image before importing the updated active templates.

## 2026-12-22 — Multi-Branch Release (Zabbix 6.0 / 7.0 / 7.4 / 8.0)

### Breaking Changes
* **`:latest` tag moves from Zabbix `7.0` to Zabbix `8.0` LTS.** Deployments connected to Zabbix `7.0` LTS servers must pin `mixasikm/zabbix-ugreen-nas:7.0` (or mirror `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0`) before pulling.
* Scalar RAID check key in templates changed from `ugos.mdstat.degraded` to `ugos.mdstat.degraded[]` to match `UserParameter=ugos.mdstat.degraded[*]`.
* Hardcoded `ugos.btrfs.errors[1]` was replaced by dynamic Btrfs volume discovery (`ugos.btrfs.discovery` -> `ugos.btrfs.errors[{#BTRFSVOL}]`).
* Template parent links updated from legacy names (`Template OS Linux by Zabbix agent [active]`, `Template App Docker`) to standard Zabbix names (`Linux by Zabbix agent [active]`, and `Docker by Zabbix agent 2` in passive templates; active templates now use built-in `ZABBIX_ACTIVE` Docker items instead).

### Added
* Multi-branch Docker builds for Zabbix `6.0` (`6.0.49`), `7.0` (`7.0.33`), `7.4` (`7.4.17`), and `8.0` LTS (`8.0.1`) on `linux/amd64` and `linux/arm64`, with weekly scheduled rebuilds, OCI image labels, and dual-push to Docker Hub (`mixasikm/zabbix-ugreen-nas`, now the default in examples) and GHCR (`ghcr.io/mixasikm/zabbix-ugreen-nas`, mirror).
* [MIT License](LICENSE) covering repository scripts, configs, templates, and docs (upstream Zabbix Agent 2 in built images remains AGPL-3.0).
* Zabbix `6.0` LTS templates under [`templates/6.0/`](templates/6.0/) (`24`-column dashboard, classic graphs).
* Native `ZABBIX_ACTIVE` Docker metrics (`docker.ping`, `docker.info`, running/stopped/paused/total containers, total images) directly inside both active templates so active-only hosts need no inbound port.
* `scripts/ugos-metrics.py` helper plus Alpine packages `python3`, `btrfs-progs`, and `nut` (`upsc`).
* Dynamic discovery rules for Btrfs volumes (`ugos.btrfs.discovery`), hardware temperatures (`ugos.temp.discovery`), and NUT UPS units (`ugos.ups.discovery[]`, converting existing `ugos.ups.charge[*]` and `ugos.ups.status[*]` items into LLD prototypes).
* `--version`, `--port`, and repeatable `--btrfs-volume` flags in `install.sh` (plus active-only mode support).
* Separate English ([README.md](README.md)) and Russian ([README.ru.md](README.ru.md)) READMEs and [docs/metrics.md](docs/metrics.md).

### Fixed
* `ugos.version` now reads `OS_VERSION=` from `/etc/os-release` instead of `PRETTY_NAME` (Debian string).
* Removed silent `2>/dev/null || echo 0` / `100` / `OL` fallbacks so missing tools or unreadable `/proc/mdstat`, Btrfs volumes, or UPS devices surface as errors instead of reporting healthy values.
* Exact `mdN` block matching in `ugos.mdstat.degraded[*]` prevents `md1` from matching `md10`.
* Deterministic `hwmon` temperature priority in `ugos.board.temp[1]` (skips empty/failed drives and avoids arbitrary `find | head -n 1`); raised warning trigger from `>65°C` to `>80°C`.
* Offline-safe fallback via `ip route show default` when `1.1.1.1` is unreachable.
* Replaced invalid environment variables (`ZBX_SERVER_ACTIVE_HOST`, `ZBX_TLSPSKVALUE`) with official `zabbix/zabbix-agent2` variables (`ZBX_SERVER_HOST`, `ZBX_PASSIVESERVERS`, `ZBX_ACTIVESERVERS`, `ZBX_TLSPSK`).
* Rebuilt Zabbix `7.0+` template dashboards on the `72`-column grid (previously `24`) and fixed CPU graph matching from `system.cpu.util*` to `*CPU utilization`.
* `ugos.ups.charge[*]` / `ugos.ups.status[*]` accept comma-separated `ups,host` so remote NUT checks work without `@` (blocked under `UnsafeUserParameters=0`), and strip Alpine `upsc`'s benign `Init SSL without certificate database` notice from error messages.
* Fixed permission errors on Alpine's default root-only `/etc/nut/ups.conf` stub when running non-root by checking only the host-mounted `/host/etc/nut/ups.conf`.

## 2026-08-24 — Initial Public Baseline (`787a96f`)

* Multi-arch Docker image (`linux/amd64`, `linux/arm64`) based on `zabbix/zabbix-agent2:alpine-7.0-latest`, published to GHCR as `:latest` and `:7.0`.
* Custom `zabbix_agent2.d/ugos.conf` UserParameters for UGOS Pro inventory, fans, board temperature, `mdadm` RAID, Btrfs errors, and NUT UPS.
* Passive and active Zabbix 7.0 templates with embedded 4-tab dashboards (`Overview`, `Disks & Storage`, `Docker`, `Network & Traffic`), matching `*Bits received` and `*Bits sent` for network traffic graphs.
* `docker-compose.yml` and `install.sh` deployment examples.
