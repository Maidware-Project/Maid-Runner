r"""Applications source: the KDE menu program list, from XDG dirs.

Reads .desktop files directly (same data the menu shows): honors
NoDisplay/Hidden, OnlyShowIn/NotShowIn for KDE, TryExec, strips Exec
field codes, and decodes spec string escapes, so a name shipped as
"Brave\s" shows as "Brave" like the KDE menu does. TAB lands here
first.
"""

import configparser
import os
import plistlib
import re
import shlex
import shutil

from .base import app_dirs, is_macos, launch, pick_terminal

# Desktop spec string escapes. Anything else after a backslash stays
# literal, the way the other implementations treat it.
_ESCAPES = {"s": " ", "n": "\n", "t": "\t", "r": "\r", "\\": "\\"}

# The app-manager tabs and the freedesktop categories that feed them,
# matching the Plasma menu's top level (plasma-applications.menu), in
# its order. An app lands in a tab when its Categories= names any of
# the tab's tokens, so an app can honestly sit in more than one.
CATEGORY_TOKENS = (
    ("Internet", ("Network",)),
    ("Games", ("Game",)),
    ("Multimedia", ("AudioVideo",)),
    ("Graphics", ("Graphics",)),
    ("Office", ("Office",)),
    ("Utilities", ("Utility", "TextEditor", "Accessibility")),
    ("Development", ("Development", "Translation", "WebDevelopment")),
    ("System", ("System", "Settings")),
    ("Help", ("Documentation",)),
)


def categories_present(apps):
    """Tab names that have at least one app on this machine, in order."""
    out = []
    for name, _tokens in CATEGORY_TOKENS:
        if any(name in app["buckets"] for app in apps):
            out.append(name)
    return out


def _unescape(value):
    out, i = [], 0
    while i < len(value):
        c = value[i]
        if c == "\\" and i + 1 < len(value) and value[i + 1] in _ESCAPES:
            out.append(_ESCAPES[value[i + 1]])
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def _parse_desktop(path):
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            cp.read_file(f)
    except OSError:
        return None
    if "Desktop Entry" not in cp:
        return None
    e = cp["Desktop Entry"]
    if e.get("NoDisplay", "false").lower() == "true":
        return None
    if e.get("Hidden", "false").lower() == "true":
        return None
    desktop_envs = {"KDE", "SonicDE"}
    only = e.get("OnlyShowIn", "")
    if only and not (desktop_envs & {s.strip() for s in only.split(";")}):
        return None
    notshow = e.get("NotShowIn", "")
    if desktop_envs & {s.strip() for s in notshow.split(";")}:
        return None
    if e.get("Type", "Application") != "Application":
        return None
    name = _unescape(e.get("Name") or "").strip()
    exec_line = (e.get("Exec") or "").strip()
    if not name or not exec_line:
        return None
    if e.get("TryExec"):
        import shutil
        if shutil.which(e["TryExec"].strip()) is None:
            return None
    tokens = {t.strip() for t in (e.get("Categories") or "").split(";") if t.strip()}
    desktop_file = os.path.abspath(path)
    desktop_id = os.path.splitext(os.path.basename(path))[0]
    return {
        "name": name,
        "generic": _unescape(e.get("GenericName") or "").strip(),
        "comment": _unescape(e.get("Comment") or "").strip(),
        "keywords": _unescape(e.get("Keywords") or "").strip(),
        "icon": _unescape(e.get("Icon") or "").strip(),
        "exec": exec_line,
        "terminal": e.get("Terminal", "false").lower() == "true",
        "desktop_file": desktop_file,
        "desktop_id": desktop_id,
        "buckets": frozenset(name for name, cats in CATEGORY_TOKENS
                             if tokens & set(cats)),
    }


def _clean_exec(exec_line):
    # strip freedesktop field codes (%f %F %u %U %i %c %k %d %D %n %N %v %m)
    return re.sub(r"\s*%[fFuUickdDnNvm]", "", exec_line).strip()


def _is_kde():
    de = " ".join([
        os.environ.get("XDG_CURRENT_DESKTOP", ""),
        os.environ.get("XDG_SESSION_DESKTOP", ""),
        os.environ.get("DESKTOP_SESSION", ""),
    ]).lower()
    return "kde" in de or "plasma" in de or "sonicde" in de


def mac_app_dirs():
    """macOS application folders; .app bundles replace .desktop entries."""
    home = os.path.expanduser("~")
    dirs = [os.path.join(home, "Applications"), "/Applications",
            "/System/Applications", "/System/Applications/Utilities",
            "/Applications/Utilities"]
    seen, out = set(), []
    for d in dirs:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


def _parse_app_bundle(path):
    app_path = os.path.abspath(path.rstrip("/"))
    bundle = os.path.splitext(os.path.basename(app_path))[0]
    name = bundle
    executable = bundle
    info_path = os.path.join(app_path, "Contents", "Info.plist")
    try:
        with open(info_path, "rb") as f:
            info = plistlib.load(f)
    except (OSError, ValueError, plistlib.InvalidFileException, TypeError):
        info = {}
    if isinstance(info, dict):
        name = str(info.get("CFBundleDisplayName")
                   or info.get("CFBundleName") or bundle).strip() or bundle
        executable = str(info.get("CFBundleExecutable")
                         or bundle).strip() or bundle
    exec_path = os.path.join(app_path, "Contents", "MacOS", executable)
    if not (os.path.isfile(exec_path) and os.access(exec_path, os.X_OK)):
        return None
    return {
        "name": name,
        "generic": "",
        "comment": "",
        "keywords": "",
        "icon": "",
        "exec": shlex.quote(exec_path),
        "terminal": False,
        "desktop_file": "",
        "desktop_id": "",
        "mac_app": app_path,
        "buckets": frozenset(),
    }


