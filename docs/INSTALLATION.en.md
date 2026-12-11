# Installing and updating MacBreeze 2.2

Ubuntu 24.04 is also supported. Installation and the Linux hardware service are covered in the [Ubuntu guide](../Ubuntu/README.en.md). The following setup instructions apply to Windows.


## Installer or portable ZIP

Download the setup EXE or the complete portable ZIP from [Release v2.2.0](https://github.com/Dirtyx686/MacBreeze/releases/tag/v2.2.0). Before updating, exit the running app through its system-tray menu. The window's X may only hide it.

The setup installs for your account in `%LOCALAPPDATA%\Programs\MacBreeze`, creates a Start-menu shortcut and registers an uninstall entry. Profiles, layout and colors remain in `%APPDATA%\MacBreeze`. Setup itself installs no drivers and changes no boot-security settings.

For portable use, extract every file into a permanent folder. Keep `MacBreeze.exe`, its config, `smccore.exe`, `inpout32.dll`, `AppleT2Smc.bin`, `PawnIO_setup.exe` and license files together. Do not mix individual files from different versions.

## First launch

1. Open MacBreeze and review its administrator prompt.
2. Keep fans on **Auto** initially. Check RPM, sensor values and the driver status.
3. Configure manual RPM or curves only after those checks. Avoid running multiple fan-control apps together.
4. On first launch, MacBreeze creates scheduled tasks `MacBreeze` and `MacBreeze-Start` and a desktop shortcut. Startup is initially enabled; disable **Settings → Start with Windows** if desired.

## T2 Macs

The included `AppleT2Smc.bin` is the signed module from PawnIO.Modules 0.2.12. It uses the regular PawnIO driver. The new setup does not need the unrestricted edition or a change to Windows test-signing or boot security.

On a detected T2 Mac without PawnIO, select **Set up T2 connection** and read the Yes/No prompt. MacBreeze checks the included official PawnIO 2.2.0 installer by size and SHA-256, runs it in a protected temporary folder, then rechecks the SMC connection. It reports when a restart is required. Existing PawnIO is not silently removed or replaced; an installed driver that cannot be reached produces guidance instead of an automatic uninstall.

T2 support requires 64-bit Windows 10 1809 or later, or Windows 11. Support remains model-dependent. A detected T2 identifier does not guarantee that its SMC layout is supported. A module error such as `LoadBinary err 50` can indicate an unsupported model. Include your model identifier when reporting it.

## Upgrading from 2.1

Personal profiles, colors and the selected style keep the same settings format and location. MacBreeze 2.2 replaces the old repair helper with a compatibility launcher that only opens the app.

If 2.1 already installed an unrestricted driver or enabled Windows test-signing, installing 2.2 does **not** undo those changes. The signed module can also load with some older configurations; an old PawnIO version can require an update. Review the installed driver and other software that uses it before making system changes. Consult the official [PawnIO documentation](https://pawnio.eu) for driver installation/removal. MacBreeze does not change Secure Boot, remove drivers or reset boot settings during its update.

## Designs, data and uninstalling

Use **Settings → Look** to choose among eight styles. Select a preset accent or a custom `#RRGGBB` value. The selection is saved. Profiles may also be chosen for automatic application at startup.

Logs and settings in `%APPDATA%\MacBreeze` can contain process names, hardware details or local paths. Review them before sharing. The app can remain running in the system tray; use **Exit** to stop it fully.

To uninstall, disable startup in the app, exit it, then use Windows Settings → Apps → MacBreeze. Personal settings, scheduled tasks and PawnIO are retained. Remove remaining scheduled tasks through Windows Task Scheduler if no longer needed. `Uninstall.exe` can be removed manually after it closes.

The MacBreeze app and setup are unsigned. SHA-256 checksums identify release files; they are not an independent security certification. The bundled official PawnIO installer is signed and unmodified. No new real-hardware fan-control or driver-installation test was performed for 2.2.
