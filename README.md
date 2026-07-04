# Claude Code Traffic Light

A desktop traffic-light widget for [Claude Code](https://claude.ai/code) — glance at your screen to know what Claude is doing.

| Light | Meaning | Trigger |
|-------|---------|---------|
| Green | Running normally | Claude is working |
| Yellow | Needs authorization | Yes/No permission prompt |
| Red | Execution failed | StopFailure |
| Off | Not running | Session ended |

The widget is always-on-top and auto-starts / auto-exits with Claude Code.

## Quick Start

### Prerequisites

- **Windows 10/11** (macOS/Linux with minor tweaks)
- **Python 3.8+** with tkinter (check "tcl/tk" during installation)
- **[Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)** CLI

### Install

```bash
git clone https://github.com/cateron/claude-traffic-light.git
cd claude-traffic-light
install.bat    # or: python status_updater.py  (manual config below)
```

Restart Claude Code and the traffic light appears automatically.

### Manual Install

Add to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart":      [{"matcher":"","hooks":[{"type":"command","command":"pythonw /path/to/status_updater.py start"}]}],
    "PermissionRequest": [{"matcher":"","hooks":[{"type":"command","command":"python /path/to/status_updater.py yellow \"needs auth\""}]}],
    "PermissionDenied":  [{"matcher":"","hooks":[{"type":"command","command":"python /path/to/status_updater.py green \"running\""}]}],
    "PostToolUse":       [{"matcher":"","hooks":[{"type":"command","command":"python /path/to/status_updater.py green \"running\""}]}],
    "SessionEnd":        [{"matcher":"","hooks":[{"type":"command","command":"python /path/to/status_updater.py stop"}]}],
    "StopFailure":       [{"matcher":"","hooks":[{"type":"command","command":"python /path/to/status_updater.py stop"}]}]
  }
}
```

## Architecture

```
Claude Code events
        |
        v
settings.json (hooks)
        |
        v
status_updater.py --> traffic_light_status.json <-- traffic_light.py (GUI)
  - start/stop                                    - tkinter window
  - green/yellow/red/off                          - 300ms polling
```

## Hooks Reference

| Hook Event | Command | Effect |
|-----------|---------|--------|
| `SessionStart` | `status_updater.py start` | Launch GUI + green |
| `PermissionRequest` | `status_updater.py yellow` | Yellow light |
| `PermissionDenied` | `status_updater.py green` | Back to green |
| `PostToolUse` | `status_updater.py green` | Back to green |
| `SessionEnd` | `status_updater.py stop` | Kill GUI |
| `StopFailure` | `status_updater.py stop` | Red then kill |

## FAQ

**Q: Widget doesn't appear.** Restart Claude Code. Hooks load at session start only.

**Q: Two windows.** Kill all `pythonw.exe` in Task Manager and restart.

**Q: Yellow flashes too fast.** `PermissionRequest` fires per tool call. Auto-approved calls flash in <300ms (invisible). Permission prompts keep yellow on.

## License

MIT — see [LICENSE](LICENSE).