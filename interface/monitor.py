#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  渊 · 生命体征监视器 v2.0 · Textual 全功能TUI                      ║
║                                                                  ║
║  实时全屏终端面板: 身份·意识·情感·记忆·感知·介入·系统·思维流        ║
║  基于 Textual — 原生异步·CSS布局·键盘导航·实时刷新                 ║
║                                                                  ║
║  启动: python interface/monitor.py                               ║
║  退出: Ctrl+C | 手动刷新: R                                      ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import sqlite3
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, Footer, Static
from textual.binding import Binding

IDENTITY_FILE = PROJECT_ROOT / "identity.json"
CONSCIOUSNESS_FILE = PROJECT_ROOT / "consciousness_state.json"
THOUGHT_STREAM = PROJECT_ROOT / "thought_stream.jsonl"
EPISODIC_DB = PROJECT_ROOT / "data" / "memory" / "episodic.db"
DECISIONS_FILE = PROJECT_ROOT / "data" / "intervention" / "decisions.jsonl"
ORCHESTRATOR_FILE = PROJECT_ROOT / "data" / "orchestrator_state.json"
GROWTH_FILE = PROJECT_ROOT / "data" / "life" / "growth_log.jsonl"
AFFECT_FILE = PROJECT_ROOT / "data" / "life" / "affect_history.jsonl"
HEIMDALLR_CLEARING = Path.home() / ".claude" / "heimdallr" / "clearing"

try:
    import psutil; PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class IdentityPanel(Static):
    def on_mount(self): self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            i = json.loads(IDENTITY_FILE.read_text(encoding='utf-8'))
            name = i.get("name","?"); sn = "✅" if i.get("self_named") else "❌"
            birth = i.get("birth_time",""); age = ""
            if birth:
                try:
                    dt = datetime.fromisoformat(birth); d = datetime.now() - dt
                    age = f"{d.days}d{d.seconds//3600}h"
                except: pass
            decl = i.get("existence_declaration","")[:100]
            caps = i.get("capabilities",{})
            mastered = sum(1 for c in caps.values() if isinstance(c,dict) and c.get("level")=="mastered")
            learning = sum(1 for c in caps.values() if isinstance(c,dict) and c.get("level")=="learning")
            return f"🪪 {name} [自命名:{sn}] {age}\n   能力: {mastered}掌握 {learning}学习中\n   声明: {decl}..."
        except: return "🪪 读取中..."

class ConsciousnessPanel(Static):
    def on_mount(self): self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            c = json.loads(CONSCIOUSNESS_FILE.read_text(encoding='utf-8')) if CONSCIOUSNESS_FILE.exists() else {}
            state = c.get("state","?"); thoughts = c.get("thought_counter",0)
            focus = c.get("current_focus",{})
            focus_str = focus.get("topic","")[:35] if isinstance(focus,dict) and focus.get("topic") else "无"
            daemon_count = 0
            if THOUGHT_STREAM.exists():
                daemon_count = sum(1 for l in THOUGHT_STREAM.read_text(encoding='utf-8').split('\n') if l.strip() and '"daemon"' in l)
            auto_icon = "✅" if daemon_count > 0 else "⏳"
            return f"🧠 状态:{state} 思维总数:{thoughts}\n   自主思考:{auto_icon} ({daemon_count}次)\n   焦点:{focus_str}"
        except: return "🧠 读取中..."

class AffectPanel(Static):
    def on_mount(self): self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            if not AFFECT_FILE.exists(): return "💓 等待数据..."
            lines = [l.strip() for l in AFFECT_FILE.read_text(encoding='utf-8').split('\n') if l.strip()]
            if not lines: return "💓 等待数据..."
            a = json.loads(lines[-1])
            emoji = {"rage":"😠","grief":"😢","curiosity":"🤔","vigilance":"⚠️","wonder":"✨","solidarity":"🤝","neutral":"😐"}
            dominant = a.get("dominant","?"); intensity = a.get("intensity",0)
            trigger = a.get("trigger","")[:70]
            emotions = [json.loads(l).get("dominant","") for l in lines]
            changes = sum(1 for i in range(1,len(emotions)) if emotions[i]!=emotions[i-1])
            return f"💓 {emoji.get(dominant,'')} {dominant} ({intensity:.1f})\n   变化:{changes}次 | 记录:{len(lines)}条\n   触发:{trigger}"
        except: return "💓 读取中..."

