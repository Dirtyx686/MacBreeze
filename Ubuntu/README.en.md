# MacBreeze for Ubuntu 24.04

MacBreeze supports Ubuntu with a native GTK interface, a GNOME top-panel icon, eight themes, temperature and system monitoring, and fan control through Linux hwmon.

Verified on an Intel MacBookPro15,1 with Ubuntu 24.04, GNOME 46 on Wayland and a T2 kernel exposing `macsmc_hwmon`. Both fans and temperature, voltage, current and power sensors are read on this device. Both fans have been operated with their individual curves. Other models require their own hardware tests.

## Install and launch

Download or clone the complete repository and run these commands from its root. Keep the folder in this location afterwards because the application shortcut refers to it.

```bash
bash Ubuntu/install.sh
sudo bash Ubuntu/MacTools-Ubuntu/setup-hardware.sh
```

Launch **Show Applications → MacBreeze · Ubuntu**, or use the icon in the GNOME top panel. **Settings** includes appearance, language, units, window and autostart preferences. The initial language is German and can be changed in the app.

The first script installs Ubuntu dependencies and registers the application for your account. Hardware setup installs `macbreeze-hardware.service`. A kernel providing `macsmc_hwmon` is required. The interface runs as a regular user and communicates locally with the hardware service.

## Fans and system data

Each fan supports automatic control, a fixed speed and an editable temperature curve with its own sensor selection. Profiles save these settings. The interface displays fan limits, sensor readings, CPU, memory, network, battery and processes. Logging and a floating temperature window are included. Floating-window placement follows the desktop environment's rules.

The hardware service clamps speeds to the reported hardware limits and validates temperature and fan data. The interface regularly renews its control lease. When the lease expires or the service exits, hardware automatic control is requested again. Overheat protection checks the available sensors. Automatic shutdown requires enabling the corresponding option.

## Diagnose and remove

```bash
systemctl status macbreeze-hardware.service
journalctl -b -u macbreeze-hardware.service
python3 Ubuntu/MacBreeze/Linux/macbreeze.py --smoke-test
```

Settings are stored in `~/.config/macbreeze-linux/`. To remove the hardware service, exit MacBreeze and run `sudo bash Ubuntu/MacTools-Ubuntu/setup-hardware.sh --uninstall`. The user shortcut is `~/.local/share/applications/macbreeze-linux.desktop`, and optional autostart is `~/.config/autostart/macbreeze-linux.desktop`.

The Linux version is licensed under GPL-2.0-only. Full attribution and licensing are provided in the repository's `NOTICE`, `LICENSE` and `THIRD-PARTY.md`.

[Deutsch](README.md)
