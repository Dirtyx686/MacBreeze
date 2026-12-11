# MacBreeze 2.2 installieren oder aktualisieren

Ubuntu 24.04 wird ebenfalls unterstützt. Installation und Linux-Hardwaredienst sind in der [Ubuntu-Anleitung](../Ubuntu/README.md) beschrieben. Die folgenden Setup-Schritte gelten für Windows.


[English](INSTALLATION.en.md)

## Setup oder portables ZIP

Unter [Release v2.2.0](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0) die Setup-EXE oder das vollständige Windows-ZIP herunterladen. Eine laufende App vorher über das Symbol neben der Uhr → **Beenden** schließen. Das X kann die App nur verstecken.

Das Setup installiert für dein Benutzerkonto nach `%LOCALAPPDATA%\Programs\MacBreeze`, legt einen Startmenüeintrag an und registriert einen Deinstaller. Profile, Design und Farben unter `%APPDATA%\MacBreeze` bleiben erhalten. Das Setup selbst installiert keine Treiber und verändert die Startsicherheit nicht.

Für portable Nutzung das gesamte ZIP in einen dauerhaften Ordner entpacken. `MacBreeze.exe`, Konfiguration, `smccore.exe`, `inpout32.dll`, `AppleT2Smc.bin`, `PawnIO_setup.exe` und Lizenzdateien zusammenlassen. Keine einzelnen Programmdateien verschiedener Versionen mischen.

## Erster Start

1. MacBreeze öffnen und die Administratorabfrage prüfen.
2. Zunächst **Auto** verwenden. Drehzahlen, Temperaturwerte und Treiberstatus kontrollieren.
3. Manuelle RPM oder Kurven erst nach dieser Prüfung einstellen. Keine zweite Lüftersteuerung gleichzeitig verwenden.
4. Beim ersten Start entstehen die Aufgaben `MacBreeze` und `MacBreeze-Start` sowie eine Desktop-Verknüpfung. Autostart ist zunächst aktiv; bei Bedarf **Einstellungen → Mit Windows starten** ausschalten.

## T2-Macs

Das enthaltene `AppleT2Smc.bin` ist das signierte Modul aus PawnIO.Modules 0.2.12 und verwendet reguläres PawnIO. Die neue Einrichtung benötigt keine unrestricted-Ausgabe und keine Änderungen an Testsignatur oder Startsicherheit.

Auf einem erkannten T2-Mac ohne PawnIO **T2-Verbindung einrichten** wählen und die Ja/Nein-Abfrage lesen. MacBreeze prüft den mitgelieferten offiziellen PawnIO-2.2.0-Installer anhand von Größe und SHA-256, startet ihn aus einem geschützten temporären Ordner und prüft anschließend die SMC-Verbindung neu. Ein erforderlicher Neustart wird angezeigt. Vorhandenes PawnIO wird nicht ungefragt entfernt oder ersetzt. Bei einem bereits installierten, aber nicht erreichbaren Treiber gibt es einen Hinweis statt einer automatischen Deinstallation.

Die T2-Anbindung erfordert Windows 10 ab 1809 in 64 Bit oder Windows 11. Die Unterstützung bleibt modellabhängig: Eine erkannte T2-Modellkennung garantiert keine passende SMC-Registerbelegung. Beispielsweise kann `LoadBinary err 50` ein nicht unterstütztes Modell anzeigen. Bei Fehlerberichten die Modellkennung angeben.

## Wechsel von 2.1

Profile, Farben und Design verwenden dasselbe Dateiformat und denselben Einstellungsordner. Der bisherige Reparaturhelfer wird in 2.2 durch einen Kompatibilitätsstarter ersetzt, der lediglich die App öffnet.

Hat 2.1 bereits einen unrestricted-Treiber installiert oder die Testsignatur eingeschaltet, macht die Installation von 2.2 dies **nicht automatisch rückgängig**. Das signierte Modul kann auch mit manchen älteren Konfigurationen laden; eine zu alte PawnIO-Version kann ein Update erfordern. Vor Änderungen prüfen, welche anderen Anwendungen PawnIO verwenden. Für Installation und Entfernung des Treibers gilt die offizielle [PawnIO-Dokumentation](https://pawnio.eu). Das MacBreeze-Update ändert weder Secure Boot noch Startoptionen und entfernt keine Treiber.

## Design, Daten und Entfernen

Unter **Einstellungen → Look** stehen acht Designs. Unter **Akzentfarbe** eine Vorlage oder einen eigenen `#RRGGBB`-Wert wählen. Die Auswahl wird gespeichert. Profile lassen sich auch als Startprofil festlegen.

Einstellungen und Protokolle unter `%APPDATA%\MacBreeze` können Prozessnamen, Gerätedetails oder lokale Pfade enthalten. Vor dem Teilen prüfen. Die App kann im Infobereich weiterlaufen; dort **Beenden** wählen, um sie vollständig zu schließen.

Zum Entfernen zuerst Autostart in der App ausschalten, dann die App beenden und Windows-Einstellungen → Apps → MacBreeze verwenden. Persönliche Einstellungen, geplante Aufgaben und PawnIO bleiben erhalten. Nicht mehr benötigte Aufgaben können über die Windows-Aufgabenplanung entfernt werden. `Uninstall.exe` kann nach dem Schließen manuell gelöscht werden.

MacBreeze-App und Setup sind nicht codesigniert. Die SHA-256-Prüfsummen identifizieren die Release-Dateien; sie sind keine unabhängige Sicherheitszertifizierung. Der mitgelieferte offizielle PawnIO-Installer ist unverändert und signiert. Für 2.2 wurde kein neuer Lüfter- oder Treiberinstallationstest an echter Apple-Hardware ausgeführt.
