# Changelog

All notable changes to this project are documented here in plain human language.

## Unreleased

### Breaking Changes
* **`:latest` tag moves from Zabbix `7.0` to Zabbix `8.0` LTS.** Deployments connected to Zabbix `7.0` LTS servers must pin `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0` before pulling after this release is published.
* Scalar RAID check key in templates changed from `ugos.mdstat.degraded` to `ugos.mdstat.degraded[]` to match `UserParameter=ugos.mdstat.degraded[*]`.
* Hardcoded `ugos.btrfs.errors[1]` was replaced by dynamic Btrfs volume discovery (`ugos.btrfs.discovery` -> `ugos.btrfs.errors[{#BTRFSVOL}]`).
* Template parent links updated from legacy names (`Template OS Linux by Zabbix agent [active]`, `Template App Docker`) to standard Zabbix names (`Linux by Zabbix agent [active]`, `Docker by Zabbix agent 2`).

### Added
* Multi-branch Docker builds for Zabbix `6.0` (`6.0.49`), `7.0` (`7.0.33`), `7.4` (`7.4.17`), and `8.0` LTS (`8.0.1`) on `linux/amd64` and `linux/arm64`, with weekly scheduled rebuilds, OCI image labels, and optional guarded dual-push to Docker Hub (`DOCKERHUB_USERNAME` / `DOCKERHUB_TOKEN`).
* [MIT License](LICENSE) covering repository scripts, configs, templates, and docs (upstream Zabbix Agent 2 in built images remains AGPL-3.0).
* Zabbix `6.0` LTS templates under [`templates/6.0/`](templates/6.0/) (`24`-column dashboard, classic graphs).
* Native `ZABBIX_ACTIVE` Docker metrics (`docker.ping`, `docker.info`, running/stopped/paused/total containers, total images) directly inside both active templates so active-only hosts need no inbound port.
* `scripts/ugos-metrics.py` helper plus Alpine packages `python3`, `btrfs-progs`, and `nut` (`upsc`).
* Discovery rules for Btrfs volumes (`ugos.btrfs.discovery`), hardware temperatures (`ugos.temp.discovery`), and NUT UPS units (`ugos.ups.discovery[]`, `ugos.ups.charge[*]`, `ugos.ups.status[*]`).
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
* `_ups_configured()` only inspects host-mounted `/host/etc/nut/ups.conf`, avoiding Alpine's root-only stub permission error under `USER 1997`.
* Removed redundant copy of `ugos.conf` in `/etc/zabbix/zabbix_agent2.d/`.
* Upgraded GitHub Actions in `.github/workflows/build.yml` (`checkout@v7`, `setup-qemu-action@v4`, `setup-buildx-action@v4`, `login-action@v4`, `build-push-action@v7`).
* Added `.gitattributes` to enforce LF line endings.

## 2026-08-24 — Initial Public Baseline (`787a96f`)

* Multi-arch Docker image (`linux/amd64`, `linux/arm64`) based on `zabbix/zabbix-agent2:alpine-7.0-latest`, published to GHCR as `:latest` and `:7.0`.
* Custom `zabbix_agent2.d/ugos.conf` UserParameters for UGOS Pro inventory, fans, board temperature, `mdadm` RAID, Btrfs errors, and NUT UPS.
* Passive and active Zabbix 7.0 templates with embedded 4-tab dashboards (`Overview`, `Disks & Storage`, `Docker`, `Network & Traffic`), matching `*Bits received` and `*Bits sent` for network traffic graphs.
* `docker-compose.yml` and `install.sh` deployment examples.
