#!/usr/bin/env python3
"""Helper commands for UGREEN NAS (UGOS Pro) Zabbix Agent 2 UserParameters.

Design rule: never return silent fake healthy values (0, 100, OL) on failed
health checks. Print an error to stderr and exit non-zero so Zabbix marks the
item Unsupported instead of hiding a failure.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


def _pick_path(host_path: str, fallback_path: str) -> Path:
    hp = Path(host_path)
    return hp if hp.exists() else Path(fallback_path)


def _fail(msg: str, code: int = 1) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def _read_os_release() -> dict[str, str]:
    path = _pick_path("/host/etc/os-release", "/etc/os-release")
    if not path.is_file():
        _fail(f"os-release not found: {path}")
    data: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def cmd_version() -> None:
    data = _read_os_release()
    val = data.get("OS_VERSION") or data.get("PRETTY_NAME") or data.get("VERSION")
    if not val:
        _fail("OS_VERSION and PRETTY_NAME are missing in os-release")
    print(val)


def _ip_route_line() -> str:
    ip_bin = shutil.which("ip") or "/sbin/ip"
    proc = subprocess.run([ip_bin, "route", "get", "1.1.1.1"], capture_output=True, text=True, timeout=5)
    if proc.returncode == 0 and proc.stdout.strip():
        return proc.stdout.strip().splitlines()[0]
    # BusyBox `ip route show default` ignores the `default` filter and prints all routes;
    # filter explicitly for the default route line.
    proc = subprocess.run([ip_bin, "route", "show", "default"], capture_output=True, text=True, timeout=5)
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            s = line.strip()
            if s.startswith("default ") or s.startswith("0.0.0.0/0 "):
                return s
    _fail("unable to determine default route")
    return ""


def cmd_net(field: str) -> None:
    line = _ip_route_line()
    if field == "ip":
        m = re.search(r"\bsrc\s+([0-9a-fA-F.:]+)", line)
        if m:
            print(m.group(1))
            return
        # Fallback for `ip route show default` lines that omit `src`
        dm = re.search(r"\bdev\s+(\S+)", line)
        if dm:
            ip_bin = shutil.which("ip") or "/sbin/ip"
            proc = subprocess.run(
                [ip_bin, "-o", "-4", "addr", "show", "dev", dm.group(1)],
                capture_output=True,
                text=True,
                timeout=5,
            )
            am = re.search(r"\binet\s+([0-9.]+)/", proc.stdout)
            if proc.returncode == 0 and am:
                print(am.group(1))
                return
        _fail(f"ip address not found in route: {line}")
    elif field == "gateway":
        m = re.search(r"\bvia\s+([0-9a-fA-F.:]+)", line)
        if not m:
            _fail(f"gateway not found in route: {line}")
        print(m.group(1))
    elif field == "mac":
        m = re.search(r"\bdev\s+(\S+)", line)
        if not m:
            _fail(f"interface not found in route: {line}")
        dev = m.group(1)
        addr_path = _pick_path(f"/host/sys/class/net/{dev}/address", f"/sys/class/net/{dev}/address")
        if not addr_path.is_file():
            _fail(f"mac address file not found: {addr_path}")
        print(addr_path.read_text(encoding="utf-8", errors="replace").strip())
    else:
        _fail(f"unknown net field: {field}")


def _read_text_optional(path: Path) -> str | None:
    try:
        txt = path.read_text(encoding="utf-8", errors="replace").strip()
        return txt if txt != "" else None
    except OSError:
        return None


def _hwmon_root() -> Path:
    return _pick_path("/host/sys/class/hwmon", "/sys/class/hwmon")


def _hwmon_sort_key(path: Path) -> tuple[int, str]:
    m = re.match(r"^hwmon(\d+)$", path.name)
    return (int(m.group(1)), path.name) if m else (10**9, path.name)


def _iter_hwmon_entries(prefix: str) -> list[dict[str, str]]:
    root = _hwmon_root()
    if not root.is_dir():
        return []
    entries: list[dict[str, str]] = []
    name_counts: dict[str, int] = {}
    raw_dirs = sorted((p for p in root.iterdir() if p.name.startswith("hwmon")), key=_hwmon_sort_key)
    for d in raw_dirs:
        chip = _read_text_optional(d / "name") or d.name
        inputs = sorted(d.glob(f"{prefix}*_input"))
        valid_inputs = []
        for inp in inputs:
            raw = _read_text_optional(inp)
            if raw is None:
                continue
            try:
                int(raw)
            except ValueError:
                continue
            valid_inputs.append(inp)
        if not valid_inputs:
            continue
        idx = name_counts.get(chip, 0)
        name_counts[chip] = idx + 1
        chip_id = chip if idx == 0 else f"{chip}{idx}"
        for inp in valid_inputs:
            sensor = inp.name.replace("_input", "")
            label = _read_text_optional(d / f"{sensor}_label")
            display = f"{chip_id}: {label}" if label else f"{chip_id}: {sensor}"
            entries.append(
                {
                    "id": f"{chip_id}:{sensor}",
                    "chip": chip,
                    "chip_id": chip_id,
                    "sensor": sensor,
                    "label": label or "",
                    "name": display,
                    "path": str(inp),
                }
            )
    return entries


def cmd_hwmon_temp_discovery() -> None:
    out = [
        {"{#SENSORID}": e["id"], "{#SENSORNAME}": e["name"], "{#CHIP}": e["chip"]}
        for e in _iter_hwmon_entries("temp")
    ]
    print(json.dumps(out))


def cmd_board_temp(selector: str = "") -> None:
    sel = selector.strip()
    entries = _iter_hwmon_entries("temp")
    chosen: dict[str, str] | None = None

    if sel and sel != "1":
        for e in entries:
            if e["id"] == sel or e["chip"] == sel or e["chip_id"] == sel:
                chosen = e
                break
        if chosen is None:
            _fail(f"temperature sensor not found: {sel}")
    else:
        # Deterministic priority: avoid frozen ACPI stubs (27.8C) and unrelated NVMe/NIC sensors.
        for preferred in ("coretemp", "k10temp", "zenpower", "spd5118", "acpitz"):
            matches = [e for e in entries if e["chip"] == preferred]
            if not matches:
                continue
            pkg = [e for e in matches if "package" in e["label"].lower()]
            chosen = pkg[0] if pkg else matches[0]
            break

    if chosen is not None:
        raw = _read_text_optional(Path(chosen["path"]))
        if raw is not None:
            print(f"{int(raw) / 1000.0:.1f}")
            return
        if sel and sel != "1":
            _fail(f"temperature sensor unreadable: {sel}")

    tz = _pick_path("/host/sys/class/thermal/thermal_zone0/temp", "/sys/class/thermal/thermal_zone0/temp")
    raw = _read_text_optional(tz)
    if raw is None:
        _fail("no readable temperature sensor found")
    print(f"{int(raw) / 1000.0:.1f}")


def _parse_it86_fans() -> list[tuple[str, str, int]]:
    path = _pick_path("/host/proc/it86/fan", "/proc/it86/fan")
    if not path.exists():
        return []
    raw = _read_text_optional(path)
    if raw is None:
        # On UGOS kernel 6.18.15 /proc/it86/fan may have mode --w--w--w-
        return []
    fans: list[tuple[str, str, int]] = []
    for key, val in re.findall(r"^\s*([A-Za-z0-9_]+)\s+speed\s*:\s*(\d+)", raw, re.M | re.I):
        kl = key.lower()
        if kl == "cpufan":
            label = "CPU Fan"
        elif kl.startswith("sysfan"):
            suffix = kl.replace("sysfan", "", 1)
            label = f"System Fan {suffix}" if suffix else "System Fan"
        else:
            label = key.capitalize()
        fans.append((key, label, int(val)))
    return fans


def cmd_fan_discovery() -> None:
    out: list[dict[str, str]] = []
    for key, label, _ in _parse_it86_fans():
        out.append({"{#FANKEY}": key, "{#FANNAME}": label})
    if not out:
        for e in _iter_hwmon_entries("fan"):
            out.append({"{#FANKEY}": f"hwmon:{e['id']}", "{#FANNAME}": e["name"]})
    print(json.dumps(out))


def cmd_fan_speed(key: str) -> None:
    target = key.strip()
    if not target:
        _fail("fan key is required")
    if target.startswith("hwmon:"):
        sensor_id = target.split(":", 1)[1]
        for e in _iter_hwmon_entries("fan"):
            if e["id"] == sensor_id:
                raw = _read_text_optional(Path(e["path"]))
                if raw is None:
                    _fail(f"fan sensor unreadable: {target}")
                print(int(raw))
                return
        _fail(f"hwmon fan sensor not found: {target}")
    for fk, _, val in _parse_it86_fans():
        if fk.lower() == target.lower():
            print(val)
            return
    _fail(f"fan sensor not found or unreadable: {target}")


def _parse_mdstat() -> list[dict[str, object]]:
    path = _pick_path("/host/proc/mdstat", "/proc/mdstat")
    if not path.is_file():
        _fail(f"mdstat not found: {path}")
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        _fail(f"unable to read {path}: {exc}")
    arrays: list[dict[str, object]] = []
    current: dict[str, object] | None = None
    for line in content.splitlines():
        m = re.match(r"^(md\d+)\s*:\s*(?:active\s+(?:\([^)]+\)\s+)?)?(\w+)\s*(.*)$", line)
        if m:
            if current is not None:
                arrays.append(current)
            current = {"name": m.group(1), "level": m.group(2), "lines": [line]}
            continue
        if current is not None:
            if line.strip() == "" or line.startswith(("Personalities", "unused devices")):
                arrays.append(current)
                current = None
            else:
                lines = current["lines"]
                assert isinstance(lines, list)
                lines.append(line)
    if current is not None:
        arrays.append(current)
    for arr in arrays:
        text = "\n".join(arr["lines"])  # type: ignore[arg-type]
        degraded = (
            str(arr["level"]).lower() == "inactive"
            or bool(re.search(r"\[[U_]*_[U_]*\]", text))
            or bool(re.search(r"\(F\)", text))
        )
        arr["degraded"] = degraded
    return arrays


def cmd_mdstat_discovery() -> None:
    arrays = _parse_mdstat()
    out = [
        {
            "{#MDNAME}": str(a["name"]),
            "{#MDLEVEL}": str(a["level"]),
            "{#VOLNAME}": f"Volume {str(a['name']).replace('md', '', 1)}",
        }
        for a in arrays
    ]
    print(json.dumps(out))


def cmd_mdstat_degraded(mdname: str = "") -> None:
    arrays = _parse_mdstat()
    target = mdname.strip()
    if not target:
        print(sum(1 for a in arrays if a["degraded"]))
        return
    for a in arrays:
        if a["name"] == target:
            print(1 if a["degraded"] else 0)
            return
    _fail(f"md array not found in mdstat: {target}")


def _btrfs_host_mounts() -> list[tuple[str, str]]:
    mounts_path = _pick_path("/host/proc/mounts", "/proc/mounts")
    if not mounts_path.is_file():
        _fail(f"mounts file not found: {mounts_path}")
    seen_devs: set[str] = set()
    result: list[tuple[str, str]] = []
    candidates: list[tuple[str, str, str]] = []
    for line in mounts_path.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 4:
            continue
        dev, mnt, fstype, opts = parts[0], parts[1], parts[2], parts[3]
        if fstype != "btrfs":
            continue
        if re.match(r"^(?:/host)?/volume\d+$", mnt):
            logical_mnt = mnt[5:] if mnt.startswith("/host/") else mnt
            candidates.append((dev, logical_mnt, opts))
    # Prefer root subvolume (subvolid=5) and deduplicate by block device.
    candidates.sort(key=lambda item: (0 if "subvolid=5" in item[2].split(",") else 1, len(item[1]), item[1]))
    for dev, mnt, _ in candidates:
        if dev in seen_devs:
            continue
        seen_devs.add(dev)
        result.append((dev, mnt))
    return result


def _resolve_btrfs_path(mnt: str) -> Path | None:
    direct = Path(mnt)
    hosted = Path("/host" + mnt) if mnt.startswith("/") else None
    for cand in (direct, hosted):
        if cand is not None and cand.is_dir():
            return cand
    return None


def _is_btrfs_mount_in_container(path: Path) -> bool:
    proc_mounts = Path("/proc/mounts")
    if not proc_mounts.is_file():
        return False
    target = os.path.realpath(str(path))
    best_len = -1
    best_fs = ""
    for line in proc_mounts.read_text(encoding="utf-8", errors="replace").splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue
        mnt, fs = parts[1], parts[2]
        if target == mnt or target.startswith(mnt.rstrip("/") + "/"):
            # Use >= so the topmost (last) mount wins on stacked equal-length paths.
            if len(mnt) >= best_len:
                best_len = len(mnt)
                best_fs = fs
    return best_fs == "btrfs"


def cmd_btrfs_discovery() -> None:
    if not shutil.which("btrfs"):
        _fail("btrfs binary not installed")
    out: list[dict[str, str]] = []
    for _, mnt in _btrfs_host_mounts():
        resolved = _resolve_btrfs_path(mnt)
        if resolved is None or not _is_btrfs_mount_in_container(resolved):
            continue
        out.append({"{#BTRFSVOL}": mnt})
    print(json.dumps(out))


def cmd_btrfs_errors(mnt: str) -> None:
    target = mnt.strip()
    if not target:
        _fail("btrfs mount path is required (e.g. /volume1)")
    btrfs_bin = shutil.which("btrfs")
    if not btrfs_bin:
        _fail("btrfs binary not installed")
    resolved = _resolve_btrfs_path(target)
    if resolved is None:
        _fail(f"btrfs mount path not accessible in container: {target}")
    if not _is_btrfs_mount_in_container(resolved):
        _fail(f"path is not a mounted btrfs filesystem in container: {resolved}")
    proc = subprocess.run([btrfs_bin, "device", "stats", str(resolved)], capture_output=True, text=True, timeout=15)
    if proc.returncode != 0 or not proc.stdout.strip():
        _fail(proc.stderr.strip() or f"btrfs device stats failed for {resolved}")
    total_errors = 0
    matched = 0
    for line in proc.stdout.splitlines():
        m = re.search(r"\s(\d+)\s*$", line)
        if m:
            matched += 1
            total_errors += int(m.group(1))
    if matched == 0:
        _fail(f"unexpected btrfs device stats output for {resolved}")
    print(total_errors)


def _ups_configured() -> bool:
    # Only inspect the host-mounted NUT config; Alpine's package ships a root-only stub at /etc/nut/ups.conf.
    conf = Path("/host/etc/nut/ups.conf")
    if not conf.is_file():
        return False
    try:
        content = conf.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        _fail(f"unable to read {conf}: {exc}")
        return False
    for line in content.splitlines():
        s = line.strip()
        if s and not s.startswith("#") and s.startswith("[") and s.endswith("]"):
            return True
    return False


def _clean_upsc_stderr(text: str) -> str:
    # Alpine's `upsc` prints a benign SSL notice before actual errors (e.g. `Error: Data stale`).
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("Init SSL without certificate database")
    ]
    return " | ".join(lines)


def cmd_ups_discovery(host: str = "") -> None:
    upsc = shutil.which("upsc")
    if not upsc:
        _fail("upsc binary not installed")
    target_host = host.strip()
    if not target_host and not _ups_configured():
        print("[]")
        return
    args = [upsc, "-l", target_host] if target_host else [upsc, "-l"]
    proc = subprocess.run(args, capture_output=True, text=True, timeout=10)
    if proc.returncode != 0:
        _fail(_clean_upsc_stderr(proc.stderr) or "upsc -l failed")
    names = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    print(json.dumps([{"{#UPSNAME}": n} for n in names]))


def cmd_ups_var(ups: str, var: str, host: str = "") -> None:
    name = ups.strip()
    key = var.strip()
    target_host = host.strip()
    if not name or not key:
        _fail("ups name and variable are required")
    upsc = shutil.which("upsc")
    if not upsc:
        _fail("upsc binary not installed")
    target = f"{name}@{target_host}" if target_host else name
    proc = subprocess.run([upsc, target, key], capture_output=True, text=True, timeout=10)
    if proc.returncode != 0 or not proc.stdout.strip():
        _fail(_clean_upsc_stderr(proc.stderr) or f"upsc failed for {target} {key}")
    print(proc.stdout.strip().splitlines()[0])


def main(argv: list[str]) -> None:
    if len(argv) < 2:
        _fail("usage: ugos-metrics.py <command> [args...]")
    cmd = argv[1]
    arg1 = argv[2] if len(argv) > 2 else ""
    arg2 = argv[3] if len(argv) > 3 else ""
    arg3 = argv[4] if len(argv) > 4 else ""

    if cmd == "version":
        cmd_version()
    elif cmd == "net":
        cmd_net(arg1)
    elif cmd == "hwmon-temp-discovery":
        cmd_hwmon_temp_discovery()
    elif cmd == "board-temp":
        cmd_board_temp(arg1)
    elif cmd == "fan-discovery":
        cmd_fan_discovery()
    elif cmd == "fan-speed":
        cmd_fan_speed(arg1)
    elif cmd == "mdstat-discovery":
        cmd_mdstat_discovery()
    elif cmd == "mdstat-degraded":
        cmd_mdstat_degraded(arg1)
    elif cmd == "btrfs-discovery":
        cmd_btrfs_discovery()
    elif cmd == "btrfs-errors":
        cmd_btrfs_errors(arg1)
    elif cmd == "ups-discovery":
        cmd_ups_discovery(arg1)
    elif cmd == "ups-var":
        cmd_ups_var(arg1, arg2, arg3)
    else:
        _fail(f"unknown command: {cmd}")


if __name__ == "__main__":
    main(sys.argv)
