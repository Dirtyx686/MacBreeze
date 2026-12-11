# Selbst bauen

## GUI und Kommandozeilenprogramm

Voraussetzungen: Windows, .NET Framework 4.x mit `csc.exe`, WPF-Referenzen und Schreibrechte im Projektordner. Für den normalen Build sind weder Administratorrechte noch Treiberinstallation erforderlich.

```bat
build.bat
```

Das Skript verwendet zuerst `%WINDIR%\Microsoft.NET\Framework64\v4.0.30319`, alternativ den entsprechenden `Framework`-Ordner. Es erzeugt x86-Programme und kopiert Abhängigkeiten und Lizenzdateien nach `build\`.

`build.bat` kompiliert die Programme, startet sie jedoch nicht. Erst ein späterer App-Start fordert Administratorrechte an und kann Treiber sowie geplante Aufgaben einrichten.

## Setup-EXE bauen

Nach `build.bat` aus dem Projektordner ausführen:

```powershell
.\installer\build-installer.ps1
```

Ergebnis: `build\MacBreeze-2.2-Setup.exe`. Das Skript prüft das eingebettete Paket mit `/verify`, ohne die App zu installieren. Für den Installer wird .NET Framework 4.5 oder neuer benötigt.

## Projektstruktur

| Pfad | Inhalt |
|---|---|
| `src/gui/Designs.cs` | Layouts Studio, Cockpit und Fokus, Akzentfarben |
| `installer/Setup.cs` | Installer und Deinstaller |
| `src/gui/App.cs` | Oberfläche, Profile, Einstellungen, Infobereich und Startaufgaben |
| `src/gui/Smc.cs` | SMC-Zugriff über InpOut32 beziehungsweise PawnIO |
| `src/gui/SysMon.cs`, `TrayPeek.cs` | Systemmonitor und Kurzinfo |
| `src/gui/I18n*.cs` | Übersetzungslogik und erzeugte Sprachdaten |
| `src/smccore.cs` | Kommandozeilenprogramm |
| `src/pawnio/AppleT2Smc.p` | Quellcode des T2-Moduls, LGPL-2.1-or-later |
| `dist/AppleT2Smc.bin` | Mitgeliefertes kompiliertes T2-Modul |
| `third_party/InpOut32/` | Native Bibliotheken, zugehörige Quellen und MIT-Lizenz |
| `src/gui/PawnIoSetup.cs` | Separater, bestätigter Start des geprüften offiziellen PawnIO-Installers |
| `tools/setup-pawnio-t2.ps1` | Kompatibilitätsstarter; öffnet nur MacBreeze |
| `tools/fetch-dependencies.ps1` | SHA-256-geprüfter Download des regulären PawnIO-Installers; keine Installation |

## Übersetzungen

`tools/i18n/*.json` bearbeiten und anschließend aus dem Projektordner ausführen:

```text
python tools/gen_i18n.py
build.bat
```

Englische Texte dienen als Schlüssel. Der Generator meldet fehlende Einträge; diese werden zur Laufzeit auf Englisch angezeigt.

## Native Komponenten

Der normale Build baut InpOut32 und AppleT2Smc nicht neu. Er verwendet die beigelegten Dateien. Die InpOut32-DLL wurde über ihren SHA-256-Wert dem offiziellen Paket `InpOutBinaries_1501.zip` zugeordnet. Dessen Lizenztext ist unverändert beigefügt.

Für einen eigenen Neubau des T2-Moduls sind dessen unveränderter Quellcode und die benötigten Include-Dateien aus PawnIO.Modules 0.2.12 unter `src/pawnio/` enthalten. Ein geeigneter Pawn-Compiler ist zusätzlich erforderlich. Der Build verwendet das signierte Originalmodul; ein eigener Neubau besitzt dessen Signatur nicht. Keine Schutzmechanismen als gewöhnlichen Build-Schritt abschalten.

Der reguläre PawnIO-2.2.0-Installer wird bei Bedarf mit festgelegtem SHA-256 heruntergeladen. Er ist eine unveränderte externe Laufzeitabhängigkeit und wird weder beim Build noch bei `/verify` ausgeführt. Er ist nicht im Git-Quellbaum enthalten, aber in den Windows- und Setup-Paketen.

## Regressionstests ohne Hardware

```text
python tests/verify_update.py
```

Der Lauf benötigt Python 3, Windows und denselben .NET-Compiler. Er prüft Kernfunktionen ohne SMC-Zugriff und rendert alle acht Designs mit einer simulierten SMC-Implementierung. Test-Einstellungen liegen nur unter `build/verification/config/`. Produktionsprofile, geplante Aufgaben und Treiber werden nicht verändert. Bilder tragen einen Simulationshinweis.

Der [Prüfbericht für 2.2](VERIFICATION-2.2.md) dokumentiert Umfang und Grenzen.
