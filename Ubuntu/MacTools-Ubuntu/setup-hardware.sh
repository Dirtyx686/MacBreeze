#!/usr/bin/env bash
set -euo pipefail
task_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $EUID -ne 0 ]]; then echo "Bitte mit sudo ausführen."; exit 1; fi
if [[ ${1:-} == --uninstall ]]; then
    systemctl disable --now macbreeze-hardware.service
    rm -f /etc/systemd/system/macbreeze-hardware.service /usr/local/lib/macbreeze-linux/fan_service.py
    systemctl daemon-reload
    exit
fi
task_user=${SUDO_USER:-}
if [[ -z $task_user || $task_user == root ]]; then
    echo "Aus dem normalen Benutzerkonto mit sudo starten (Benutzerzugriff wird gezielt eingerichtet)."
    exit 1
fi
task_uid=$(id -u "$task_user")
[[ $task_uid =~ ^[0-9]+$ && $task_uid -ge 1000 ]] || exit 1
modinfo macsmc_hwmon >/dev/null
install -d -m 755 /usr/local/lib/macbreeze-linux
install -m 644 "$task_dir/../MacBreeze/Linux/fan_service.py" /usr/local/lib/macbreeze-linux/fan_service.py
cat > /etc/systemd/system/macbreeze-hardware.service <<EOF
[Unit]
Description=MacBreeze restricted fan control with automatic fallback
After=systemd-udev-settle.service
[Service]
Type=simple
Environment=MACBREEZE_UID=$task_uid
ExecStart=/usr/bin/python3 -I /usr/local/lib/macbreeze-linux/fan_service.py
Restart=on-failure
RestartSec=2
RuntimeDirectory=macbreeze
RuntimeDirectoryMode=0755
NoNewPrivileges=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/sys/devices /sys/module/macsmc_hwmon/parameters /run/macbreeze
PrivateTmp=true
RestrictAddressFamilies=AF_UNIX
RestrictSUIDSGID=true
TimeoutStopSec=5
[Install]
WantedBy=multi-user.target
EOF
modprobe macsmc_hwmon
systemctl daemon-reload
systemctl enable --now macbreeze-hardware.service
systemctl --no-pager --full status macbreeze-hardware.service
