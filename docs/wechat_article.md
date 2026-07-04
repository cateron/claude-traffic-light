# 我给 Claude Code 做了个桌面红绿灯，再也不怕错过权限弹窗了

> 一个 Python 小玩具，让你的 AI 编程助手拥有硬件级的"状态指示灯"

---

用 Claude Code 写代码的朋友一定有过这种体验：

> 切到浏览器查了会儿文档，切回来发现 Claude 已经等你点 Yes 等了五分钟。

> 或者更惨 — 它跑着跑着报错了，你完全没注意到，白白浪费了几分钟。

我就想：**能不能像工控设备一样，给 Claude Code 加个实体红绿灯？** 绿灯 = 正常运行，黄灯 = 需要授权，红灯 = 出错。不用盯屏幕，余光一扫就知道状态。

于是就有了这个小项目。

---

## 效果

```
CLAUDE
 ○  红灯：执行失败
 ●  黄灯：需要授权
 ○  绿灯：正常运行
running
```

- **绿灯** = Claude Code 正常工作中
- **黄灯** = 弹出 Yes/No 权限确认，等你点
- **红灯** = 执行出错
- **灭了** = Claude Code 已关闭

窗口**始终置顶**，打开 Claude Code 自动启动，关闭自动退出。完全无感。

---

## 技术原理

核心就两个文件，不到 200 行：

**traffic_light.py** — tkinter 画三个圆，每 300ms 读状态文件：

```python
def poll():
    s = read_status()
    update(s.get("color", "off"))
    root.after(300, poll)
```

**status_updater.py** — 写状态文件 + 管理 GUI 生命周期：

```python
def gui_start():
    proc = subprocess.Popen([pythonw, "traffic_light.py"],
                            creationflags=DETACHED_PROCESS | CREATE_NO_WINDOW)
    write_status("green", "running")

def gui_stop():
    write_status("off", "disconnected")
    subprocess.run(["taskkill", "/F", "/PID", str(pid)])
```

**Claude Code Hooks** — 事件驱动，在 `~/.claude/settings.json` 配置：

```json
"SessionStart":      [ -> start ]
"PermissionRequest": [ -> yellow ]
"PostToolUse":       [ -> green ]
"SessionEnd":        [ -> stop ]
```

---

## 踩坑记录

**坑1：路径反斜杠。** Windows `\` 在 Git Bash 里被吃了，必须用 `/`。

**坑2：中文路径编码损坏。** "新建文件夹" 在 JSON 里变乱码，hooks 全部失效。

**坑3：Stop hook 误杀。** `Stop` 事件在每次子代理结束都触发，不停杀 GUI。换成 `SessionEnd` 才解决。

**坑4：PreToolUse 闪瞎眼。** 每次工具调用都闪黄灯，换成 `PermissionRequest` 才只在实际弹窗时亮黄。

---

## 安装

```bash
git clone https://github.com/cateron/claude-traffic-light.git
cd claude-traffic-light
install.bat
```

重启 Claude Code 就能看到红绿灯了。

---

## 衍生想法

Claude Code hooks 本质上是一个事件总线，可以接入任何外部系统：

- **手机通知**：权限弹窗时推送到手机
- **智能家居联动**：任务完成 → 智能灯泡闪一下
- **任务进度条**：显示 session 完成了多少 task

---

GitHub: [github.com/cateron/claude-traffic-light](https://github.com)

MIT 协议，随便玩。觉得有用给个 Star。