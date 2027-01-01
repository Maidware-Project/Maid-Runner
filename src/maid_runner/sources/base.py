"""Shared bits: XDG dirs, terminal launching."""

import os
import shlex
import shutil
import subprocess
import sys


def is_macos():
    return sys.platform == "darwin"

# How each terminal takes a trailing command; unknown names get -e.
RUN_FLAGS = {
    "konsole": ["-e"], "alacritty": ["-e"], "kitty": ["-e"],
    "qterminal": ["-e"], "tilix": ["-e"], "xterm": ["-e"],
    "ghostty": ["-e"], "wezterm": ["start", "--"],
    "gnome-terminal": ["--"], "xfce4-terminal": ["-x"],
    "xfce-terminal": ["-x"], "foot": [], "blackbox-terminal": [],
    "console": [],
}

# Last resort, neutral order. Only reached when the desktop will not say.
FALLBACK_TERMINALS = ("alacritty", "foot", "ghostty", "kitty", "konsole",
                      "qterminal", "tilix", "wezterm", "xfce4-terminal",
                      "gnome-terminal", "xterm")


def app_dirs():
    """XDG application dirs, user first (flatpak exports included)."""
    dirs = []
    home = os.path.expanduser("~")
    xdg_data = os.environ.get("XDG_DATA_HOME", os.path.join(home, ".local/share"))
    dirs.append(os.path.join(xdg_data, "applications"))
    dirs.append(os.path.join(xdg_data, "flatpak/exports/share/applications"))
    for base in os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":"):
        if base:
            dirs.append(os.path.join(base, "applications"))
    seen, out = set(), []
    for d in dirs:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def _terminal_argv(cmd):
    """argv prefix: the terminal command plus how it takes a command."""
    try:
        tokens = shlex.split(cmd)
    except ValueError:
        tokens = (cmd or "").split()
    if not tokens or not shutil.which(tokens[0]):
        return None
    return tokens + RUN_FLAGS.get(os.path.basename(tokens[0]), ["-e"])


