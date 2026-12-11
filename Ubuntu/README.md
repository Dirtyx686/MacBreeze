# MacBreeze für Ubuntu 24.04

MacBreeze unterstützt Ubuntu mit einer nativen GTK-Oberfläche, einem Symbol in der oberen GNOME-Leiste, acht Designs, Temperatur- und Systemüberwachung sowie Lüftersteuerung über Linux hwmon.

Geprüft auf einem Intel MacBookPro15,1 mit Ubuntu 24.04, GNOME 46 unter Wayland und einem T2-Kernel mit `macsmc_hwmon`. Auf diesem Gerät werden beide Lüfter sowie Temperatur-, Spannungs-, Strom- und Leistungssensoren gelesen. Beide Lüfter wurden mit ihren eigenen Kennlinien betrieben. Andere Modelle benötigen eigene Hardwaretests.

## Installieren und starten

Das gesamte Repository herunterladen oder klonen und im Repository-Ordner ausführen. Den Ordner anschließend an diesem Ort aufbewahren, da das Startsymbol auf ihn verweist.

```bash
bash Ubuntu/install.sh
sudo bash Ubuntu/MacTools-Ubuntu/setup-hardware.sh
```

**Anwendungen anzeigen → MacBreeze · Ubuntu** öffnet die Oberfläche. Über das Symbol in der oberen GNOME-Leiste erreichst du das Programm ebenfalls. **Einstellungen** enthält Design, Sprache, Einheiten, Fenster- und Autostartoptionen.

Das erste Skript installiert die Ubuntu-Abhängigkeiten und das Startsymbol für dein Benutzerkonto. Der Hardware-Einrichter installiert `macbreeze-hardware.service`. Der Kernel muss `macsmc_hwmon` bereitstellen. Die Oberfläche läuft als normaler Benutzer und kommuniziert lokal mit dem Hardwaredienst.

## Lüfter und Systemwerte

Für jeden Lüfter stehen Automatik, feste Drehzahl und eine bearbeitbare Temperaturkurve mit eigener Sensorauswahl zur Verfügung. Profile speichern die Einstellungen. Die Oberfläche zeigt Drehzahlgrenzen, Sensorwerte, CPU, Arbeitsspeicher, Netzwerk, Batterie und Prozesse. Protokollierung und das schwebende Temperaturfenster sind enthalten. Die Position eines schwebenden Fensters unterliegt den Regeln der Desktop-Umgebung.

Der Hardwaredienst begrenzt Drehzahlen auf die gemeldeten Hardwarebereiche und prüft Temperatur- und Lüfterdaten. Die Oberfläche erneuert ihre Steuerungsfreigabe regelmäßig. Läuft sie ab oder beendet sich der Dienst, wird die Hardware-Automatik wieder angefordert. Der Überhitzungsschutz prüft die vorhandenen Sensoren. Automatisches Herunterfahren wird nur nach Aktivierung der entsprechenden Option ausgeführt.

## Diagnose und Entfernen

```bash
systemctl status macbreeze-hardware.service
journalctl -b -u macbreeze-hardware.service
python3 Ubuntu/MacBreeze/Linux/macbreeze.py --smoke-test
```

Die Einstellungen liegen unter `~/.config/macbreeze-linux/`. Zum Entfernen des Hardwarediensts zuerst MacBreeze beenden und `sudo bash Ubuntu/MacTools-Ubuntu/setup-hardware.sh --uninstall` ausführen. Das persönliche Startsymbol liegt unter `~/.local/share/applications/macbreeze-linux.desktop`, der optionale Autostart unter `~/.config/autostart/macbreeze-linux.desktop`.

Die Linux-Fassung unterliegt GPL-2.0-only. Herkunft und vollständige Lizenztexte stehen im Repository in `NOTICE`, `LICENSE` und `THIRD-PARTY.md`.

[English](README.en.md)
