<p align="center"><img src="resources/MacBreeze.png" width="88" alt="MacBreeze"></p>

# MacBreeze 2.2

[Deutsch](README.md) · [English](README.en.md)

**Lüftersteuerung und Systemmonitor für Intel-Macs unter Windows / Boot Camp und Ubuntu 24.04.**

Dein MacBreeze-Design: **Studio, Cockpit oder Fokus**, dazu fünf klassische Looks und eine gespeicherte Akzentfarbe. Version 2.2 aktualisiert die T2-Anbindung und behebt Fehler bei Sensoren, Kurvenprofilen und Drehzahlwerten.

[Setup herunterladen](https://github.com/Dirtyx686/MacBreeze/releases/download/v2.2.0/MacBreeze-2.2-Setup.exe) · [Alle Downloads und Prüfsummen](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0) · [Installation](docs/INSTALLATION.md) · [Bilder](docs/SCREENSHOTS.md)

## Ubuntu 24.04

Die native GTK-Version bietet Lüfterkurven, Temperatur- und Systemüberwachung, acht Designs und ein Symbol in der oberen GNOME-Leiste. **MacBreeze · Ubuntu** erscheint unter **Anwendungen anzeigen**. Der Linux-Hardwaredienst steuert die Lüfter über `macsmc_hwmon`.

Geprüft auf MacBookPro15,1 mit Ubuntu 24.04 und GNOME 46 / Wayland. [Ubuntu installieren und einrichten](Ubuntu/README.md) · [English Ubuntu guide](Ubuntu/README.en.md). Die nachfolgenden Angaben zu Version 2.2 und zum Setup beziehen sich auf Windows.

## Neu in 2.2 für Windows

- **Signierte T2-Anbindung:** Das signierte SMC-Modul arbeitet mit regulärem PawnIO. Die neue Einrichtung benötigt weder die unrestricted-Ausgabe noch Änderungen an Windows-Testsignatur oder Startsicherheit.
- **Erkennung und Abfrage:** Auf erkannten T2-Modellen wird fehlendes PawnIO separat angeboten. Vor der Installation erscheint eine Ja/Nein-Abfrage. Installer-Datei und Prüfsumme sind festgelegt; vorhandene Treiber werden nicht automatisch entfernt.
- **Fehlerkorrekturen:** Benannte Sensoren zeigen in der Rohansicht wieder Werte; mehrere eigene Sensornamen bleiben erhalten. Kurvenprofile behalten einen gültigen Sensor, auch wenn sie vor „Kurve anwenden“ gespeichert wurden. Die Tray-Anzeige endet in Fahrenheit nicht mehr bei 199 °F.
- **Kommandozeile:** Feste Drehzahlen werden je Lüfter begrenzt. Negative, nicht endliche und ungültige Eingaben werden abgewiesen; ohne lesbaren Bereich wird keine feste Drehzahl angewendet.
- **Unser Auftritt:** MacBreeze-Logo in App und Setup, acht Designs und eigene Farben; Setup auf Deutsch oder Englisch.

## Oberfläche

Die Bilder zeigen die native App **mit simulierten Messwerten, ohne Hardwareverbindung**.

![MacBreeze 2.2 Studio – simulierte Werte](docs/screenshots/v22-studio-de.png)
![MacBreeze 2.2 Cockpit – simulierte Werte](docs/screenshots/v22-cockpit-de.png)
![MacBreeze 2.2 Fokus – simulierte Werte](docs/screenshots/v22-focus-de.png)

**Einstellungen → Look** bietet Studio, Cockpit, Fokus, Modern dunkel, Gaming / RGB, macOS hell, macOS dunkel und Minimal. Unter **Akzentfarbe** eine Vorlage oder einen eigenen `#RRGGBB`-Wert wählen. Die Wahl bleibt nach dem Neustart erhalten.

![Design- und Farbauswahl – simulierte Sitzung](docs/screenshots/v22-settings-de.png)

## Installation oder Update

1. Eine laufende MacBreeze-Version über ihr Symbol neben der Uhr → **Beenden** schließen. Das Fenster-X kann die App nur verstecken.
2. **MacBreeze-2.2-Setup.exe** aus [Releases](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0) starten. Das Setup installiert im aktuellen Benutzerkonto nach `%LOCALAPPDATA%\Programs\MacBreeze`. Profile, Design und Farben in `%APPDATA%\MacBreeze` bleiben erhalten.
3. MacBreeze aus dem Startmenü öffnen und die Administratorabfrage prüfen. Zunächst **Auto**, Sensorwerte, Drehzahlen und Treiberstatus kontrollieren.
4. Bei einem T2-Mac ohne PawnIO: **T2-Verbindung einrichten** wählen und die Abfrage lesen. Die App startet dann den offiziellen regulären PawnIO-2.2.0-Installer und prüft anschließend die Verbindung. Falls ein Neustart erforderlich ist, wird das angezeigt.

Alternativ das portable **MacBreeze-2.2-Windows.zip** vollständig in einen dauerhaften Ordner entpacken. Alle Dateien zusammenlassen. Das Setup selbst installiert keine Treiber. Beim ersten App-Start werden geplante Aufgaben und eine Desktop-Verknüpfung angelegt; Autostart lässt sich in den Einstellungen abschalten.

**Voraussetzungen:** Intel-Mac, Windows / Boot Camp, .NET Framework 4.x mit WPF und Administratorrechte für den Hardwarezugriff. Für die T2-Verbindung: Windows 10 ab 1809 in 64 Bit oder Windows 11. Die MacBreeze-Programme sind x86. Die Unterstützung hängt von Modell und Treiber ab; nicht jeder T2-Mac ist abgedeckt. Apple Silicon und beliebige Windows-PCs sind nicht als Lüfter-Hardware unterstützt.

**Hinweis beim Wechsel von 2.1:** Bereits eingerichtete Treiber und Testsignatur werden vom Update nicht automatisch entfernt oder zurückgesetzt. Ein vorhandener PawnIO-Treiber wird nicht ungefragt ersetzt. Details stehen in der [Installationsanleitung](docs/INSTALLATION.md#wechsel-von-21).

## Nutzung

| Bereich | Möglichkeiten |
|---|---|
| Lüfter | Auto, Max, feste Drehzahl und grafischer Kurveneditor pro Lüfter |
| Sensoren | Temperaturgruppen, Rohwerte, eigene Sensornamen |
| System | CPU, Arbeitsspeicher, Netzwerk, Systemlaufwerk, Akku und Prozesse |
| Profile | Einstellungen speichern, Startprofil festlegen, im Infobereich wechseln |
| Anzeige | Acht Designs, Akzentfarbe, Overlay und Kurzinfo im Infobereich |
| Sprache | 24 auswählbare Sprachen; fehlende Übersetzungen fallen auf Englisch zurück |
| Aufzeichnung | Messwerte als CSV speichern |

Die optionalen Temperaturregeln sind kein garantierter Überhitzungsschutz. Einstellungen und Protokolle können private Daten enthalten und gehören nicht ungeprüft in Fehlerberichte.

## Prüfung und Entwicklung

Windows-Build, Installer-Paket, 78 Kernprüfungen und 13 native UI-Simulationen wurden geprüft. **Kein neuer Funktionstest der Lüftersteuerung oder Treiberinstallation auf echter Apple-Hardware.** MacBreeze-App und Setup sind nicht codesigniert; der separat mitgelieferte offizielle PawnIO-Installer ist unverändert und signiert.

Selbst bauen: `build.bat`, anschließend `powershell -NoProfile -File installer\build-installer.ps1`. Der Build lädt bei Bedarf den über SHA-256 festgelegten offiziellen PawnIO-Installer herunter, installiert ihn aber nicht.

[Build-Anleitung](docs/BUILD.md) · [Prüfbericht](docs/VERIFICATION-2.2.md) · [Änderungen](CHANGELOG.md) · [Release DE/EN](docs/releases/v2.2.0.md)

## Lizenz

Hauptprogramm: **GPL-2.0-only**. Komponenten haben eigene Lizenzbedingungen. Vollständige ursprüngliche Copyright- und Herkunftshinweise bleiben in [NOTICE](NOTICE), [LICENSE](LICENSE), [THIRD-PARTY.md](THIRD-PARTY.md) und `LICENSES/` erhalten und werden mitgeliefert.
