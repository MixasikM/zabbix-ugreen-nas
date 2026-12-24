# Zabbix Agent 2 для UGREEN NAS (UGOS Pro)

[![Docker Hub](https://img.shields.io/badge/Docker%20Hub-amd64%20%7C%20arm64-2496ED)](https://hub.docker.com/r/mixasikm/zabbix-ugreen-nas)
[![GHCR Mirror](https://img.shields.io/badge/GHCR-зеркало-blue)](https://github.com/MixasikM/zabbix-ugreen-nas/pkgs/container/zabbix-ugreen-nas)
[![Build](https://github.com/MixasikM/zabbix-ugreen-nas/actions/workflows/build.yml/badge.svg)](https://github.com/MixasikM/zabbix-ugreen-nas/actions/workflows/build.yml)
[![Zabbix](https://img.shields.io/badge/zabbix-6.0%20%7C%207.0%20LTS%20%7C%207.4%20%7C%208.0%20LTS-orange)](#теги-образа-и-совместимость-с-zabbix)
[![UGOS Pro](https://img.shields.io/badge/UGOS%20Pro-Ограничения-green)](docs/metrics.md#5-ugos-pro-guardrails)
[![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

[English](README.md) | **Русский** | [Документация](docs/metrics.md) | [Changelog](CHANGELOG.md) | [Сайт](https://mixasikm.github.io/zabbix-ugreen-nas/) | [Issues](https://github.com/MixasikM/zabbix-ugreen-nas/issues)

Готовый Docker-образ **Zabbix Agent 2** и шаблоны для **UGREEN NAS на UGOS Pro** (`amd64` и `arm64`, Zabbix `6.0`, `7.0`, `7.4` и `8.0` LTS). **Мониторинг дисков** (`S.M.A.R.T.`), **RAID (`mdadm`)**, ошибок Btrfs, температур **`hwmon`**, **скорости вентиляторов**, контейнеров Docker и **ИБП** (NUT) с поддержкой **TLS PSK** — развёртывание через Container Manager **без SSH**, сертификатов разработчика (`ugdev.sig`) и отправки серийных номеров/MAC-адресов производителю.

> **Важно про тег `:latest`:** теперь `:latest` указывает на Zabbix `8.0` LTS. Если ваш Zabbix Server работает на `7.0 LTS`, закрепите `mixasikm/zabbix-ugreen-nas:7.0` (или зеркало `ghcr.io/mixasikm/zabbix-ugreen-nas:7.0`) перед обновлением образа.

## Что внутри

* **Мультиверсионный multi-arch Docker-образ:** `mixasikm/zabbix-ugreen-nas` (зеркало: `ghcr.io/mixasikm/zabbix-ugreen-nas`) для `linux/amd64` и `linux/arm64` под ветки Zabbix `6.0`, `7.0`, `7.4` и `8.0` LTS (в образ добавлены `python3`, `btrfs-progs` и `nut` для `upsc`, плюс `smartmontools` из базового образа).
* **Скрипт и конфиг для UGOS Pro:** [`scripts/ugos-metrics.py`](scripts/ugos-metrics.py) и [`zabbix_agent2.d/ugos.conf`](zabbix_agent2.d/ugos.conf) — версия прошивки `OS_VERSION`, автономное определение IP/шлюза/MAC, детерминированный выбор температуры `hwmon`, вентиляторы, обнаружение и проверка деградации `mdadm` RAID, ошибки Btrfs и статус ИБП (NUT).
* **Без ложных «здоровых» заглушек:** при ошибках RAID, Btrfs, температуры или ИБП возвращается `ERROR: ...`, а не тихие `0`, `100` или `OL`.

### Шаблоны (к хосту привязывается только один шаблон)

| Версия Zabbix | Режим | Шаблон | Сетка дашборда | Проверки Docker |
| :--- | :--- | :--- | :--- | :--- |
| `7.0`, `7.4`, `8.0` | Пассивный | [`templates/template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) | `72` колонки | Ссылка на `Docker by Zabbix agent 2` |
| `7.0`, `7.4`, `8.0` | Активный | [`templates/template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) | `72` колонки | Встроенная `ZABBIX_ACTIVE`-сводка Docker (`ugos.docker.*`) |
| `6.0` LTS | Пассивный | [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) | `24` колонки | Ссылка на `Docker by Zabbix agent 2` |
| `6.0` LTS | Активный | [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) | `24` колонки | Встроенная `ZABBIX_ACTIVE`-сводка Docker (`ugos.docker.*`) и график |

> **Совместимость с официальными шаблонами Docker и NUT:** активные шаблоны используют алиасы `ugos.docker.*` (`Alias=` в `ugos.conf`), а все ключи ИБП имеют префикс `ugos.ups.*`. Поэтому рядом на том же хосте можно без конфликтов привязать официальный `Docker by Zabbix agent 2` (для метрик каждого контейнера) или шаблон NUT. Для `ugos.docker.*` нужен обновлённый образ контейнера с директивами `Alias=`.

> **Важно при импорте (серверы Zabbix, обновлённые с 5.0 и ниже):** шаблоны ссылаются на `Linux by Zabbix agent`, `Linux by Zabbix agent active` и `Docker by Zabbix agent 2` (стандартные имена с Zabbix 5.4/6.0). При обновлении Zabbix не переименовывает встроенные шаблоны автоматически. Если у вас остались `Template OS Linux by Zabbix agent [active]` или `Template App Docker`, **импорт завершится ошибкой** — сначала обновите эти встроенные шаблоны из официального экспорта Zabbix (UUID совпадают, обновятся на месте без дублей) либо замените имена в блоке `templates:` YAML-файла перед импортом.

## Документация

* [docs/metrics.md](docs/metrics.md) — полный справочник ключей `ugos.*`, монтирований, шаблонов и особенностей UGOS Pro
* [CHANGELOG.md](CHANGELOG.md) — история релизов и предупреждения о смене тегов
* [README.md](README.md) — английская версия
* [Сайт проекта](https://mixasikm.github.io/zabbix-ugreen-nas/) — обзор и инструкции

## Теги образа и совместимость с Zabbix

Правило Zabbix: **мажорная версия Agent 2 не должна быть новее версии Zabbix Server.**

| Тег образа | Базовый образ | Проверенная версия | Примечание |
| :--- | :--- | :--- | :--- |
| `:8.0`, `:latest` | `zabbix/zabbix-agent2:alpine-8.0-latest` | `8.0.1` (~236 MiB) | Тег `latest` по умолчанию; полная поддержка до 2029-11-30 |
| `:7.4` | `zabbix/zabbix-agent2:alpine-7.4-latest` | `7.4.17` (~201 MiB) | Только обновления безопасности до 2027-05-31 |
| `:7.0` | `zabbix/zabbix-agent2:alpine-7.0-latest` | `7.0.33` (~197 MiB) | **Закрепляйте этот тег для серверов Zabbix 7.0 LTS** |
| `:6.0` | `zabbix/zabbix-agent2:alpine-6.0-latest` | `6.0.49` (~191 MiB) | Для старых серверов; окончание поддержки Zabbix 6.0 LTS — 2027-02-28 |

Образы автоматически пересобираются раз в неделю через GitHub Actions для подтягивания патчей Zabbix и обновлений Alpine.

## Установка через UGOS Container Manager (без SSH)

1. Откройте **Container Manager** в веб-интерфейсе UGOS Pro -> **Project (Проекты)** -> **Create project (Создать проект)**.
2. Задайте имя `zabbix-agent2` и выберите папку хранения (например, `docker/zabbix-agent2`).
3. Вставьте содержимое [`docker-compose.yml`](docker-compose.yml) (или импортируйте файл) и укажите свой тег и адрес сервера:

```yaml
services:
  zabbix-agent2:
    image: mixasikm/zabbix-ugreen-nas:8.0  # Для Zabbix 7.0 LTS используйте :7.0 (зеркало: ghcr.io/mixasikm/zabbix-ugreen-nas:8.0)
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
      ZBX_SERVER_HOST: "zabbix.example.com"       # Основной сервер/прокси для пассивных и активных проверок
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

> **Раздельные списки серверов:** если не указывать `ZBX_SERVER_HOST`, штатная точка входа Zabbix дописывает `zabbix-server` в начало обоих списков. Задавайте `ZBX_SERVER_HOST: ""`, если хотите управлять `ZBX_PASSIVESERVERS` и `ZBX_ACTIVESERVERS` раздельно.

4. Нажмите **Deploy**.
5. Импортируйте **один** подходящий шаблон в Zabbix (**Сбор данных** -> **Шаблоны** -> **Импорт**; если БД Zabbix обновлялась с `5.0` и ниже, см. предупреждение о старых именах выше):
   * Zabbix `7.0` / `7.4` / `8.0`: [`template_ugreen_nas.yaml`](templates/template_ugreen_nas.yaml) (пассивный) или [`template_ugreen_nas_active.yaml`](templates/template_ugreen_nas_active.yaml) (активный)
   * Zabbix `6.0` LTS: [`templates/6.0/template_ugreen_nas.yaml`](templates/6.0/template_ugreen_nas.yaml) (пассивный) или [`templates/6.0/template_ugreen_nas_active.yaml`](templates/6.0/template_ugreen_nas_active.yaml) (активный)
6. Привяжите выбранный шаблон к хосту NAS в Zabbix.

### Минимальные права

По умолчанию используются `user: "0:0"` и `privileged: true`, чтобы без дополнительной настройки работали серийный номер DMI, вентиляторы `/proc/it86/fan` (на ядре `6.18.15` файл имеет права `--w--w--w-`, но **читается от `root`**), `S.M.A.R.T.`, `mdadm`, Btrfs, ИБП (NUT) и `docker.sock`. Проверено на DXP6800 Pro без `root` (`USER 1997` + `group_add: ["<docker_gid>"]` из `getent group docker` + `cap_add: [SYS_RAWIO]` + `network_mode: host`, без `privileged: true`):

* **Работает:** `OS_VERSION`, `mdadm`, обнаружение и счётчики ошибок Btrfs, температуры `hwmon`, ИБП (NUT через сеть хоста) и проверки Docker.
* **Требует `root`:** серийный номер DMI, скорости `/proc/it86/fan` (возвращает `[]`) и `S.M.A.R.T.` (`/dev/sda` принадлежит `root:disk`, `/dev/nvme0` — `root:root`, поэтому `smart.disk.discovery` возвращает `[]`, а `smartctl` получает `Permission denied`).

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

## Примеры настройки мониторинга

### Тома и ошибки Btrfs (Volumes)

1. Узнайте номера ваших Btrfs-томов на NAS (по SSH или в UGOS Storage Manager — обычно `/volume1`, `/volume2` и т. д.):

```bash
awk '$3 == "btrfs" && $2 ~ /^\/volume[0-9]+$/ { print $1, $2 }' /proc/mounts
```

2. Добавьте каждый том в режиме только для чтения в `volumes:` файла `docker-compose.yml` (либо передайте повторяющийся флаг `--btrfs-volume /volume1 --btrfs-volume /volume2` в `install.sh`):

```yaml
    volumes:
      - /volume1:/host/volume1:ro
      - /volume2:/host/volume2:ro
```

3. Переразверните проект. Правило `ugos.btrfs.discovery` найдёт тома (`[{"{#BTRFSVOL}": "/volume1"}, ...]`) и создаст элементы `ugos.btrfs.errors[{#BTRFSVOL}]` с суммой счётчиков `btrfs device stats` (`0` = без ошибок; любое ненулевое значение вызывает триггер).

Быстрая проверка внутри контейнера:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t ugos.btrfs.discovery
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.btrfs.errors[/volume1]'
```

* Если том не смонтирован в контейнер, обнаружение его пропускает и не рисует ложный `0`.
* Старый ключ `ugos.btrfs.errors[1]` или несмонтированный путь возвращают `ERROR: ...`, и Zabbix помечает элемент как `Unsupported`.

### Мониторинг ИБП (NUT)

**Локальный USB-ИБП, подключённый к NAS (служба UPS / NUT в UGOS):**

1. Смонтируйте `/etc/nut` только для чтения и оставьте `network_mode: host`, чтобы `upsc` видел `127.0.0.1:3493`:

```yaml
    network_mode: host
    volumes:
      - /etc/nut:/host/etc/nut:ro
```

2. Проверьте внутри контейнера:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.discovery[]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.status[ups0]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.charge[ups0]'
```

**Удалённый сервер NUT (на другом NAS или Raspberry Pi):**

Монтировать `/etc/nut` не нужно. Передайте адрес удалённого сервера **вторым параметром через запятую** (символ `@` в ключах запрещён при `UnsafeUserParameters=0`):

```bash
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.discovery[192.168.1.50]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.status[ups0,192.168.1.50]'
docker exec zabbix-agent2 zabbix_agent2 -t 'ugos.ups.charge[ups0,192.168.1.50]'
```

* Если `/etc/nut/ups.conf` не смонтирован или в нём нет секций `[ups]`, `ugos.ups.discovery[]` безопасно возвращает `[]`.
* Если `upsd` отвечает `Error: Data stale` или `Connection refused`, элемент честно падает с `ERROR: ...` вместо фейковых `OL` / `100%`. Перед включением алертов проверьте драйвер USB/NUT на хосте.
* Все ключи имеют префикс `ugos.ups.*`, поэтому не конфликтуют с готовыми шаблонами NUT.

### Мониторинг Docker

Смонтируйте сокет Docker только для чтения (при запуске без `root` под `USER 1997` дополнительно укажите `group_add: ["<docker_gid>"]`):

```yaml
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
```

Выберите нужный уровень детализации:

| Вариант | Какие шаблоны привязать к хосту | Что получите | Входящий порт |
| :--- | :--- | :--- | :--- |
| **Только сводка (active)** | `UGREEN NAS UGOS Pro by Zabbix agent active` | `ugos.docker.ping`, `ugos.docker.containers.*` (running/stopped/paused/total), `ugos.docker.images.total`, триггер падения Docker, вкладка Docker | Не нужен |
| **Полная статистика контейнеров (passive)** | `UGREEN NAS UGOS Pro by Zabbix agent` | Всё из официального `Docker by Zabbix agent 2` (CPU/RAM/состояние каждого контейнера) + все `ugos.*` метрики | Нужен (`10055`) |
| **Active `ugos.*` + полная статистика контейнеров** | `UGREEN NAS UGOS Pro by Zabbix agent active` **+** `Docker by Zabbix agent 2` | Активные проверки `ugos.*` плюс статистика по каждому контейнеру из официального шаблона Docker, **без конфликтов ключей** | Нужен для passive Docker |

Быстрая проверка внутри контейнера:

```bash
docker exec zabbix-agent2 zabbix_agent2 -t ugos.docker.ping
docker exec zabbix-agent2 zabbix_agent2 -t docker.ping
```

* Активные шаблоны используют `Alias=ugos.docker.ping:docker.ping` и `Alias=ugos.docker.info:docker.info` в `ugos.conf` — перед импортом обновлённого active-шаблона убедитесь, что образ контейнера обновлён.
* На новых ядрах UGOS (`6.18.x`) элементы `docker.kernel_mem.enabled` и `docker.kernel_mem_tcp.enabled` из официального `Docker by Zabbix agent 2` обычно становятся `Unsupported`, так как Docker не отдаёт `$.KernelMemory*` в `/info` JSON. Это ожидаемое поведение апстримного шаблона.

## В планах

* При необходимости добавить отдельные дашборды в формате экспорта Zabbix `8.0`.

## Лицензия

Скрипты, конфиги, шаблоны и документация этого репозитория распространяются под лицензией [MIT](LICENSE). Docker-образы собираются на базе официальных образов `zabbix/zabbix-agent2`, сам Zabbix внутри них остаётся под лицензией AGPL-3.0.

## Проверенное оборудование и охват

* **Оборудование:** UGREEN NAS на UGOS Pro — проверено на `DXP4800 Plus` и `DXP6800 Pro` (`linux/amd64` проверен в работе; `linux/arm64` собирается в CI через Buildx/QEMU).
* **Версии Zabbix:** `6.0 LTS`, `7.0 LTS`, `7.4` и `8.0 LTS` (пассивный и активный шаблоны прошли сквозную проверку на соответствующих серверах Zabbix на `amd64`).
* **Состав мониторинга:** `OS_VERSION` и данные DMI, обнаружение и деградация RAID `mdadm`, ошибки Btrfs, температуры `hwmon`, вентиляторы `/proc/it86/fan`, диски `S.M.A.R.T.`, контейнеры и образы Docker, ИБП (NUT).