def _kde_terminal():
    """Plasma records the default terminal in kdeglobals."""
    kr = shutil.which("kreadconfig6") or shutil.which("kreadconfig5")
    if not kr:
        return None
    try:
        out = subprocess.run(
            [kr, "--file", "kdeglobals", "--group", "General",
             "--key", "TerminalApplication"],
            capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return _terminal_argv(out.stdout.strip())


def _gnome_terminal():
    """GNOME records it in its default-applications settings."""
    gs = shutil.which("gsettings")
    if not gs:
        return None

    def get(key):
        try:
            out = subprocess.run([gs, "get",
                                  "org.gnome.desktop.default-applications.terminal",
                                  key], capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.SubprocessError):
            return ""
        return out.stdout.strip().strip("'\"")

    argv = _terminal_argv(get("exec"))
    if argv is None:
        return None
    arg = get("exec-arg")
    return argv + ([arg] if arg and arg != "-e" else [])


def pick_terminal():
    """argv prefix that runs a command in this machine's default
    terminal. Nothing here assumes a setup: ask the freedesktop helper,
    then $TERMINAL, then the desktop (kdeglobals, gnome settings), and
    only then fall back to known names."""
    if shutil.which("xdg-terminal-exec"):
        return ["xdg-terminal-exec"]
    term = os.environ.get("TERMINAL", "").strip()
    if term:
        argv = _terminal_argv(term)
        if argv:
            return argv
    for probe in (_kde_terminal, _gnome_terminal):
        argv = probe()
        if argv:
            return argv
    for name in FALLBACK_TERMINALS:
        if shutil.which(name):
            return [name] + RUN_FLAGS.get(name, ["-e"])
    return None


def user_shell():
    """The shell the person actually uses, not the terminal's default: $SHELL when it is set and really exists,
    else the passwd entry, then bash, then /bin/sh. None when nothing on this machine qualifies, so callers
    keep their old behaviour instead of wrapping a command in a shell that is not there."""
    cands = []
    env_shell = os.environ.get("SHELL", "").strip()
    if env_shell:
        cands.append(env_shell)
    try:
        import pwd

        cands.append(pwd.getpwuid(os.getuid()).pw_shell)
    except (ImportError, KeyError, OSError):
        pass
    cands += ["/bin/bash", "/bin/sh"]
    for shell in cands:
        if shell and os.path.isfile(shell) and os.access(shell, os.X_OK):
            return shell
    return None


def _session_env():
    """Environment for launched apps: preserve session vars important for Wayland/X11/portals."""
    env = os.environ.copy()
    # Ensure critical session variables are present for child processes
    for var in ("XDG_RUNTIME_DIR", "WAYLAND_DISPLAY", "DISPLAY",
                "XDG_SESSION_TYPE", "XDG_CURRENT_DESKTOP", "XDG_SESSION_DESKTOP",
                "DBUS_SESSION_BUS_ADDRESS", "PATH", "HOME", "SHELL"):
        val = os.environ.get(var)
        if val and var not in env:
            env[var] = val
    return env


def _macos_terminal_command(argv, hold=False):
    """Command string for Terminal.app; bare argv opens the user's shell."""
    shell = user_shell()
    if argv:
        cmd = " ".join(shlex.quote(a) for a in argv)
        if hold:
            cmd = cmd + '; printf "\\nPress Enter to close..."; read -r _'
        return cmd
    if shell:
        return "exec " + shlex.quote(shell)
    return ""


def _launch_macos_terminal(argv, hold=False):
    cmd = _macos_terminal_command(argv, hold)
    osa = ["osascript",
           "-e", "on run argv",
           "-e", 'tell application "Terminal"',
           "-e", "activate",
           "-e", "do script (item 1 of argv)",
           "-e", "end tell",
           "-e", "end run",
           cmd]
    try:
        subprocess.Popen(osa, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env=_session_env())
        return True
    except (OSError, ValueError):
        return False


def launch(argv, terminal=False, hold=False):
    """Run detached. terminal=True wraps in the user's terminal: commands run under /bin/sh for POSIX-safe
    quoting, while a bare terminal opens the user's own shell ($SHELL or passwd). hold=True keeps the
    terminal open after a command finishes so its output can be read. On macOS without a terminal CLI,
    Terminal.app is driven through osascript."""
    if isinstance(argv, str):
        argv = shlex.split(argv)
    if terminal:
        term = pick_terminal()
        if term is None:
            if is_macos():
                return _launch_macos_terminal(argv, hold)
            return False
        shell = user_shell()
        if shell and argv:
            cmd = " ".join(shlex.quote(a) for a in argv)
            if hold:
                cmd = cmd + '; printf "\\nPress Enter to close..."; read -r _'
            # Use /bin/sh for POSIX-safe quoting; user's shell is kept for interactive terminals.
            argv = term + ["/bin/sh", "-c", cmd]
        elif shell:
            argv = term + [shell]
        else:
            argv = term + list(argv)
    try:
        subprocess.Popen(argv, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env=_session_env())
        return True
    except (OSError, ValueError):
        return False


def _external_opener():
    return "open" if is_macos() else "xdg-open"


def open_external(target):
    """Open a URL or a local file with the user's default handler.

    QDesktopServices routes through the desktop portal; when that is
    missing the freedesktop xdg-open (or macOS open) still is not. Returns
    True when a handler was handed the target.
    """
    from PyQt6.QtCore import QUrl
    from PyQt6.QtGui import QDesktopServices
    is_file = os.path.exists(target)
    url = QUrl.fromLocalFile(target) if is_file else QUrl(target)
    if QDesktopServices.openUrl(url):
        return True
    return launch([_external_opener(),
                   os.path.abspath(target) if is_file else target])