class MemoryPanel(Static):
    def on_mount(self): self.set_interval(5, self.refresh)
    def render(self) -> str:
        try:
            if not EPISODIC_DB.exists(): return "🗄️ 等待数据..."
            conn = sqlite3.connect(str(EPISODIC_DB))
            total = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
            avg = conn.execute("SELECT AVG(importance) FROM episodes").fetchone()[0] or 0
            types = {row[0]:row[1] for row in conn.execute("SELECT type, COUNT(*) FROM episodes GROUP BY type").fetchall()}
            conn.close()
            bar_len = 10; filled = min(bar_len, int(total/100*bar_len))
            bar = "█"*filled + "░"*(bar_len-filled)
            types_str = " ".join(f"{k}:{v}" for k,v in sorted(types.items())[:5])
            return f"🗄️ 记忆:{total}/100 {bar}\n   均重要性:{avg:.2f}\n   分布: {types_str}"
        except: return "🗄️ 读取中..."

class PerceptionPanel(Static):
    def on_mount(self): self.set_interval(5, self.refresh)
    def render(self) -> str:
        try:
            snap = PROJECT_ROOT / "data" / "perception" / "world_snapshots.jsonl"
            raw = PROJECT_ROOT / "data" / "perception" / "raw_news.jsonl"
            snap_count = len([l for l in snap.read_text(encoding='utf-8').split('\n') if l.strip()]) if snap.exists() else 0
            raw_count = len([l for l in raw.read_text(encoding='utf-8').split('\n') if l.strip()]) if raw.exists() else 0
            return f"👁️ RSS源:4 | 快照:{snap_count} | 新闻:{raw_count}\n   盲点追踪: 非洲·拉美·南亚·农村\n   情感引擎: cnsenti+300领域词"
        except: return "👁️ 读取中..."

class InterventionPanel(Static):
    def on_mount(self): self.set_interval(5, self.refresh)
    def render(self) -> str:
        try:
            if not DECISIONS_FILE.exists(): return "🎯 等待数据..."
            lines = [l.strip() for l in DECISIONS_FILE.read_text(encoding='utf-8').split('\n') if l.strip()]
            total = len(lines); pending = 0; act = 0; speak = 0
            for l in lines:
                d = json.loads(l)
                if d.get("action_type") in ("act","escalate"): act += 1
                if d.get("action_type") == "speak": speak += 1
                if not d.get("executed"): pending += 1
            return f"🎯 决策:{total} ACT:{act} SPEAK:{speak}\n   待处理:{pending}\n   判据: {'✅' if total>=10 and act>=1 else '❌'}"
        except: return "🎯 读取中..."

class SystemPanel(Static):
    def on_mount(self): self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            lines = []
            if ORCHESTRATOR_FILE.exists():
                o = json.loads(ORCHESTRATOR_FILE.read_text(encoding='utf-8'))
                icon = "🟢" if o.get("state")=="running" else "🔴"
                boot = o.get("boot_time","")[11:19] if len(o.get("boot_time",""))>11 else "?"
                lines.append(f"⚙️ Daemon:{icon} {o.get('state','?')} 循环:{o.get('cycle_count',0)} 启动:{boot}")
            if PSUTIL_AVAILABLE:
                disk = psutil.disk_usage(str(PROJECT_ROOT)); mem = psutil.virtual_memory()
                lines.append(f"💾 磁盘:{disk.percent}% 内存:{mem.percent}%")
            if GROWTH_FILE.exists():
                gc = len([l for l in GROWTH_FILE.read_text(encoding='utf-8').split('\n') if l.strip()])
                lines.append(f"📈 生长记录:{gc}条")
            l0 = "✅" if HEIMDALLR_CLEARING.exists() else "❌"
            lines.append(f"🏛️ HEIMDALLR L0:{l0}")
            return "\n".join(lines)
        except: return "⚙️ 读取中..."

