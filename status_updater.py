#!/usr/bin/env python3
"""Claude Code Traffic Light — Status Updater & Lifecycle Manager"""
import json, os, sys, subprocess
from datetime import datetime
from pathlib import Path

SCRIPT_DIR  = Path(__file__).resolve().parent
STATUS_FILE = Path.home() / ".claude" / "traffic_light_status.json"
PID_FILE    = Path.home() / ".claude" / "traffic_light.pid"
DEBUG_LOG   = Path.home() / ".claude" / "traffic_light_debug.log"
GUI_SCRIPT  = SCRIPT_DIR / "traffic_light.py"
PYTHON_EXE  = os.environ.get("TRAFFIC_LIGHT_PYTHON", sys.executable.replace("python.exe", "pythonw.exe"))

def debug(msg):
    DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(DEBUG_LOG, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}\n")

def write_status(color, message=""):
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(json.dumps({"color":color,"message":message,"timestamp":datetime.now().strftime("%H:%M:%S")},ensure_ascii=False), encoding="utf-8")
    debug(f"-> {color} | {message}")

def gui_start():
    if PID_FILE.exists():
        try:
            raw = PID_FILE.read_text().strip()
            old_pid = int(raw.split(":")[0])
            try:
                os.kill(old_pid, 0)
                debug(f"GUI already running PID={old_pid}")
                write_status("green", "running")
                return
            except OSError:
                PID_FILE.unlink()
        except: pass
    try:
        cf = subprocess.DETACHED_PROCESS | 0x08000000 if sys.platform == "win32" else 0
        proc = subprocess.Popen([PYTHON_EXE, str(GUI_SCRIPT)], creationflags=cf, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        PID_FILE.write_text(f"{proc.pid}:{datetime.now().timestamp()}")
        debug(f"GUI started PID={proc.pid}")
    except Exception as e:
        debug(f"Start err: {e}")
    write_status("green", "running")

def gui_stop():
    write_status("off", "disconnected")
    if not PID_FILE.exists():
        return
    try:
        raw = PID_FILE.read_text().strip()
        parts = raw.split(":")
        pid = int(parts[0])
        if len(parts) >= 2:
            age = datetime.now().timestamp() - float(parts[1])
            if age < 5:
                debug(f"SKIP kill: GUI {age:.1f}s old")
                return
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
        else:
            os.kill(pid, 9)
        debug(f"GUI killed PID={pid}")
    except Exception as e:
        debug(f"Kill err: {e}")
    try: PID_FILE.unlink()
    except: pass

def main():
    args = sys.argv[1:]
    debug(f"ARGS={args}")
    if not args:
        write_status("green", "running")
    elif args[0] == "start":
        gui_start()
    elif args[0] == "stop":
        gui_stop()
    elif args[0] in ("green","yellow","red","off"):
        write_status(args[0], " ".join(args[1:]) if len(args)>1 else args[0])

if __name__ == "__main__":
    main()