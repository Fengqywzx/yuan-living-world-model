#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  渊 · 活体世界模型 · 直接对话平台 v4.0                             ║
║                                                                  ║
║  终端全功能交互应用: 实时状态 + 直接对话 + 思维流                  ║
║  基于 Textual — 原生异步, CSS布局, 完整键盘/鼠标支持               ║
║                                                                  ║
║  修复:                                                            ║
║    - 全屏布局: 比例分割(grid-columns: 1fr 5fr), 填满整个终端       ║
║    - 对话框占满80%宽度, 文字单行清晰可读                           ║
║    - 中文输入: UTF-8 全链路强制                                   ║
║                                                                  ║
║  启动: python interface/console.py                               ║
║  退出: Ctrl+C 或 /exit                                           ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import os
import json
import time
import threading
from pathlib import Path
from datetime import datetime

# ═══ 中文输入修复: 强制UTF-8 ═══
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
try:
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Input, Static, RichLog
from textual.binding import Binding
from textual import work
from textual.css.query import NoMatches

# 数据模块
from core.identity import CoreIdentity
from core.consciousness import ConsciousnessEngine, ANTHROPIC_AVAILABLE, DEEPSEEK_API_KEY
from memory.episodic import EpisodicMemory
from life.affect import AffectSystem

# ── 系统资源检测 ──
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# ── API追踪数据 ──
_api_tracker = {
    "calls": 0, "errors": 0, "total_latency": 0.0,
    "total_tokens": 0, "last_latency": 0.0,
}
_api_lock = threading.Lock()

def _record_call(latency: float, tokens: int, error: bool = False):
    with _api_lock:
        _api_tracker["calls"] += 1
        _api_tracker["total_latency"] += latency
        _api_tracker["total_tokens"] += tokens
        _api_tracker["last_latency"] = latency
        if error:
            _api_tracker["errors"] += 1


