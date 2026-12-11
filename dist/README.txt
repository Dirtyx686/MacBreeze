MacBreeze 2.2 - Windows / Boot Camp
==================================

DEUTSCH
Lueftersteuerung und Systemmonitor fuer Intel-Macs unter Windows.
Studio, Cockpit, Fokus, fuenf klassische Looks und eigene Akzentfarben.

Update: App ueber das Symbol neben der Uhr > Beenden schliessen.
MacBreeze-2.2-Setup.exe installieren oder das vollstaendige Windows-ZIP
in einen dauerhaften Ordner entpacken. Alle Dateien zusammenlassen.
Profile, Design und Farben bleiben unter %APPDATA%\MacBreeze erhalten.

MacBreeze.exe verlangt Administratorrechte. Zuerst Auto, Sensoren,
Drehzahlen und Treiberstatus pruefen. Autostart laesst sich in den
Einstellungen abschalten. Das X kann die App nur verstecken.

T2: Signiertes SMC-Modul mit regulaerem PawnIO. Bei Bedarf bietet die
App eine separate Einrichtung mit Ja/Nein-Abfrage an. Der offizielle
PawnIO-2.2.0-Installer wird anhand der Pruefsumme geprueft. Bestehende
Treiber werden nicht automatisch entfernt, Startsicherheit und bereits
bestehende Testsignatur nicht veraendert. Ein Neustart kann noetig sein.

ENGLISH
Fan control and system monitoring for Intel Macs on Windows.
Studio, Cockpit, Focus, five classic styles and custom accent colors.

Exit a running app from its tray menu before updating. Install the setup
or extract the entire portable ZIP. Keep every file together. Profiles,
design and colors remain in %APPDATA%\MacBreeze. The app requires admin
access. Start with Auto and check sensors, RPM and driver status first.

T2 uses the signed SMC module and regular PawnIO. The app offers a separate
setup with Yes/No confirmation if needed. The official PawnIO installer
is hash-checked. Existing drivers are not automatically removed and no
boot-security or existing test-signing settings are changed. A restart
may be required.

Downloads, source and DE/EN guides:
https://github.com/Dirtyx686/MacBreeze
https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0

Main program: GPL-2.0-only (LICENSE.txt / NOTICE.txt).
InpOut32: MIT (LICENSE-InpOut32.txt).
AppleT2Smc: LGPL-2.1-or-later (LICENSE-AppleT2Smc.txt).
Official PawnIO installer: separate freeware; NOTICE-PawnIO-Setup.txt.

MacBreeze app/setup are unsigned. The official PawnIO installer is signed.
Build and isolated regressions were checked. No new real-hardware test.
Compatibility depends on the Mac model and driver configuration.
