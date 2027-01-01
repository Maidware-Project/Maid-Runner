# Maid Runner

Maid Runner is a Qt-based launcher/search interface for Linux and macOS desktops. It provides a centered search card for quickly finding and launching applications, files, commands, web searches, and Maidware actions.

- **Native Wayland/X11 app behavior on Linux; Aqua on macOS** (environment-dependent integrations)
- **Resident mode** for fast reopen/toggle
- **Unified search:** typing searches across available sources without manual tab switching

## Features
- **Applications:** searches XDG desktop entries (including Flatpak exports) on Linux and `.app` bundles in `/Applications`, `~/Applications`, and `/System/Applications` on macOS; respects `NoDisplay`/`Hidden`/`TryExec`
- **Menu categories:** category tabs (Internet, Games, Multimedia, etc.) when available
- **Maid actions:** quick access to installed Maidware tool actions
- **Files:** filename search from home directory (in-memory scan while running)
- **Run:** PATH binaries (launched in terminal for CLI tools)
- **Calculator:** safe arithmetic evaluation (AST allowlist)
- **Web:** shortcuts/prefixes and SearXNG-powered queries; opens in default browser
- **Palettes:** six Maid Scroll palettes (`dark`, `light`, `tokyo`, `mallow`, `green`, `blue`)

## Quick start

### Homebrew (Linux and macOS)
The tap is [`Maidware-Project/homebrew-tap`](https://github.com/Maidware-Project/homebrew-tap):

```sh
brew tap Maidware-Project/tap
brew trust Maidware-Project/tap   # Homebrew 7+ requires trust for third-party taps
brew install maid-runner
```

Or in one step (Homebrew asks to trust the formula interactively on 7+):

```sh
brew install Maidware-Project/tap/maid-runner
```

The formula installs the app, both launchers (`maid-runner`, `maid-scroll`), `maid-suite-update`, the six palettes, and the Linux desktop entries. It uses Homebrew's `python@3.15` and `pyqt` (PyQt6), so the first install pulls Homebrew's Qt/PyQt6 stack. The formula pins the `v1.1.12` tag tarball with its sha256; the source recipe lives in [`packaging/homebrew/maid-runner.rb`](packaging/homebrew/maid-runner.rb) and is mirrored to the tap.

### OmniPM / OmniOS
The package build emits an OmniOS `.omni` package (`maid-runner-<version>.omni`) that OmniPM can install directly:
```sh
sudo omni install maid-runner-<version>.omni
```
Source recipe: [`packaging/omnios/maid-runner.recipe`](packaging/omnios/maid-runner.recipe). Maid Runner needs Python 3 and PyQt6 at runtime.

### Script installer
```sh
# GitHub (primary)
bash <(curl -fsSL https://raw.githubusercontent.com/Maidware-Project/Maid-Runner/main/install.sh)

# Codeberg (fallback)
bash <(curl -fsSL https://codeberg.org/Maidware_Project/Maid-Runner/raw/branch/main/install.sh)
```

The installer deploys the app, palettes, launcher/desktop entry (Linux), and related files under `~/.local` (no package installation by itself). On macOS it skips the `.desktop` entries.

### Bind a shortcut (recommended)
Bind `maid-runner --toggle` in your desktop/compositor shortcut settings or macOS shortcut settings.

Example (KDE Plasma):
1. **System Settings → Keyboard → Shortcuts → Custom Shortcuts**
2. Add **Command/URL**
3. Command: `maid-runner --toggle` (or `~/.local/bin/maid-runner --toggle` for the script installer)
4. Assign a key (e.g. `Meta+Space`)

Example (macOS):
1. Create a **Quick Action** in Shortcuts.app (or Automator) with a **Run Shell Script** action
2. Use the full path to the Homebrew wrapper, e.g. `$(brew --prefix)/bin/maid-runner --toggle`
3. Assign a keyboard shortcut in the Quick Action details or in **System Settings → Keyboard → Keyboard Shortcuts**

## Usage

### Commands
```sh
maid-runner            # open (starts resident instance if needed)
maid-runner --toggle   # open if hidden, close if open
maid-runner --service  # start hidden and wait (optional autostart)
maid-runner --quit     # stop resident instance
```

### Interaction basics
- **Type** to search across sources
- **Enter** to run/open selected result
- **Esc** or click outside the card to close
- **Tab / Shift+Tab** to browse tabs when query is empty
- **Caps Lock** cycles palettes and persists selection

### Palettes (Maid Scroll)
```sh
maid-scroll list
maid-scroll next
maid-scroll set mallow
```

Set palette during install:
```sh
bash install.sh --set mallow
```

State lives in `~/.config/maid-scroll/theme` on Linux and macOS. Custom commands are read from `~/.config/maid-runner/commands.json` (or `$XDG_CONFIG_HOME` when set).

## Supported platforms (best effort)
- **Linux desktops:** KDE Plasma, GNOME, XFCE, MATE, Cinnamon, LXQt
- **Linux compositors/WMs:** Hyprland, Sway, i3 (Wayland/X11 as applicable)
- **Linux shells/environments:** Event Horizon and KineticWE detected/reported where applicable
- **Linux distributions:** broad support; installer/`--doctor` detect distro/family
- **macOS:** cross-platform paths are implemented (cocoa session detection, `.app` bundle search, `open` fallback, Terminal.app fallback, `~/Library` pruned from file search, `~/.config` state) but this release has not been tested on Mac hardware. The Homebrew formula was only style/audit-checked on Linuxbrew.

> Requires a graphical session (Wayland or X11 on Linux, Aqua on macOS). Keybinding setup is user-managed and environment-specific. Layer-shell integration is optional and a no-op outside KDE Wayland.

## Search behavior
- Bare text queries are sent to SearXNG (default instance: `search.jeremyh.xyz`, configurable via `MAID_RUNNER_SEARX`)
- Results/URLs open in your default browser
- Maid Runner itself does not embed browsing; network use is for search queries as configured

## NixOS (flakes & Home Manager)
```nix
inputs.maid-runner.url = "github:Maidware-Project/Maid-Runner";
imports = [ inputs.maid-runner.homeManagerModules.default ];
programs.maid-runner.enable = true;
```

Try without installing:
```sh
nix run github:Maidware-Project/Maid-Runner
```

## Uninstall
```sh
# script installer
bash install.sh --uninstall

# Homebrew
brew uninstall maid-runner
```
Maid Scroll state in `~/.config/maid-scroll/` is left in place.

## Notes
- After major system/library upgrades during a running session, logging out/in can help avoid mixed-runtime desktop issues (Qt/PipeWire/GL stack swaps).
- Documentation (in-repo): [`docs/wiki/`](docs/wiki/Home.md)

## License
GPL-3.0-or-later. See [`LICENSE`](LICENSE). Part of the [Maidware Project](https://maidware-project.github.io/).
