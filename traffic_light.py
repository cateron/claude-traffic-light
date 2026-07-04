#!/usr/bin/env python3
"""Claude Code Traffic Light — Interactive Authorization Widget"""
import json, sys, subprocess
from pathlib import Path
from datetime import datetime

STATUS_FILE = Path.home() / ".claude" / "traffic_light_status.json"

def read_status():
    try:
        if STATUS_FILE.exists():
            return json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    except: pass
    return {"color": "off", "message": "idle"}

def _send_key(text):
    """Focus VS Code and send keystroke (works around Windows focus-stealing prevention)."""
    ps = fr'''
Add-Type -AssemblyName System.Windows.Forms
$sig = @'
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
[DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idA, uint idB, bool fAttach);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
'@
Add-Type -MemberDefinition $sig -Name W -Namespace N

$vs = Get-Process code -ErrorAction SilentlyContinue |
    Where-Object {{ $_.MainWindowTitle -match "Visual Studio Code" }} |
    Select-Object -First 1

if ($vs -and $vs.MainWindowHandle) {{
    $fg = [N.W]::GetForegroundWindow()
    $tid1 = 0; [N.W]::GetWindowThreadProcessId($fg, [ref]$tid1) | Out-Null
    $tid2 = 0; [N.W]::GetWindowThreadProcessId($vs.MainWindowHandle, [ref]$tid2) | Out-Null
    [N.W]::AttachThreadInput($tid2, $tid1, $true)
    [N.W]::ShowWindow($vs.MainWindowHandle, 9)
    [N.W]::SetForegroundWindow($vs.MainWindowHandle)
    [N.W]::AttachThreadInput($tid2, $tid1, $false)
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait("{text}~")
}}
'''
    subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])

def send_yes():
    _send_key("yes")

def send_no():
    _send_key("no")

def build_app():
    import tkinter as tk
    root = tk.Tk()
    root.title("Claude")
    root.resizable(False, False)

    W, H = 140, 350
    sw = root.winfo_screenwidth()
    root.geometry(f"{W}x{H}+{sw-W-30}+60")
    root.attributes("-topmost", True)
    root.configure(bg="#1a1a1a")

    body = tk.Frame(root, bg="#2d2d2d", relief="ridge", bd=2)
    body.pack(pady=8, padx=10, fill="both", expand=True)

    tk.Label(body, text="CLAUDE", fg="#888", bg="#2d2d2d",
             font=("Microsoft YaHei", 8, "bold")).pack(pady=(6, 2))

    D = 55
    # Red
    rc = tk.Canvas(body, width=D, height=D, bg="#2d2d2d", highlightthickness=0)
    rc.pack(pady=2)
    rl = rc.create_oval(4, 4, D-4, D-4, fill="#4a1111", outline="#555", width=2)

    # Yellow
    yc = tk.Canvas(body, width=D, height=D, bg="#2d2d2d", highlightthickness=0)
    yc.pack(pady=2)
    yl = yc.create_oval(4, 4, D-4, D-4, fill="#4a3e11", outline="#555", width=2)

    # Green
    gc = tk.Canvas(body, width=D, height=D, bg="#2d2d2d", highlightthickness=0)
    gc.pack(pady=2)
    gl = gc.create_oval(4, 4, D-4, D-4, fill="#114a11", outline="#555", width=2)

    # Status
    sl = tk.Label(body, text="idle", fg="#aaa", bg="#2d2d2d",
                  font=("Microsoft YaHei", 10, "bold"))
    sl.pack(pady=(2, 1))

    # Buttons frame
    bf = tk.Frame(body, bg="#2d2d2d")
    yes = tk.Button(bf, text="YES", font=("Microsoft YaHei", 10, "bold"),
                    fg="#fff", bg="#00aa44", width=5, height=1, cursor="hand2",
                    command=send_yes)
    no  = tk.Button(bf, text="NO",  font=("Microsoft YaHei", 10, "bold"),
                    fg="#fff", bg="#cc3333", width=5, height=1, cursor="hand2",
                    command=send_no)
    hint = tk.Label(body, text="", fg="#ffcc00", bg="#2d2d2d",
                    font=("Microsoft YaHei", 7))

    CM = {
        "off":    ("#4a1111","#4a3e11","#114a11"),
        "green":  ("#4a1111","#4a3e11","#00ff44"),
        "yellow": ("#4a1111","#ffcc00","#114a11"),
        "red":    ("#ff2222","#4a3e11","#114a11"),
    }
    cur = "off"

    def upd(c):
        nonlocal cur
        if c == cur: return
        cur = c
        r, y, g = CM.get(c, CM["off"])
        rc.itemconfig(rl, fill=r)
        yc.itemconfig(yl, fill=y)
        gc.itemconfig(gl, fill=g)
        if c == "yellow":
            bf.pack(pady=(0,1))
            yes.pack(side="left", padx=5)
            no.pack(side="right", padx=5)
            hint.pack(pady=(1, 6))
            hint.config(text="Claude needs auth")
        else:
            bf.pack_forget()
            hint.pack_forget()
            yes.pack_forget()
            no.pack_forget()

    def poll():
        s = read_status()
        upd(s.get("color", "off"))
        sl.config(text=s.get("message", "")[:18])
        root.after(300, poll)

    upd("off")
    poll()

    m = tk.Menu(root, tearoff=0)
    m.add_command(label="Quit", command=root.destroy)
    root.bind("<Button-3>", lambda e: m.tk_popup(e.x_root, e.y_root))
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

def main():
    import tkinter
    build_app()

if __name__ == "__main__":
    main()