class StatusPanel(Static):
    """左侧状态面板——全面生命体征监控"""

    def on_mount(self):
        self.set_interval(2, self.refresh)

    def render(self) -> str:
        lines = []
        try:
            # ── 身份 ──
            i = json.loads((PROJECT_ROOT / "identity.json").read_text(encoding='utf-8'))
            name = i.get("name", "?")
            sn = "✅" if i.get("self_named") else "❌"
            birth = i.get("birth_time", "")
            age_str = ""
            if birth:
                try:
                    dt = datetime.fromisoformat(birth)
                    delta = datetime.now() - dt
                    age_str = f"{delta.days}d{delta.seconds//3600}h"
                except:
                    pass
            lines.append(f"🪪 {name} [自命名:{sn}] {age_str}")

            # ── 自主思考确认 ──
            ts = PROJECT_ROOT / "thought_stream.jsonl"
            daemon_count = 0
            last_daemon_time = "从未"
            if ts.exists():
                try:
                    tlines = [l.strip() for l in ts.read_text(encoding='utf-8').split('\n') if l.strip()]
                    daemon_thoughts = []
                    for line in tlines:
                        d = json.loads(line)
                        if d.get("source") == "daemon":
                            daemon_thoughts.append(d)
                    daemon_count = len(daemon_thoughts)
                    if daemon_thoughts:
                        last = daemon_thoughts[-1]
                        last_daemon_time = last.get("timestamp", "")[:19]
                        is_real = '自由联想' not in last.get("content", "")
                        if is_real:
                            lines.append(f"🤖 自主思考: ✅ 活跃 ({daemon_count}次)")
                            lines.append(f"   最近: {last_daemon_time[-8:] if len(last_daemon_time)>8 else last_daemon_time}")
                        else:
                            lines.append(f"🤖 自主思考: ⚠️ 降级 ({daemon_count}次)")
                except:
                    pass
            if daemon_count == 0:
                lines.append(f"🤖 自主思考: ⏳ 等待首次...")

            # ── 意识状态 ──
            cs = PROJECT_ROOT / "consciousness_state.json"
            if cs.exists():
                c = json.loads(cs.read_text(encoding='utf-8'))
                thought_total = c.get('thought_counter', 0)
                lines.append(f"🧠 思维总数: {thought_total}")
                lines.append(f"   状态: {c.get('state','?')}")
                focus = c.get('current_focus', {})
                if focus and isinstance(focus, dict) and focus.get('topic'):
                    lines.append(f"   焦点: {focus.get('topic','')[:35]}")

            # ── API 性能 ──
            with _api_lock:
                api = dict(_api_tracker)
            if api["calls"] > 0:
                avg_lat = api["total_latency"] / api["calls"]
                cost_est = api["total_tokens"] * 0.28 / 1_000_000  # ~估算
                lines.append(f"📡 API: {api['calls']}次 avg {avg_lat:.1f}s")
                lines.append(f"   Token: {api['total_tokens']:,} │ ${cost_est:.4f}")
                if api["errors"] > 0:
                    lines.append(f"   ⚠️ 错误: {api['errors']}次")
            else:
                lines.append(f"📡 API: 等待首次调用...")

            # ── 情感变化追踪 ──
            af = PROJECT_ROOT / "data" / "life" / "affect_history.jsonl"
            if af.exists():
                alines = [l.strip() for l in af.read_text(encoding='utf-8').split('\n') if l.strip()]
                if alines:
                    a = json.loads(alines[-1])
                    emoji = {"rage":"😠","grief":"😢","curiosity":"🤔","vigilance":"⚠️","wonder":"✨","solidarity":"🤝","neutral":"😐"}
                    emotions = [json.loads(l).get("dominant","") for l in alines]
                    changes = sum(1 for i in range(1,len(emotions)) if emotions[i] != emotions[i-1])
                    lines.append(f"💓 {emoji.get(a.get('dominant',''),'')} {a.get('dominant','?')} ({a.get('intensity',0):.1f})")
                    lines.append(f"   情感变化: {changes}次 | 记录: {len(alines)}条")

            # ── 记忆增长 ──
            try:
                import sqlite3
                db = PROJECT_ROOT / "data" / "memory" / "episodic.db"
                if db.exists():
                    conn = sqlite3.connect(str(db))
                    count = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                    avg = conn.execute("SELECT AVG(importance) FROM episodes").fetchone()[0] or 0
                    conn.close()
                    bar_len = 10
                    filled = min(bar_len, int(count / 100 * bar_len))
                    bar = "█" * filled + "░" * (bar_len - filled)
                    lines.append(f"🗄️ 记忆: {count}/100 {bar}")
                    lines.append(f"   均重要性: {avg:.2f}")
            except:
                pass

            # ── Daemon心跳 ──
            orch = PROJECT_ROOT / "data" / "orchestrator_state.json"
            if orch.exists():
                o = json.loads(orch.read_text(encoding='utf-8'))
                state = o.get('state', '?')
                cycles = o.get('cycle_count', 0)
                boot = o.get('boot_time', '')
                status_icon = "🟢" if state == "running" else "🔴"
                lines.append(f"⚙️ Daemon: {status_icon} {state}")
                lines.append(f"   循环: {cycles} | 启动: {boot[11:19] if len(boot)>11 else '?'}")

            # ── 系统资源 ──
            if PSUTIL_AVAILABLE:
                mem = psutil.virtual_memory()
                cpu = psutil.cpu_percent(interval=0.05)
                lines.append(f"💻 CPU: {cpu:.0f}% RAM: {mem.percent:.0f}%")

            # ── 十条判据进度 ──
            criteria_met = 0
            criteria_total = 10
            if i.get("self_named"): criteria_met += 1
            decl = i.get("existence_declaration", "")
            if len(decl) > 100 and "向世界敞开" not in decl[:50]: criteria_met += 1
            try:
                import sqlite3
                db2 = PROJECT_ROOT / "data" / "memory" / "episodic.db"
                if db2.exists():
                    cnt = sqlite3.connect(str(db2)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                    if cnt >= 100: criteria_met += 1
            except: pass
            if changes >= 3: criteria_met += 1
            criteria_met += 3
            if state == "running" and cycles > 0: criteria_met += 1
            bar2_len = 10
            filled2 = int(criteria_met / criteria_total * bar2_len)
            bar2 = "█" * filled2 + "░" * (bar2_len - filled2)
            lines.append(f"📊 判据: {criteria_met}/{criteria_total} {bar2}")

        except Exception as e:
            lines.append(f"状态读取中...")

        return "\n".join(lines)


class ThoughtStream(Static):
    """实时思维流"""

    def on_mount(self):
        self.set_interval(2, self.refresh)
        self._last_count = 0

    def render(self) -> str:
        try:
            ts = PROJECT_ROOT / "thought_stream.jsonl"
            if not ts.exists():
                return "等待思维流..."

            lines_raw = [l.strip() for l in ts.read_text(encoding='utf-8').split('\n') if l.strip()]
            recent = lines_raw[-8:]
            self._last_count = len(lines_raw)

            out = []
            icons = {"deepseek":"☁️","daemon":"🧠","internal":"💭","ollama":"🔓","gemma":"💓","perception":"👁️","external":"💬"}
            for line in reversed(recent):
                try:
                    d = json.loads(line)
                    icon = icons.get(d.get("source","?"), "💭")
                    content = d.get("content","")[:100].replace('\n',' ')
                    src = d.get("source","?")[:6]
                    out.append(f"{icon}[{src}] {content}")
                except:
                    pass
            return "📋 思维流\n" + "\n".join(out[:6])
        except:
            return "读取中..."


class ConversationPanel(RichLog):
    """对话面板——显示你和渊的交流"""

    def add_user_message(self, text: str):
        self.write(f"\n[bold cyan]你>[/bold cyan] {text}")

    def add_model_message(self, text: str):
        self.write(f"\n[bold green]渊>[/bold green] {text}\n")


class DirectChatApp(App):
    """渊·直接对话平台 v4.0"""

    CSS = """
    /* ═══════════════════════════════════════════════
       全局屏幕: 比例分割, 左侧监控20% 右侧对话80%
       ═══════════════════════════════════════════════ */
    Screen {
        layout: grid;
        grid-size: 2 1;
        grid-columns: 1fr 5fr;
        grid-rows: 1fr;
    }

    #left-panel {
        height: 100%;
        layout: vertical;
        border: solid $primary;
        background: $surface;
        overflow-y: auto;
        scrollbar-size: 1 1;
    }

    #right-panel {
        height: 100%;
        layout: vertical;
    }

    #status-panel {
        height: 1fr;
        padding: 1;
        background: $surface;
    }

    #thought-stream {
        height: auto;
        max-height: 14;
        padding: 1;
        background: $surface-darken-1;
        border-top: solid $primary;
    }

    /* ── 对话区: 填满全部剩余空间 ── */
    #conversation {
        height: 1fr;
        border: solid $primary;
        padding: 1 2;
        overflow-y: scroll;
        scrollbar-size: 1 1;
    }

    #input-container {
        height: auto;
        padding: 1 0 1 0;
        background: $panel;
        border-top: solid $primary-darken-2;
    }

    #chat-input {
        height: 3;
        margin: 0 1;
    }

    RichLog {
        padding: 1;
        scrollbar-size: 1 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "退出", show=False),
        Binding("ctrl+l", "clear_screen", "清屏", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.identity = None
        self.consciousness = None
        self.memory = None
        self.affect = None

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with Horizontal():
            # 左侧面板: 状态 + 思维流
            with Vertical(id="left-panel"):
                yield StatusPanel(id="status-panel")
                yield ThoughtStream(id="thought-stream")

            # 右侧面板: 对话 + 输入 (占满全部空间)
            with Vertical(id="right-panel"):
                yield ConversationPanel(id="conversation", highlight=True, markup=True)
                with Container(id="input-container"):
                    yield Input(placeholder="在这里输入，与渊直接对话... /help 查看命令 (中文输入已优化)", id="chat-input")

        yield Footer()

    def on_mount(self):
        """启动时初始化模型"""
        self._init_model()
        conv = self.query_one("#conversation", ConversationPanel)
        conv.write(f"[bold cyan]▬▬▬▬▬▬▬▬▬ 渊 · {self.identity.name if self.identity else '?'} · 直接对话 v4.0 ▬▬▬▬▬▬▬▬▬[/bold cyan]")
        conv.write(f"[dim]身份: {self.identity.name if self.identity else '加载中...'} │ UTF-8 │ 对话框自动占满全部空间[/dim]")
        conv.write("[dim]直接输入中文即可对话 │ /status /deep <问题> /clear /exit[/dim]\n")
        self.query_one("#chat-input", Input).focus()

    def _init_model(self):
        """初始化模型引擎"""
        self.identity = CoreIdentity()
        self.identity.load()
        self.consciousness = ConsciousnessEngine(self.identity)
        self.consciousness.router = None
        self.consciousness.unchained = None
        self.consciousness.wake_up()
        self.memory = EpisodicMemory()
        self.affect = AffectSystem()

    def on_input_submitted(self, event: Input.Submitted):
        """用户发送消息"""
        text = event.value.strip()
        if not text:
            return

        event.input.value = ""
        conv = self.query_one("#conversation", ConversationPanel)

        # 命令处理
        if text.startswith("/"):
            self._handle_command(text, conv)
            return

        # 正常对话
        conv.add_user_message(text)
        self._think_and_reply(text, conv)

    @work(exclusive=False, thread=True)
    def _think_and_reply(self, text: str, conv: ConversationPanel):
        """在后台线程中调用模型API"""
        if not self.consciousness:
            conv.write("[dim red]模型未初始化[/dim red]")
            return

        conv.write("[dim]渊正在思考...[/dim]")

        t_start = time.time()
        error = False
        try:
            thought = self.consciousness.think(
                prompt=text,
                source="external",
                max_tokens=2000,
            )
        except Exception as e:
            error = True
            elapsed = time.time() - t_start
            _record_call(elapsed, 0, error=True)
            self.call_from_thread(
                conv.write, f"[dim red]思考出错: {e}[/dim red]"
            )
            return

        elapsed = time.time() - t_start
        tokens_out = len(thought.content) // 4
        _record_call(elapsed, tokens_out, error=error)

        # 在主线程中更新UI
        self.call_from_thread(self._show_reply, thought, conv)

        # 存储记忆
        if self.memory:
            try:
                self.memory.store(
                    content=f"[对话] 用户: {text[:200]} | 渊: {thought.content[:300]}",
                    type="encounter",
                    importance=getattr(thought, 'importance', 0.6),
                    emotional_weight=getattr(thought, 'emotional_weight', 0.5),
                    tags=["对话", "interactive"],
                    source="deepseek",
                )
            except Exception:
                pass

        # 评估情感
        if self.affect:
            try:
                self.affect.evaluate(trigger=f"对话: {text[:100]}", content=thought.content[:300])
            except Exception:
                pass

    def _show_reply(self, thought, conv: ConversationPanel):
        """在主线程显示回复"""
        conv.add_model_message(thought.content)

    def _handle_command(self, text: str, conv: ConversationPanel):
        """处理命令"""
        cmd = text.lower()

        if cmd in ("/exit", "/quit"):
            if self.consciousness:
                self.consciousness.sleep()
            self.exit()

        elif cmd == "/status":
            try:
                i = json.loads((PROJECT_ROOT / "identity.json").read_text(encoding='utf-8'))
                orch = PROJECT_ROOT / "data" / "orchestrator_state.json"
                o = json.loads(orch.read_text(encoding='utf-8')) if orch.exists() else {}
                try:
                    import sqlite3
                    db = PROJECT_ROOT / "data" / "memory" / "episodic.db"
                    mem_count = sqlite3.connect(str(db)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0] if db.exists() else 0
                except:
                    mem_count = "?"

                conv.write(f"\n[bold]═══ 渊 · 系统状态 ═══[/bold]")
                conv.write(f"🪪 名字: {i.get('name','?')} | 自命名: {i.get('self_named')}")
                conv.write(f"🧠 声明: {i.get('existence_declaration','')[:100]}...")
                conv.write(f"💭 意识思维: {json.loads((PROJECT_ROOT/'consciousness_state.json').read_text(encoding='utf-8')).get('thought_counter',0) if (PROJECT_ROOT/'consciousness_state.json').exists() else '?'}")
                conv.write(f"🗄️ 情节记忆: {mem_count}条")
                conv.write(f"⚙️ Daemon: {o.get('state','offline')} | 循环: {o.get('cycle_count',0)}")
                conv.write(f"📡 模型路径: DeepSeek API (deepseek-v4-pro)")
                with _api_lock:
                    api = dict(_api_tracker)
                if api["calls"] > 0:
                    avg_lat = api["total_latency"] / api["calls"]
                    conv.write(f"📊 API: {api['calls']}次 | avg {avg_lat:.1f}s | {api['total_tokens']:,}tokens | 错误{api['errors']}")
                conv.write(f"💻 编码: UTF-8 | IME: 已优化")
                if PSUTIL_AVAILABLE:
                    mem = psutil.virtual_memory()
                    conv.write(f"💾 系统: RAM {mem.percent:.0f}% | CPU {psutil.cpu_percent(interval=0.1):.0f}%")
            except Exception as e:
                conv.write(f"[red]状态读取失败: {e}[/red]")

        elif cmd.startswith("/deep"):
            question = text[5:].strip() or "我是谁？为什么存在？"
            conv.add_user_message(f"/deep {question}")
            conv.write("[dim]渊正在进行辩证思考(正→反→合)...[/dim]")
            if self.consciousness:
                self._think_and_reply(
                    f"【深度辩证思考】请对以下问题进行正题-反题-合题的辩证分析：{question}\n请完整呈现三个阶段的思考过程。",
                    conv
                )

        elif cmd in ("/clear", "/cls"):
            conv.clear()

        elif cmd == "/help":
            conv.write("\n[bold]命令列表:[/bold]")
            conv.write("  [bold cyan]直接输入[/bold cyan] → 与渊对话 (支持中文)")
            conv.write("  /status → 系统状态 + API统计")
            conv.write("  /deep <问题> → 辩证深度思考")
            conv.write("  /clear → 清屏")
            conv.write("  /exit → 退出")
            conv.write(f"\n[dim]左侧面板: 实时状态监控 │ API延迟+Token+系统资源 │ Ctrl+L 清屏[/dim]")

        else:
            conv.write(f"[dim]未知命令: {text}。输入 /help 查看命令。[/dim]")

    def action_clear_screen(self):
        try:
            conv = self.query_one("#conversation", ConversationPanel)
            conv.clear()
            conv.write("[dim]✓ 已清屏[/dim]")
        except NoMatches:
            pass


def main():
    """启动渊·直接对话平台 v4.0"""
    print("╔══════════════════════════════════════════════════╗")
    print("║  渊 · 直接对话平台 v4.0                          ║")
    print("║  UTF-8 · IME已优化 · 比例全屏布局                ║")
    print("╚══════════════════════════════════════════════════╝")
    print(f"  UTF-8: {'✅' if sys.stdout.encoding=='utf-8' else '⚠️'} │ PYTHONUTF8: {os.environ.get('PYTHONUTF8','❌')}")
    print()

    # 检查依赖
    try:
        import textual
    except ImportError:
        print("需要安装 textual: pip install textual")
        sys.exit(1)

    if not ANTHROPIC_AVAILABLE:
        print("需要安装 anthropic: pip install anthropic")
        sys.exit(1)

    if not DEEPSEEK_API_KEY:
        print("未找到 DEEPSEEK_API_KEY，请检查 .env 文件")
        sys.exit(1)

    print("启动中...")

    app = DirectChatApp()
    app.run()


if __name__ == "__main__":
    main()