def _load_mac_apps(dirs):
    seen, apps = set(), []
    for d in dirs:
        try:
            names = sorted(os.listdir(d))
        except OSError:
            continue
        for n in names:
            if not n.endswith(".app"):
                continue
            key = n.lower()
            if key in seen:
                continue
            seen.add(key)
            path = os.path.join(d, n)
            if not os.path.isdir(path):
                continue
            app = _parse_app_bundle(path)
            if app:
                apps.append(app)
    return apps


def _launch_desktop_entry(app):
    """Launch an app via its desktop entry like an application menu would."""
    desktop_id = app.get("desktop_id") or ""
    desktop_file = app.get("desktop_file") or ""

    # macOS bundles go through LaunchServices so activation and env match
    # Finder/Dock launches.
    if app.get("mac_app") and shutil.which("open"):
        if launch(["open", app["mac_app"]]):
            return True

    # Prefer desktop-entry launchers so DBus activation, env, StartupWMClass,
    # terminal handling, etc. match the system app launcher behavior.
    # On KDE, use kioclient first so launches go through KDE's application
    # launcher/service stack the same way Kickoff/Dolphin do.
    kde = _is_kde()
    if kde and desktop_file:
        for cmd in ("kioclient6", "kioclient5", "kioclient"):
            if shutil.which(cmd) and launch([cmd, "exec", desktop_file]):
                return True

    # gio launch takes a .desktop file path (a bare desktop id is treated as
    # a relative path and fails), so use the full path here. gtk-launch takes
    # the desktop id instead.
    if desktop_file and shutil.which("gio"):
        if launch(["gio", "launch", desktop_file]):
            return True
    if desktop_id and shutil.which("gtk-launch"):
        if launch(["gtk-launch", desktop_id]):
            return True
    if desktop_file:
        for cmd in ("kioclient6", "kioclient5", "kioclient"):
            if shutil.which(cmd) and launch([cmd, "exec", desktop_file]):
                return True

    # Fallback: parse Exec (may not preserve all launcher/wrapper semantics).
    argv = shlex.split(_clean_exec(app.get("exec") or ""))
    if not argv:
        return False
    if app.get("terminal"):
        term = pick_terminal()
        if term is None:
            return False
        argv = term + argv
    return launch(argv)


def _rank(query, app):
    q = query.lower()
    blobs = [(app["name"], 0), (app["generic"], 1), (app["keywords"], 2)]
    best = None
    for text, base in blobs:
        t = text.lower()
        if not t or q not in t:
            continue
        if t.startswith(q):
            rank = base * 10 + 0
        elif any(w.startswith(q) for w in t.replace(";", " ").split()):
            rank = base * 10 + 1
        else:
            rank = base * 10 + 2
        if best is None or rank < best:
            best = rank
    if best is not None:
        return best
    # fuzzy fallback: query chars appear in order
    t = (app["name"] + " " + app["generic"] + " " + app["keywords"]).lower()
    pos = 0
    for c in q:
        pos = t.find(c, pos)
        if pos < 0:
            return None
        pos += 1
    return 40 + len(t)


def load_apps(dirs=None, mac_dirs=None):
    seen, apps = set(), []
    for d in dirs if dirs is not None else app_dirs():
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if not n.endswith(".desktop"):
                continue
            key = n.lower()
            if key in seen:
                continue
            seen.add(key)
            app = _parse_desktop(os.path.join(d, n))
            if app:
                apps.append(app)
    if mac_dirs is not None:
        md = mac_dirs
    elif dirs is None and is_macos():
        md = mac_app_dirs()
    else:
        md = []
    if md:
        names = {a["name"].lower() for a in apps}
        for app in _load_mac_apps(md):
            if app["name"].lower() in names:
                continue
            names.add(app["name"].lower())
            apps.append(app)
    return apps


class AppsSource:
    name = "Applications"
    show_subtitles = False

    def __init__(self, apps=None, category=None, dirs=None):
        self._apps = load_apps(dirs) if apps is None else apps
        self._category = category
        if category:
            self.name = category

    def _pool(self):
        if not self._category:
            return self._apps
        return [a for a in self._apps if self._category in a["buckets"]]

    def items(self, query):
        q = (query or "").strip()
        if not q:
            return [(a["name"], a["generic"] or a["comment"], a["icon"], a)
                    for a in sorted(self._pool(), key=lambda a: a["name"].lower())]
        scored = []
        for a in self._pool():
            r = _rank(q, a)
            if r is not None:
                scored.append((r, a["name"].lower(), a))
        scored.sort(key=lambda t: (t[0], t[1]))
        return [(a["name"], a["generic"] or a["comment"], a["icon"], a) for _, _, a in scored]

    def activate(self, app):
        return _launch_desktop_entry(app)
