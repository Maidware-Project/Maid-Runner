# changelog

## Maid Runner v1.1.12

- **KDE app launch:** on KDE/Plasma (and SonicDE), desktop entries launch through `kioclient` first so apps follow KDE's application launcher/service handling (the same path Kickoff/Dolphin use); `gio`/`gtk-launch` remain fallbacks.

## Maid Runner v1.1.11

- **Cross-platform:** `bin/maid-runner` now starts on macOS without `DISPLAY`/`WAYLAND_DISPLAY`, probes `../libexec/maid-runner` and honours `MAID_RUNNER_LIB` so Homebrew-style wrappers find the package outside `~/.local`; `bin/maid-scroll` uses the same package discovery and Python picker. `install.sh` skips `.desktop` entries on macOS; Linux behavior is unchanged.
- **macOS:** search `.app` bundles in `/Applications`, `~/Applications`, `/System/Applications` and launch them with `open`; fall back to `open` for URLs/files and to Terminal.app via `osascript` for terminal commands; skip `~/Library` during file search. Config and state stay in `~/.config/maid-runner` and `~/.config/maid-scroll` on macOS for compatibility with `maid-scroll` and `install.sh`.
- **Homebrew:** add a Homebrew formula for Linux and macOS in the `Maidware-Project/homebrew-tap` tap (source recipe in `packaging/homebrew/maid-runner.rb`) installing the app, `maid-runner`, `maid-scroll`, `maid-suite-update`, themes and Linux desktop entries, depending on Homebrew `python@3.15` and `pyqt`. README documents Homebrew install and macOS shortcut setup. macOS support is implemented and covered by cross-platform unit tests, but not verified on Mac hardware; the formula was style/audit-checked on Linuxbrew only.
- **Python:** `bin/maid-runner` now probes candidate interpreters (`MAID_RUNNER_PYTHON`, then `python3` on `PATH`, then `/usr/bin/python3`) and uses the first one that can import PyQt6, instead of failing when another Python earlier in `PATH` shadows the system PyQt6 install.
- **OmniOS/OmniPM:** `packaging/packages.sh` now emits `maid-runner-<version>.omni` for OmniPM, with a source recipe in `packaging/omnios/maid-runner.recipe` (Python 3 + PyQt6 at runtime).

## Maid Runner v1.1.10

- **Wayland/Nix:** the package ships the Qt Wayland platform plugin and LayerShellQt, and points `MAID_RUNNER_LAYER_SHELL` at the store library so KWin keeps the launcher out of the taskbar and alt-tab. Systems without layer-shell still fall back to a plain toplevel.
- **Release:** rolls up the v1.1.9 packaging/doc fixes plus the 1.1.10 Wayland packaging fix; tests 23/23 and `nix flake check` pass.

## Maid Runner v1.1.9

- **Packaging:** the Gentoo ebuild builds from the GitHub tag with the correct source directory and declares PyQt6. The `.deb`, `.rpm` and Arch metadata now reports GPL-3.0-or-later.
- **Nix:** the package ships the Qt Wayland platform plugin and layer-shell-qt, so the launcher runs native on Wayland and KWin keeps it out of the taskbar and alt-tab.
- **Docs:** the terminal launch docstring and the installer comment now match the `/bin/sh` wrapping and the PyQt6 requirement.
- **Tests:** expectations match the `/bin/sh -c` command wrapping from 1.1.8.

## Maid Runner v1.1.8

- **Fix:** avoid deleting reused fade opacity effect (prevents close/fade crash).
- **Hardening:** use POSIX-safe `/bin/sh -c` for terminal command wrapping and a user-owned 0700 fallback socket directory.

## Maid Runner v1.1.7

- **Search:** batch list rebuilds during refresh and remove redundant clear to reduce fast typing flicker.
- **Animation:** keep a minimum visible fade when animation factor is small.
- **Desktop:** recognize SonicDE (`XDG_CURRENT_DESKTOP=SonicDE:KDE`) for app filtering and session diagnostics.

## Maid Runner v1.1.6

- **UI:** elide long titles/subtitles instead of wrapping result rows.

## Maid Runner v1.1.5

- **Performance:** skip file/app indexing and source initialization in `--dmenu` mode for faster, lighter startup.
- **Nix:** add `shell.nix`, `devShells`, and `formatter` outputs; update `flake.lock` and package metadata for better native Nix/NixOS development and usage.

## Maid Runner v1.1.2 (this release)

- **Run:** keep terminal-run commands open after they finish so output from quick commands (e.g. `fastfetch`) stays visible.
- **Custom commands:** load user-defined commands from `$XDG_CONFIG_HOME/maid-runner/commands.json` (or `~/.config/maid-runner/commands.json`) and show them in the new Commands source.

## Maid Runner v1.1.1

- Installers: fetch package/updates from the latest GitHub release (fallback to main if unavailable).

## Maid Runner v1.1.0

- **NixOS (flakes + home-manager), easy setup:** `flake.nix` with packages/app, `homeManagerModules.default`/`nixosModules.default`, and `programs.maid-runner.enable`. track `main` and rebuild with `--refresh` to auto-update on every rebuild/switch.
- Maid actions labeled **Maid Suite** (replaces archived AU/Helper naming), shown only for installed capabilities (independence preserved).

## Maid Runner v1.0

added:
- the launcher, stable: type once, every source answers at the same
  time - all applications, the maid suite, files, run, calculator, web.
- with the box empty, tab walks tabs that mirror the app menu (all
  applications, then the menu's groups).
- caps lock cycles the six Maid Scroll palettes; the same colors ship
  as drun themes for the fallback path.
- the terminal opens the shell the person actually uses ($SHELL, then
  the passwd entry, then bash/sh).
- plain qt app: native wayland, X11 for the fallback path; no taskbar
  icon, no accounts, no telemetry. installed files only - no systemd
  units, and it works the same on any distro.
