# Änderungen

## Ubuntu 0.2.2 — 11. Dezember 2026

- Native GTK-Oberfläche für Ubuntu 24.04 mit GNOME-Symbol und Anwendungsstarter.
- Lüfterkurven und Sensoren über Linux hwmon mit begrenztem Hardwaredienst.
- Quellcode, eigenständige Installation und Ubuntu-Anleitungen auf Deutsch und Englisch.

## MacBreeze 2.2 — 11. Dezember 2026

- Signiertes T2-SMC-Modul mit regulärem PawnIO 2.2.0; keine neue Testsignatur- oder Startsicherheitsänderung.
- Separate T2-Einrichtung mit Erkennung, Ja/Nein-Abfrage und Prüfung des offiziellen Installers. Vorhandene Treiber werden nicht automatisch entfernt.
- Mehrere eigene Sensornamen bleiben erhalten; Rohansicht verwendet die tatsächlichen SMC-Schlüssel.
- Vor dem Anwenden gespeicherte Kurvenprofile behalten einen gültigen Sensor; leere alte Sensorauswahl fällt auf „höchste Temperatur“ zurück.
- Tray-Temperatur kann Fahrenheitwerte über 199 anzeigen.
- Kommandozeile begrenzt feste RPM je Lüfter und weist ungültige, negative oder nicht endliche Eingaben ab.
- MacBreeze-Logo und Farben auch im Setup, Setup-Texte Deutsch/Englisch; alle acht Designs bleiben erhalten.
- Neue deutsche und englische README, Installationshinweise, Release-Texte und native Screenshots mit Simulationskennzeichnung.

Technischer Import geprüft gegen Originalstand `38f1c28` nach Version 1.10.1. Vollständige Herkunftshinweise stehen in `NOTICE` und `THIRD-PARTY.md`.

## MacBreeze 2.1 — 10. November 2026

- Drei zusätzliche Layouts: Studio, Cockpit und Fokus.
- Gespeicherte Akzentfarbe mit Vorschlägen, Hex-Eingabe und Rücksetzen.
- Lesbare Schriftfarbe auf benutzerdefinierten Akzentflächen.
- Zusätzliche Bestätigung vor der vorhandenen T2-Einrichtung.
- Setup-EXE für das aktuelle Benutzerkonto und Deinstaller.
- Version 2.0 bleibt als Archiv und Release v2.0.0 erhalten.


## MacBreeze 2.0

Erste veröffentlichte Version von MacBreeze, entstanden aus RPMac 1.10.1.

**Neu**
- Neuer Name und neues Symbol
- Alle 24 EU-Amtssprachen – automatisch nach Windows-Sprache, Auswahl oben in der Menüleiste
- Übersetzungen als JSON-Dateien in `tools/i18n/` (Generator `tools/gen_i18n.py`)
- 5 Looks: Modern dunkel, Gaming / RGB, macOS hell, macOS dunkel, Minimal – mit runder Drehzahl-Anzeige
- Smarter Systemmonitor: CPU, Arbeitsspeicher, Netzwerk, Systemlaufwerk, Akku, Programme mit der meisten Last, Hinweise zur Hitze-Ursache
- Kurzinfo beim Drüberfahren über das Symbol neben der Uhr
- Fenster frei veränderbar und maximierbar, Größe/Position werden gemerkt
- Menüleiste wahlweise links oder oben
- Start als Administrator ohne UAC-Abfrage (Desktop-Verknüpfung) und Autostart beim ersten Start
- Eigener Einstellungsordner `%APPDATA%\MacBreeze` (Einstellungen von RPMac werden einmalig übernommen)
- Foto-Modus (`FOTOS.bat`) für Screenshots

**Behoben (T2-Macs)**
- Lüftersteuerung war auf T2-Macs blockiert: Die Markierung „SMC antwortet nicht“ aus der Port-Prüfung wurde nach dem Wechsel auf PawnIO nie zurückgesetzt
- Fehlermeldung verwies auf den falschen PawnIO-Installer; jetzt mit klarer Anleitung und Knopf „Automatisch reparieren“
- Einrichtungs-Skript lief aus der 32-Bit-App in der 32-Bit-PowerShell, in der `bcdedit` fehlt
- Overlay-Umschaltung vertikal/horizontal konnte hängen bleiben

Die Versionsgeschichte von RPMac: [`docs/RPMac-RELEASE_NOTES.md`](docs/RPMac-RELEASE_NOTES.md)
