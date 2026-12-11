# MacBreeze 2.2 – Prüfbericht / verification

Stand: 11. Dezember 2026.

## Geprüft / verified

- GUI und CLI als x86 mit dem .NET-Framework-Compiler gebaut.
- Setup mit eigener MacBreeze-ICO und PNG-Ressource gebaut; eingebettetes Paket mit `/verify` gelesen, ohne Installation.
- Setup-Oberfläche zusätzlich auf Deutsch und Englisch gerendert; Logo und Markenname geprüft, keine Installation ausgeführt.
- 78 Kernprüfungen: T2-/Nicht-T2-Modellkennung, signiertes Modul nicht doppelt verpacken, Roh-AMX-Erkennung, sprachunabhängige RPM-Eingaben, Ablehnung ungültiger/negativer/nicht endlicher RPM, Ablehnung eines manipulierten Treiberinstallers vor dessen Ausführung und Markenname in allen 24 Sprachoptionen.
- 13 native WPF-Sitzungen mit simulierter SMC-Implementierung: alle acht Designs auf Englisch, Studio/Cockpit/Fokus auf Deutsch und fehlendes PawnIO auf T2 in Deutsch/Englisch.
- In diesen UI-Sitzungen: eigenes Logo vorhanden; keine sichtbare Originalprojekt-Marke; zwei eigene Sensornamen gleichzeitig erhalten; Rohwerte nach SMC-Schlüssel adressiert; gültiger Sensor beim Speichern einer noch nicht angewendeten Kurve; Wiederherstellung alter leerer Kurvensensoren; Speicherung von Design, Farbe und Startprofil; Schriftkontrast auf heller/dunkler Akzentfarbe.
- Produktionskonfiguration, geplante Aufgaben, SMC-Hardware und Treiberinstallation wurden durch die Tests nicht verwendet oder verändert.

Tests: `python tests/verify_update.py`. Der Lauf kompiliert Kopien für den Test mit isoliertem Einstellungsordner. Die Produktionsdatei wird dabei nicht verändert. Ergebnisse und ausdrücklich als Simulation markierte Renderings liegen unter `build/verification/`.

## Abhängigkeiten / dependencies

| Datei / file | Herkunft / origin | SHA-256 |
|---|---|---|
| `AppleT2Smc.bin` | Signierter Build aus PawnIO.Modules 0.2.12, bytegleich zum offiziellen Release-ZIP | `127dc1d3e58b41d2397872669736e9f366a0908fc2ea16745ddf74e685766821` |
| `PawnIO_setup.exe` | Offizieller unveränderter PawnIO-2.2.0-Installer; Authenticode auf diesem PC gültig, Herausgeber namazso | `1f519a22e47187f70a1379a48ca604981c4fcf694f4e65b734aaa74a9fba3032` |
| `resources/MacBreeze.ico` | Eigenes bisheriges MacBreeze-Logo, unverändert | `f12e44789b851ebfe5871064eece6d45d54309be45de2a8f4d3c2a2dbfc58e3e` |
| `resources/MacBreeze.png` | Eigenes bisheriges MacBreeze-Logo, unverändert | `4ea710e0923b4012619a8fec0a5ba8104f1564c12b8f78e1dc243d89d0883e34` |

Der Modulquellcode ist byteinhaltlich nach normalisierten Zeilenenden identisch mit `AppleT2Smc.p` aus PawnIO.Modules-Tag 0.2.12. Die zugehörigen Include-Dateien mit Lizenzhinweisen sind nun unter `src/pawnio/include/` enthalten. Ein Neubau oder eine kryptografische Überprüfung der Modulsignatur mit PawnIO auf echter Hardware war nicht Teil dieses Tests; geprüft wurde die Bytegleichheit zur offiziellen signierten Veröffentlichung.

Technischer Vergleich: Originalprojekt-Version 1.10.1 bis Commit `38f1c28`; Herkunft und Original-Copyrights siehe `NOTICE` und `THIRD-PARTY.md`.

## Grenzen / limits

Kein neuer realer Test von Lüftersteuerung, Suspend/Resume, Treiberinstallation, Neustart oder vollständiger Installation/Deinstallation auf Apple-Hardware. UI-Simulationen beweisen keine Modellkompatibilität oder Überhitzungssicherheit. MacBreeze-App und Setup bleiben nicht codesigniert. Das Update setzt bestehende Testsignatur oder ältere Treiber nicht automatisch zurück.

English: Windows builds, the installer payload, 78 pure core checks and 13 isolated native UI cases passed. Tests used a simulated SMC and isolated settings. No new real-hardware fan-control, driver-installation, reboot, sleep/wake or full install/uninstall test was performed. Compatibility remains model-dependent. MacBreeze app/setup are unsigned; the official PawnIO installer is signed and unmodified.
