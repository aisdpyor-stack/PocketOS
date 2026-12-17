"""PocketOS device probes. Python 3.10+, Android platform-tools, no Python dependencies."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / "platform-tools" / ("adb.exe" if os.name == "nt" else "adb")
ADB = str(LOCAL) if LOCAL.is_file() else shutil.which("adb")
EVIDENCE = ROOT.parent / "deepseek-work" / "evidence" / "pocket"
GAMES = re.compile(r"daijishou|tungsten.fcl|j2meloader|retroarch|joiplay|eden_emulator|minecraft|ppsspp|dolphin", re.I)
ERROR = re.compile(r"fatal exception|fatal signal|ANR in |crash|vulkan.*error|SDL_GetNumProperties|OutOfMemoryError", re.I)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def adb(*args, binary=False):
    require(ADB, "Install platform-tools beside the checkout or add adb to PATH")
    result = subprocess.run([ADB, *args], capture_output=True, timeout=20)
    require(result.returncode == 0, "ADB command failed. Check connection and authorization")
    return result.stdout if binary else result.stdout.decode("utf-8", "replace").strip()


def connect():
    rows = [line.split() for line in adb("devices").splitlines()[1:] if line.strip()]
    require(len(rows) == 1 and rows[0][1:2] == ["device"], "Expected exactly one authorized device")
    serial = rows[0][0]

    def run(*args, **kw):
        return adb("-s", serial, *args, **kw)

    require(run("shell", "getprop ro.product.model") == "V2309A", "Expected vivo X100 V2309A")
    return run


def focus(run):
    window = run("shell", "dumpsys window windows")
    hit = re.search(r"mCurrentFocus=.*?\s([\w.]+)/([^\s}]+)", window)
    require(hit, "No focused activity")
    return hit.group(1), hit.group(2)


def guard(run, package):
    state = focus(run)
    require(state[0] == package, "Foreground mismatch")
    return state


def ui(run, package):
    state = guard(run, package)
    raw = run("exec-out", "uiautomator", "dump", "/dev/tty")
    require("<hierarchy" in raw and "</hierarchy>" in raw, "Missing UI tree")
    tree = ET.fromstring(raw[raw.index("<hierarchy"):raw.index("</hierarchy>")+12])
    require(guard(run, package) == state, "Activity changed")
    return [n.attrib for n in tree.iter("node") if n.get("package") == package
            and n.get("password") != "true" and n.get("visible-to-user") != "false"]


def target(nodes, label):
    hits = [n for n in nodes if label in [n.get(k) for k in ("text", "content-desc", "resource-id")]]
    require(len(hits) == 1, "Expected one exact match, got " + str(len(hits)))
    return hits[0]


def tap(run, package, label):
    require(package in {"com.magneticchen.daijishou", "com.tungsten.fcl", "ru.playsoftware.j2meloader", "com.retroarch", "com.retroarch.aarch64", "org.ppsspp.ppsspp"},
            "Tap limited to supported gaming apps")
    state = guard(run, package)
    node = target(ui(run, package), label)
    require(node.get("enabled") == node.get("clickable") == "true", "Not an enabled button")
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", node["bounds"])
    require(match, "Invalid bounds")
    x, y, r, b = map(int, match.groups())
    require(x < r and y < b, "Empty bounds")
    require(target(ui(run, package), label) == node and guard(run, package) == state, "Unstable target")
    run("shell", f"input tap {(x+r)//2} {(y+b)//2}")
    return {"sent": True, "verify_result": True}


def save(data, suffix):
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    path = EVIDENCE / f"{time.time_ns()}.{suffix}"
    path.write_bytes(data)
    return str(path)


def logs(run, package):
    pid = run("shell", "pidof " + package + " || true").split()
    require(pid and pid[0].isdigit(), "App not running. Check logs after restarting")
    return run("shell", f"logcat -d -t 400 --pid={pid[0]}").splitlines()


def probe(a):
    if a.command == "doctor":
        return {"python": sys.version.split()[0], "adb": adb("version").splitlines()[0],
                "connected": sum(x.endswith("\tdevice") for x in adb("devices").splitlines())}
    run = connect()
    cmd, pkg = a.command, a.package
    if cmd == "status":
        return {"focus": focus(run), "home": run("shell", "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME").splitlines()[-1],
                "auto": run("shell", "settings get system accelerometer_rotation"),
                "rotation": run("shell", "settings get system user_rotation"),
                "listener": bool(run("shell", "pidof pocketos.rotation || true")),
                "automation": bool(run("shell", "pidof com.jens.automation2 || true")),
                "joysnap_bound": "joysnap" in run("shell", "dumpsys accessibility | grep 'Bound services:' || true").lower()}
    if cmd in ("apps", "games"):
        rows = run("shell", "pm list packages -3 --show-versioncode").splitlines()
        selected = [x for x in rows if (pkg in x if pkg else GAMES.search(x) or
                    (cmd == "apps" and re.search("automation2|joysnap|lawnchair", x, re.I)))]
        return {"total_third_party": len(rows), "matches": len(selected), "items": selected[:25]}
    if cmd == "tap":
        return tap(run, pkg, a.label)
    if cmd in ("ui", "find"):
        nodes = ui(run, pkg)
        items = [target(nodes, a.label)] if cmd == "find" else nodes
        return {"count": len(items), "items": [{k: n[k][:96] for k in ("text", "content-desc", "resource-id", "bounds", "clickable") if n.get(k)}
                for n in items if any(n.get(k) for k in ("text", "content-desc", "resource-id"))][:20]}
    if cmd == "screenshot":
        state = guard(run, pkg)
        png = run("exec-out", "screencap", "-p", binary=True)
        require(png.startswith(b"\x89PNG\r\n\x1a\n") and guard(run, pkg) == state, "Invalid capture or focus changed")
        path = save(png, "png")
        if a.preview:
            require(os.name == "nt", "Preview needs Windows")
            subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
                            "Add-Type -AssemblyName System.Drawing; $im=[Drawing.Image]::FromFile($env:POCKET_CAPTURE); "
                            "$s=[Math]::Min(1,800/[Math]::Max($im.Width,$im.Height)); "
                            "$b=[Drawing.Bitmap]::new($im,[int]($im.Width*$s),[int]($im.Height*$s)); "
                            "$b.Save($env:POCKET_CAPTURE+'.small.png',[Drawing.Imaging.ImageFormat]::Png); "
                            "$im.Dispose(); $b.Dispose()"], env=dict(os.environ, POCKET_CAPTURE=path), timeout=15)
            require(Path(path + ".small.png").is_file(), "Preview failed")
        return {"local": path, "preview": path + ".small.png" if a.preview else None}
    if cmd == "logs":
        lines = logs(run, pkg)
        hits = [x for x in lines if (a.match.lower() in x.lower() if a.match else ERROR.search(x))]
        return {"count": len(hits), "tail": [x[:160] for x in hits[-6:]],
                "local": save("\n".join(lines).encode(), "log")}
    start = time.monotonic()
    samples = 0
    previous = set(logs(run, pkg))
    while True:
        guard(run, pkg)
        current = logs(run, pkg)
        samples += 1
        errors = [x for x in current if x not in previous and ERROR.search(x)]
        if errors:
            raise ValueError("New error. Local evidence " + save("\n".join(current).encode(), "log"))
        previous = set(current)
        elapsed = time.monotonic() - start
        if elapsed >= a.seconds:
            return {"seconds": round(elapsed, 1), "samples": samples, "new_errors": 0}
        time.sleep(min(3, a.seconds - elapsed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices="doctor status apps games ui find tap screenshot logs monitor".split())
    parser.add_argument("--package", help="Expected Android package, mandatory for app-specific operations")
    parser.add_argument("--label", help="Exact text, content description or resource ID")
    parser.add_argument("--match", help="Literal log filter")
    parser.add_argument("--preview", action="store_true", help="Also save a Windows thumbnail")
    parser.add_argument("--seconds", type=int, default=30)
    a = parser.parse_args()
    if a.package or a.command not in ("doctor", "status", "apps", "games"):
        require(re.fullmatch(r"[A-Za-z][\w]*(?:\.[A-Za-z][\w]*)+", a.package or "", re.ASCII), "Invalid or missing --package")
    require(a.command not in ("find", "tap") or a.label, "Missing --label")
    require(1 <= a.seconds <= 1800, "Use 1 to 1800 seconds")
    print(json.dumps(probe(a), ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ET.ParseError, IndexError, KeyError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc) if isinstance(exc, ValueError) else type(exc).__name__)