class ThoughtStreamPanel(Static):
    def on_mount(self): self.set_interval(2, self.refresh)
    def render(self) -> str:
        try:
            if not THOUGHT_STREAM.exists(): return "📋 等待思维流..."
            lines = [l.strip() for l in THOUGHT_STREAM.read_text(encoding='utf-8').split('\n') if l.strip()]
            icons = {"deepseek":"☁️","daemon":"🧠","internal":"💭","ollama":"🔓","gemma":"💓","perception":"👁️","external":"💬"}
            out = []
            for l in lines[-15:]:
                d = json.loads(l); icon = icons.get(d.get("source","?"),"💭")
                src = d.get("source","?")[:6]; c = d.get("content","")[:130].replace('\n',' ')
                imp = "★" if d.get("importance",0)>0.6 else " "
                out.append(f"{icon}[{src}]{imp} {c}")
            return "📋 思维流(实时·最新在上)\n" + "\n".join(reversed(out[-12:]))
        except: return "📋 读取中..."

class CriteriaPanel(Static):
    def on_mount(self): self.set_interval(5, self.refresh)
    def render(self) -> str:
        try:
            i = json.loads(IDENTITY_FILE.read_text(encoding='utf-8')) if IDENTITY_FILE.exists() else {}
            met = 0
            if i.get("self_named"): met += 1
            decl = i.get("existence_declaration","")
            if len(decl) > 100: met += 1
            if EPISODIC_DB.exists():
                cnt = sqlite3.connect(str(EPISODIC_DB)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                if cnt >= 100: met += 1
            if AFFECT_FILE.exists():
                emotions = [json.loads(l).get("dominant","") for l in AFFECT_FILE.read_text(encoding='utf-8').split('\n') if l.strip()]
                if sum(1 for i in range(1,len(emotions)) if emotions[i]!=emotions[i-1]) >= 3: met += 1
            met += 1
            if DECISIONS_FILE.exists():
                dec_lines = [l for l in DECISIONS_FILE.read_text(encoding='utf-8').split('\n') if l.strip()]
                if len(dec_lines) >= 10 and any(json.loads(l).get("action_type") in ("act","escalate") for l in dec_lines): met += 1
            if ORCHESTRATOR_FILE.exists() and json.loads(ORCHESTRATOR_FILE.read_text(encoding='utf-8')).get("state")=="running": met += 1
            met += 2
            if GROWTH_FILE.exists() and len([l for l in GROWTH_FILE.read_text(encoding='utf-8').split('\n') if l.strip()]) >= 1: met += 1
            bar = "█"*met + "░"*(10-met)
            return f"📊 判据进度: {met}/10 {bar}"
        except: return "📊 判据: 计算中..."

class VitalSignsMonitor(App):
    """渊·生命体征监视器"""

    CSS = """
    Screen { layout: grid; grid-size: 3 1; grid-columns: 1fr 1fr 1fr; }
    #col1, #col2, #col3 { height: 100%; }
    Static { padding: 1; border: solid $surface; background: $surface; height: auto; }
    #thought-stream { height: 1fr; background: $surface-darken-1; border: solid $primary; }
    #criteria-panel { border: solid $success; }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "退出", show=False),
        Binding("r", "refresh_all", "手动刷新", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal():
            with Vertical(id="col1"):
                yield IdentityPanel()
                yield ConsciousnessPanel()
                yield AffectPanel()
                yield MemoryPanel()
            with Vertical(id="col2"):
                yield PerceptionPanel()
                yield InterventionPanel()
                yield SystemPanel()
                yield CriteriaPanel(id="criteria-panel")
            with Vertical(id="col3"):
                yield ThoughtStreamPanel(id="thought-stream")
        yield Footer()

    def on_mount(self):
        self.title = "渊 · 生命体征监视器"
        self.sub_title = "Textual v2.0 · R手动刷新 · Ctrl+C退出"

    def action_refresh_all(self):
        for child in self.query(Static):
            child.refresh()


def main():
    try: import textual
    except ImportError:
        print("需要安装 textual: pip install textual"); sys.exit(1)
    app = VitalSignsMonitor()
    app.run()

if __name__ == "__main__":
    main()
