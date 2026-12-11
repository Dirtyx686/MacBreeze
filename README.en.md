<p align="center"><img src="resources/MacBreeze.png" width="88" alt="MacBreeze"></p>

# MacBreeze 2.2

[Deutsch](README.md) · [English](README.en.md)

**Fan control and system monitoring for Intel Macs running Windows / Boot Camp and Ubuntu 24.04.**

Your MacBreeze design: **Studio, Cockpit or Focus**, plus five classic styles and a saved accent color. Version 2.2 updates the T2 connection and fixes sensor, curve-profile and RPM-input bugs.

[Download setup](https://github.com/Dirtyx686/MacBreeze/releases/download/v2.2.0/MacBreeze-2.2-Setup.exe) · [All downloads and checksums](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0) · [Installation](docs/INSTALLATION.en.md) · [Screenshots](docs/SCREENSHOTS.md)

## Ubuntu 24.04

The native GTK version provides fan curves, temperature and system monitoring, eight themes and a GNOME top-panel icon. **MacBreeze · Ubuntu** appears in **Show Applications**. Its Linux hardware service controls the fans through `macsmc_hwmon`.

Verified on MacBookPro15,1 with Ubuntu 24.04 and GNOME 46 / Wayland. [Install and configure Ubuntu](Ubuntu/README.en.md) · [Deutsche Ubuntu-Anleitung](Ubuntu/README.md). The following version 2.2 and setup details describe the Windows edition.

## New in 2.2 for Windows

- **Signed T2 connection:** The signed SMC module works with regular PawnIO. The new setup needs neither the unrestricted edition nor changes to Windows test-signing or boot-security settings.
- **Detection and confirmation:** On detected T2 models, missing PawnIO is offered as a separate step, with a Yes/No confirmation before installation. The installer version and hash are pinned. Existing drivers are not automatically removed.
- **Fixes:** Named sensors show readings in the raw list again, and adding another custom sensor no longer removes previous names. Curve profiles retain a valid sensor even when saved before pressing Apply curve. The tray temperature display no longer stops at 199 °F.
- **Command line:** Fixed RPM is clamped for each fan. Negative, non-finite and invalid inputs are rejected. Fixed RPM is not applied without a readable fan range.
- **MacBreeze identity:** Our logo in the app and setup, eight styles and custom colors; setup in German or English.

## Interface

These are native app screenshots **with simulated readings and no hardware connection**.

![MacBreeze 2.2 Studio – simulated readings](docs/screenshots/v22-studio-en.png)
![MacBreeze 2.2 Cockpit – simulated readings](docs/screenshots/v22-cockpit-en.png)
![MacBreeze 2.2 Focus – simulated readings](docs/screenshots/v22-focus-en.png)

**Settings → Look** offers Studio, Cockpit, Focus, Modern dark, Gaming / RGB, macOS light, macOS dark and Minimal. Choose an **Accent color** preset or enter a custom `#RRGGBB` value. Your selection is saved between sessions.

![Style and accent-color settings – simulated session](docs/screenshots/v22-settings-en.png)

## Install or update

1. Close a running MacBreeze instance using its tray icon → **Exit**. The window's X may only hide the app.
2. Run **MacBreeze-2.2-Setup.exe** from [Releases](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0). Setup installs for your Windows account in `%LOCALAPPDATA%\Programs\MacBreeze`. Profiles, design and colors in `%APPDATA%\MacBreeze` are retained.
3. Open MacBreeze from the Start menu and review the administrator prompt. Start with **Auto** and check sensors, RPM and driver status.
4. On a T2 Mac without PawnIO, select **Set up T2 connection** and read the confirmation. The app runs the official regular PawnIO 2.2.0 installer, then checks the connection. It reports if a Windows restart is required.

Alternatively, extract the complete portable **MacBreeze-2.2-Windows.zip** into a permanent folder. Keep all files together. Setup itself installs no drivers. On first app launch, scheduled tasks and a desktop shortcut are created; startup can be disabled in Settings.

**Requirements:** An Intel Mac, Windows / Boot Camp, .NET Framework 4.x with WPF and administrator privileges for hardware access. T2 connectivity needs 64-bit Windows 10 1809 or later, or Windows 11. MacBreeze programs are x86. Support depends on the model and driver; not every T2 Mac is covered. Apple Silicon and arbitrary Windows PCs are not supported fan hardware.

**Upgrading from 2.1:** Existing drivers and test-signing settings are not automatically removed or reset by the update. Installed PawnIO is not silently replaced. See the [installation guide](docs/INSTALLATION.en.md#upgrading-from-21).

## Usage

| Area | Options |
|---|---|
| Fans | Auto, Max, fixed RPM and a graphical temperature-curve editor per fan |
| Sensors | Temperature groups, raw readings, custom sensor names |
| System | CPU, memory, network, system drive, battery and processes |
| Profiles | Save settings, choose a startup profile, switch from the system tray |
| Display | Eight styles, accent colors, overlay and tray information panel |
| Language | 24 selectable languages; missing translations fall back to English |
| Recording | Save measurements to CSV |

Optional temperature rules do not guarantee protection against overheating. Settings and logs may contain private information; review them before sharing a bug report.

## Verification and development

Windows builds, the installer payload, 78 core checks and 13 native UI simulations were verified. **No new real-Apple-hardware test of fan control or driver installation was performed.** The MacBreeze app and setup are unsigned. The separately bundled official PawnIO installer is unmodified and signed.

Build with `build.bat`, followed by `powershell -NoProfile -File installer\build-installer.ps1`. If needed, the build downloads the official PawnIO installer pinned by SHA-256; it does not install it.

[Build guide](docs/BUILD.md) · [Verification](docs/VERIFICATION-2.2.md) · [Changes](CHANGELOG.md) · [Release DE/EN](docs/releases/v2.2.0.md)

## License

Main program: **GPL-2.0-only**. Components have their own terms. Complete original copyright and attribution notices are retained in [NOTICE](NOTICE), [LICENSE](LICENSE), [THIRD-PARTY.md](THIRD-PARTY.md) and `LICENSES/`, and ship with the packages.
