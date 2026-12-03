# DuoOrganizer v0.2

Automatically organize an iPhone Home Screen into sensible folders from Windows, without jailbreaking or supervising the device. DuoOrganizer is a Python planner that uses [IconShuffle](https://github.com/YakupEmreYerli/IconShuffle) for device communication, validation, backup, and application.

## Compatibility

A user-confirmed end-to-end test on Windows with an iPhone Duo running iOS 27.1 successfully organized 282 moved entries into a 17-folder layout, reducing 13 pages to 2. This is one device test, not a guarantee of other devices, versions, or rollback. The software is experimental.

## Getting started

1. Download this repository as a ZIP and extract it.
2. Install Python 3.11+ (including the Python launcher) and Apple Devices or iTunes for Windows.
3. Connect only the intended iPhone, unlock it, and trust the computer if prompted.
4. Run `Start.cmd`. It installs the upstream IconShuffle engine into a virtual environment if needed, reads the device, generates a preview, and validates it. It does not write to the phone.
5. Review `proposed.txt` and `validation.txt` in the timestamped `runs` directory. Stop if anything is unexpected. Keep the original layout and upstream snapshots.
6. Only when satisfied, drag `proposed.toml` onto `Apply.cmd`, review the fresh validation, type APPLY, and respond to IconShuffle's confirmation. Keep the device connected and unlocked. Do not use force or removal flags.

If the write fails, inspect the device and terminal output before retrying. The engine is designed to back up, verify and roll back failed writes, but rollback is not guaranteed. From the project folder, `.venv\Scripts\iconshuffle.exe backups` lists backups; `.venv\Scripts\iconshuffle.exe restore latest` is the interactive restore command. Confirm the device and backup before restoring.

## Features and limitations

- 17 editable categories in categories.json. Matches real app names and selected bundle IDs; unknown apps remain in the existing layout where possible.
- Preserves the dock, widgets and web clips as entries; actual widget positions, hidden pages and folded/unfolded geometry may change. Four selected system apps remain standalone.
- Leaves App Library-only apps alone. Does not install or uninstall apps.
- Validates the visible app and special-item multiset before generating a plan. The upstream checker must also pass.
- Local only; no AI API or cloud upload in this version. Never publish your inventory, pairing records, snapshots, backups or runs.
- Start.cmd installs from IconShuffle's upstream main branch, which is not pinned. Inspect upstream code and record the version before using it. Windows support is beta upstream.
- Python source and command launchers, not a standalone executable or IPA.

## Tests

Run `py -3 -m unittest -v` (nine synthetic tests). Offline usage: `py -3 organize.py original.toml inventory.json proposed.toml`.

## Roadmap

Windows graphical editor, per-app category overrides, folder presets, reviewable layout previews, optional AI classification with explicit opt-in, and portable executable builds. Native iOS feasibility is a separate investigation: ordinary sideloading does not itself grant permission to enumerate apps or write SpringBoard's layout.

## Credits

DuoOrganizer wraps IconShuffle rather than reimplementing its device protocol. See the [upstream repository](https://github.com/YakupEmreYerli/IconShuffle) for its documentation, license and credits. No upstream code is bundled here.
