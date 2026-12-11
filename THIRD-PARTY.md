# Herkunft und Drittanbieter

| Komponente | Lizenz | Herkunft / Text |
|---|---|---|
| MacBreeze und RPMac-Hauptcode | GPL-2.0-only | [RPMac](https://github.com/golirt1/RPMAC), [LICENSE](LICENSE), [NOTICE](NOTICE) |
| AppleT2Smc-Modul | LGPL-2.1-or-later | Copyright 2026 golirt1, [Quellcode](src/pawnio/AppleT2Smc.p), [LGPL-2.1](LICENSES/LGPL-2.1.txt) |
| InpOut32 / InpOutx64 | MIT | Phil Gibbons und Logix4U, [Original-Lizenz](third_party/InpOut32/LICENSE-MIT.txt), [offizielle Downloads](https://www.highrez.co.uk/downloads/inpout32/) |
| SMC-Protokoll-Herkunft | GPL-2.0-only | Linux `applesmc.c` und smcFanControl; ursprüngliche Copyright-Hinweise stehen in [NOTICE](NOTICE) |

Die Datei `third_party/InpOut32/LICENSE-MIT.txt` stammt unverändert aus dem offiziellen Paket `InpOutBinaries_1501.zip`. Die enthaltene 32-Bit-DLL stimmt mit der beigelegten Laufzeitdatei überein (siehe [Prüfbericht](docs/VERIFICATION.md)). Die Quellen und benötigten nativen Eingabedateien sind unter `third_party/InpOut32` erhalten.

Der offizielle reguläre PawnIO-2.2.0-Installer wird unverändert im Windows- und Setup-Paket mitgeliefert. Er ist eine getrennte Freeware-Abhängigkeit, nicht Teil des GPL-Hauptprogramms. Sein Hinweis erlaubt die unveränderte Weitergabe; siehe [NOTICE-PawnIO-Setup.txt](LICENSES/NOTICE-PawnIO-Setup.txt). Beim Build wird er bei Bedarf von der offiziellen Adresse heruntergeladen und über SHA-256 geprüft. Die App prüft Größe und SHA-256 erneut vor dem bestätigten Aufruf.

`dist/AppleT2Smc.bin` ist bytegleich mit dem signierten Modul aus [PawnIO.Modules 0.2.12](https://github.com/namazso/PawnIO.Modules/releases/tag/0.2.12). Der entsprechende unveränderte Modulquellcode liegt unter `src/pawnio/AppleT2Smc.p`; die zugehörigen Include-Dateien aus Tag 0.2.12 unter `src/pawnio/include/`. Die Header tragen ihre ursprünglichen Copyright- und 0BSD-Lizenzhinweise. Die Modullizenz bleibt LGPL-2.1-or-later. Die Hashes und Prüfumfänge stehen im [Prüfbericht 2.2](docs/VERIFICATION-2.2.md).

Technische Änderungen gegenüber der ursprünglichen Basis wurden aus [RPMac](https://github.com/golirt1/RPMAC), Stand `38f1c28`, integriert. Das umfasst insbesondere die signierte T2-Anbindung und Fehlerkorrekturen in Sensoren, Kurvenprofilen und CLI. MacBreeze-Oberfläche, Designs, Übersetzungen und Logo bleiben eigenständig. Original-Copyrights und GPL-Hinweise bleiben erhalten.
