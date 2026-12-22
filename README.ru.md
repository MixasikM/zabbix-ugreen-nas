# Zabbix Agent 2 для UGREEN NAS (UGOS Pro)

[![Docker Multi-Arch](https://img.shields.io/badge/docker-amd64%20%7C%20arm64-blue)](https://github.com/MixasikM/zabbix-ugreen-nas/pkgs/container/zabbix-ugreen-nas)
[![Zabbix](https://img.shields.io/badge/zabbix-6.0%20%7C%207.0%20LTS%20%7C%207.4%20%7C%208.0%20LTS-orange)](#теги-образа-и-совместимость-с-zabbix)
[![UGOS Pro](https://img.shields.io/badge/UGOS%20Pro-Supported-green)](https://www.ugreen.com)

[English](README.md) | **Русский**

Готовый Docker-образ **Zabbix Agent 2** и шаблоны для **UGREEN NAS на UGOS Pro** (проверено на DXP4800 Plus и DXP6800 Pro, `amd64` и `arm64`). Разворачивается через встроенный Container Manager без SSH, сертификатов разработчика (`ugdev.sig`) и отправки серийных номеров/MAC-адресов производителю.

## Что внутри

* **Мультиверсионный multi-arch Docker-образ:** `ghcr.io/mixasikm/zabbix-ugreen-nas` для `linux/amd64` и `linux/arm64` под ветки Zabbix `6.0`, `7.0`, `7.4` и `8.0` LTS (в образ добавлены `python3`, `btrfs-progs` и `nut` для `upsc`, плюс `smartmontools` из базового образа).
* **Скрипт и конфиг для UGOS Pro:** [`scripts/ugos-metrics.py`](scripts/ugos-metrics.py) и [`zabbix_agent2.d/ugos.conf`](zabbix_agent2.d/ugos.conf) — версия прошивки `OS_VERSION`, offline-устойчивые IP/шлюз/MAC, детерминированный выбор температуры `hwmon`, вентиляторы, обнаружение и проверка деградации `mdadm` RAID, ошибки Btrfs и статус UPS (NUT).
* **Без ложных «здоровых» заглушек:** при ошибках RAID, Btrfs, температуры или UPS возвращается `ERROR: ...`, а не тихие `0`, `100` или `OL`.
* **Шаблоны для Zabbix 7.0+ (7.0 / 7.4 / 8.0) и Zabbix 6.0 LTS (к хосту привязывается только один шаблон):**
  * Zabbix `7.0` / `7.4` / `8.0` (сетка дашборда `72`):
    * Пассивный: [`templates/template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml)
    * Активный (со встроенными `ZABBIX_ACTIVE` Docker-метриками): [`templates/template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml)
  * Zabbix `6.0` LTS (сетка дашборда `24`, классические графики):
    * Пассивный: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml)
    * Активный (со встроенными `ZABBIX_ACTIVE` Docker-метриками): [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml)

## Документация

* [docs/metrics.md](docs/metrics.md) — полный справочник ключей `ugos.*`, монтирований, шаблонов и особенностей UGOS Pro
* [CHANGELOG.md](CHANGELOG.md) — история релизов и предупреждения о смене тегов
* [README.md](README.md) — английская версия

## Теги образа и совместимость с Zabbix

Правило Zabbix: **мажорная версия Agent 2 не должна быть новее версии Zabbix Server.**

| Тег образа | Базовый образ | Проверенная версия | Примечание |
| :--- | :--- | :--- | :--- |
| `:8.0`, `:latest` | `zabbix/zabbix-agent2:alpine-8.0-latest` | `8.0.1` (~236 MiB) | Тег `latest` по умолчанию; full support до 2029-11-30 |
| `:7.4` | `zabbix/zabbix-agent2:alpine-7.4-latest` | `7.4.17` (~201 MiB) | Security-only до 2027-05-31 |
| `:7.0` | `zabbix/zabbix-agent2:alpine-7.0-latest` | `7.0.33` (~197 MiB) | **Закрепляйте этот тег для серверов Zabbix 7.0 LTS** |
| `:6.0` | `zabbix/zabbix-agent2:alpine-6.0-latest` | `6.0.49` (~191 MiB) | Для старых серверов; EOL Zabbix 6.0 LTS — 2027-02-28 |

> **При переезде со старого `:latest`:** теперь `:latest` указывает на Zabbix `8.0` LTS. Если ваш Zabbix Server работает на `7.0 LTS`, сначала замените тег на `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0`.

Образы автоматически пересобираются раз в неделю через GitHub Actions для подтягивания патчей Zabbix и обновлений Alpine.

## Установка через UGOS Container Manager (без SSH)

1. Откройте **Container Manager** в веб-интерфейсе UGOS Pro -> **Project (Проекты)** -> **Create project (Создать проект)**.
2. Задайте имя `zabbix-agent2` и выберите папку хранения (например, `docker/zabbix-agent2`).
3. Вставьте содержимое [`docker-compose.yml`](docker-compose.yml) (или импортируйте файл) и укажите свой тег и адрес сервера:

```yaml
services:
  zabbix-agent2:
    image: ghcr.io/mixasikm/zabbix-ugreen-nas:8.0  # Для Zabbix 7.0 LTS используйте :7.0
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
      # Опционально: проверка ошибок Btrfs
      # - /volume1:/host/volume1:ro
      # - /volume2:/host/volume2:ro
      # Опционально: обнаружение UPS через NUT
      # - /etc/nut:/host/etc/nut:ro
    environment:
      ZBX_SERVER_HOST: "zabbix.example.com"       # Основной сервер/прокси для passive и active
      # ZBX_PASSIVESERVERS: "192.168.1.10"        # Доп. IP/FQDN только для пассивных опросов
      # ZBX_ACTIVESERVERS: "zabbix.example.com"   # Доп. серверы для активных проверок
      ZBX_HOSTNAME: "Ugreen-NAS"                  # Точное имя хоста в Zabbix
      ZBX_LISTENPORT: 10055                       # Не конфликтует с портом 10050 (прокси/хост-агент)
      ZBX_TIMEOUT: 20

      # Опциональное шифрование TLS-PSK
      # ZBX_TLSCONNECT: "psk"
      # ZBX_TLSACCEPT: "psk"
      # ZBX_TLSPSKIDENTITY: "PSK_Ugreen_NAS"
      # ZBX_TLSPSK: "замените_на_64_символа_hex"
```

> **Раздельные passive/active серверы:** если не указывать `ZBX_SERVER_HOST`, штатный entrypoint Zabbix дописывает `zabbix-server` в начало обоих списков. Задавайте `ZBX_SERVER_HOST: ""`, если хотите управлять `ZBX_PASSIVESERVERS` и `ZBX_ACTIVESERVERS` раздельно.

4. Нажмите **Deploy**.
5. Импортируйте **один** подходящий шаблон в Zabbix (**Сбор данных** -> **Шаблоны** -> **Импорт**):
   * Zabbix `7.0` / `7.4` / `8.0`: [`template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) (пассивный) или [`template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) (активный)
   * Zabbix `6.0` LTS: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) (пассивный) или [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) (активный)
6. Привяжите выбранный шаблон к хосту NAS в Zabbix.

### Минимальные права

По умолчанию используются `user: "0:0"` и `privileged: true`, чтобы без доп. настройки работали серийный номер DMI, вентиляторы `/proc/it86/fan` (на ядре `6.18.15` файл имеет права `--w--w--w-`, но **читается от `root`**), S.M.A.R.T., `mdadm`, Btrfs и `docker.sock`. Без `root` (`USER 1997` + `group_add: ["<docker_gid>"]` из `getent group docker`) продолжают работать `OS_VERSION`, модель, `mdadm`, Btrfs, температуры `hwmon` и Docker, но недоступны DMI serial и `/proc/it86/fan`.

### Важное ограничение UGOS Pro

Никогда не пробрасывайте `/var/run/dbus` или `/run/dbus` хоста в контейнеры на UGOS Pro — это перезаписывает системный D-Bus сокет и ломает `app_serv.service` (пропадают иконки в веб-интерфейсе UGOS).

## Альтернатива: установка по SSH

```bash
# Zabbix 8.0 LTS (по умолчанию: --version latest)
curl -fsSL https://raw.githubusercontent.com/MixasikM/zabbix-ugreen-nas/main/install.sh | bash -s -- --server 192.168.1.10 --host Ugreen-NAS

# Zabbix 7.0 LTS с монтированием Btrfs и TLS-PSK
curl -fsSL https://raw.githubusercontent.com/MixasikM/zabbix-ugreen-nas/main/install.sh | bash -s -- \
  --version 7.0 \
  --server 192.168.1.10 \
  --host Ugreen-NAS \
  --port 10055 \
  --btrfs-volume /volume1 \
  --psk-id PSK_Ugreen_NAS \
  --psk-key замените_на_64_символа_hex
```

Поддерживаемые флаги: `--server`, `--server-active`, `--host`, `--version <6.0|7.0|7.4|8.0|latest>`, `--port`, `--btrfs-volume` (можно указывать несколько раз), `--psk-id`, `--psk-key`.

## В планах

* Включить зеркало на Docker Hub (`DOCKERHUB_USERNAME` / `DOCKERHUB_TOKEN` в GitHub Actions) для удобного поиска в UGOS Container Manager наряду с GHCR.
* Проверить `smartctl` и NUT (`--net host`) в режиме минимальных прав без `privileged: true`.
* При необходимости добавить отдельные дашборды в формате экспорта Zabbix `8.0`.

## Лицензия

Скрипты, конфиги, шаблоны и документация этого репозитория распространяются под лицензией [MIT](LICENSE). Docker-образы собираются на базе официальных образов `zabbix/zabbix-agent2`, сам Zabbix внутри них остаётся под лицензией AGPL-3.0.

## Охват и ключевые слова

Мониторинг UGREEN NAS, UGOS Pro, DXP4800 Plus, DXP6800 Pro, Zabbix Agent 2 в Docker, Zabbix 6.0 LTS, Zabbix 7.0 LTS, Zabbix 7.4, Zabbix 8.0 LTS, multi-arch `amd64`/`arm64`, RAID `mdadm`, ошибки Btrfs, температуры `hwmon`, S.M.A.R.T., активные проверки Docker, NUT UPS.
