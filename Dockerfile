ARG ZBX_BRANCH=8.0
FROM zabbix/zabbix-agent2:alpine-${ZBX_BRANCH}-latest

ARG ZBX_BRANCH

LABEL org.opencontainers.image.title="Zabbix Agent 2 for UGREEN NAS (UGOS Pro)" \
      org.opencontainers.image.description="Multi-arch Zabbix Agent 2 image with UGOS Pro monitoring helpers (RAID mdadm, Btrfs, hwmon, fans, NUT UPS)." \
      org.opencontainers.image.source="https://github.com/MixasikM/zabbix-ugreen-nas" \
      org.opencontainers.image.documentation="https://github.com/MixasikM/zabbix-ugreen-nas#readme" \
      org.opencontainers.image.version="${ZBX_BRANCH}"

USER root

RUN apk add --no-cache \
        python3 \
        btrfs-progs \
        nut

COPY --chmod=0755 scripts/ugos-metrics.py /usr/local/bin/ugos-metrics.py
COPY --chmod=0644 zabbix_agent2.d/ugos.conf /etc/zabbix/zabbix_agent2.d/plugins.d/ugos.conf

USER 1997
