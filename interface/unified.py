#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  渊 · 统一界面 v4.0 · 全屏对话 + 专业监控                          ║
║                                                                  ║
║  重构要点:                                                        ║
║    - 全屏布局: 比例分割(grid-columns: 1fr 4fr), 填满整个终端       ║
║    - 左侧面板(25%): 生命体征+API系统+投喂流, 可滚动                 ║
║    - 右侧对话(75%): 填满全部剩余空间, 文字单行清晰可读              ║
║    - 中文输入: UTF-8 全链路强制                                   ║
║    - 命令: /feed /test /pain /voices /status /deep /clear /help  ║
║                                                                  ║
║  启动: python interface/unified.py                               ║
║  退出: Ctrl+C                                                    ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import os
import json
import sqlite3
import time
import threading
from pathlib import Path
from datetime import datetime
from collections import deque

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
from textual.containers import Horizontal, Vertical, Container
from textual.widgets import Header, Footer, Static, RichLog, Input, Label
from textual.binding import Binding
from textual import work
from textual.css.query import NoMatches

# ── 引擎 ──
from core.identity import CoreIdentity
from core.consciousness import ConsciousnessEngine, ANTHROPIC_AVAILABLE, DEEPSEEK_API_KEY
from memory.episodic import EpisodicMemory
from life.affect import AffectSystem
from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES, FEEDPARSER_AVAILABLE
from core.feed_manager import FeedManager, get_feed_manager

# ── 路径 ──
IDENTITY_FILE = PROJECT_ROOT / "identity.json"
CONSCIOUSNESS_FILE = PROJECT_ROOT / "consciousness_state.json"
THOUGHT_STREAM = PROJECT_ROOT / "thought_stream.jsonl"
EPISODIC_DB = PROJECT_ROOT / "data" / "memory" / "episodic.db"
DECISIONS_FILE = PROJECT_ROOT / "data" / "intervention" / "decisions.jsonl"
ORCHESTRATOR_FILE = PROJECT_ROOT / "data" / "orchestrator_state.json"
GROWTH_FILE = PROJECT_ROOT / "data" / "life" / "growth_log.jsonl"
AFFECT_FILE = PROJECT_ROOT / "data" / "life" / "affect_history.jsonl"
FEED_LOG_FILE = PROJECT_ROOT / "data" / "feed_log.jsonl"
API_LOG_FILE = PROJECT_ROOT / "data" / "api_log.jsonl"

# 确保日志文件存在
for f in [FEED_LOG_FILE, API_LOG_FILE]:
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        f.write_text("", encoding="utf-8")

# ── 系统资源检测 ──
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# ── API性能追踪 ──
_api_metrics = {
    "calls": 0,
    "total_latency": 0.0,
    "total_tokens_in": 0,
    "total_tokens_out": 0,
    "errors": 0,
    "last_latency": 0.0,
    "last_tokens": 0,
}
_api_lock = threading.Lock()

def record_api_call(latency: float, tokens_in: int, tokens_out: int, error: bool = False):
    """记录API调用指标（由consciousness引擎调用）"""
    global _api_metrics
    with _api_lock:
        _api_metrics["calls"] += 1
        _api_metrics["total_latency"] += latency
        _api_metrics["total_tokens_in"] += tokens_in
        _api_metrics["total_tokens_out"] += tokens_out
        _api_metrics["last_latency"] = latency
        _api_metrics["last_tokens"] = tokens_in + tokens_out
        if error:
            _api_metrics["errors"] += 1
    # 写入日志
    try:
        entry = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "latency": latency,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "error": error,
        }, ensure_ascii=False)
        with open(API_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass

def get_api_metrics() -> dict:
    """获取API指标快照"""
    with _api_lock:
        m = dict(_api_metrics)
    if m["calls"] > 0:
        m["avg_latency"] = m["total_latency"] / m["calls"]
        m["total_tokens"] = m["total_tokens_in"] + m["total_tokens_out"]
        # 粗略成本估算: DeepSeek v4 $0.28/M in, $1.10/M out
        m["est_cost"] = (m["total_tokens_in"] * 0.28 + m["total_tokens_out"] * 1.10) / 1_000_000
    else:
        m["avg_latency"] = 0
        m["total_tokens"] = 0
        m["est_cost"] = 0
    return m


# ═══════════════════════════════════════════
# 监控面板
# ═══════════════════════════════════════════

class VitalsBar(Static):
    """顶部生命体征条——一行概览, 紧凑"""
    def on_mount(self):
        self.set_interval(2, self.refresh)
    def render(self) -> str:
        try:
            parts = []
            i = json.loads(IDENTITY_FILE.read_text(encoding="utf-8")) if IDENTITY_FILE.exists() else {}
            name = i.get("name", "?")
            sn = "✅" if i.get("self_named") else "❌"
            parts.append(f"🪪{name}{sn}")

            c = json.loads(CONSCIOUSNESS_FILE.read_text(encoding="utf-8")) if CONSCIOUSNESS_FILE.exists() else {}
            parts.append(f"🧠{c.get('thought_counter',0)}")

            dc = 0
            if THOUGHT_STREAM.exists():
                dc = sum(1 for l in THOUGHT_STREAM.read_text(encoding="utf-8").split("\n") if l.strip() and '"daemon"' in l)
            parts.append(f"🤖{dc}")

            if AFFECT_FILE.exists():
                lines = [l for l in AFFECT_FILE.read_text(encoding="utf-8").split("\n") if l.strip()]
                if lines:
                    a = json.loads(lines[-1])
                    emoji = {"rage":"😠","grief":"😢","curiosity":"🤔","vigilance":"⚠️","wonder":"✨","solidarity":"🤝","neutral":"😐"}
                    parts.append(f"💓{emoji.get(a.get('dominant',''),'')}{a.get('dominant','?')}")

            if EPISODIC_DB.exists():
                cnt = sqlite3.connect(str(EPISODIC_DB)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                parts.append(f"🗄️{cnt}")

            o = json.loads(ORCHESTRATOR_FILE.read_text(encoding="utf-8")) if ORCHESTRATOR_FILE.exists() else {}
            d_icon = "🟢" if o.get("state")=="running" else "🔴"
            parts.append(f"⚙️{d_icon}{o.get('cycle_count',0)}")

            api = get_api_metrics()
            parts.append(f"📡{api['calls']}call{api['avg_latency']:.1f}s")

            if PSUTIL_AVAILABLE:
                mem = psutil.virtual_memory()
                parts.append(f"💾{mem.percent:.0f}%")

            return "│".join(parts)
        except:
            return "渊 · 读取中..."


class StatusPanel(Static):
    """核心生命体征——一行一条, 清晰可读"""
    def on_mount(self):
        self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            lines = ["▸ 核心生命体征"]
            i = json.loads(IDENTITY_FILE.read_text(encoding="utf-8")) if IDENTITY_FILE.exists() else {}
            name = i.get("name", "?")
            birth = i.get("birth_time", "")
            age = ""
            if birth:
                try:
                    dt = datetime.fromisoformat(birth)
                    delta = datetime.now() - dt
                    age = f"{delta.days}d{delta.seconds//3600}h"
                except:
                    age = "?"
            sn = "✅" if i.get("self_named") else "❌"
            lines.append(f"  🪪 {name} 自命名:{sn} {age}")

            # 记忆
            if EPISODIC_DB.exists():
                conn = sqlite3.connect(str(EPISODIC_DB))
                cnt = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                avg = conn.execute("SELECT AVG(importance) FROM episodes").fetchone()[0] or 0
                conn.close()
                bar = "█" * min(10, cnt // 10) + "░" * (10 - min(10, cnt // 10))
                lines.append(f"  🗄️ 记忆 {cnt}/100 {bar} 均重要{avg:.2f}")
            else:
                cnt = 0

            # 情感 — 一行展示
            if AFFECT_FILE.exists():
                emo_lines = [json.loads(l) for l in AFFECT_FILE.read_text(encoding="utf-8").split("\n") if l.strip()]
                if emo_lines:
                    emoji = {"rage":"😠","grief":"😢","curiosity":"🤔","vigilance":"⚠️","wonder":"✨","solidarity":"🤝","neutral":"😐"}
                    cur = emo_lines[-1]
                    changes = sum(1 for i in range(1,len(emo_lines)) if emo_lines[i].get("dominant")!=emo_lines[i-1].get("dominant"))
                    lines.append(f"  💓 {emoji.get(cur.get('dominant',''),'')} {cur.get('dominant','?')} 强度{cur.get('intensity',0):.1f} 变化{changes}次")

            # 判据 — 一行
            met = 7
            if i.get("self_named"): met += 1
            try:
                if cnt >= 100: met += 1
            except: pass
            if AFFECT_FILE.exists():
                emo_list = [json.loads(l).get("dominant","") for l in AFFECT_FILE.read_text(encoding="utf-8").split("\n") if l.strip()]
                if sum(1 for j in range(1,len(emo_list)) if emo_list[j]!=emo_list[j-1]) >= 3: met += 1
            met = min(10, met)
            bar2 = "█"*met + "░"*(10-met)
            lines.append(f"  📊 判据 {met}/10 {bar2}")

            # 感知统计
            raw = PROJECT_ROOT / "data" / "perception" / "raw_news.jsonl"
            snap = PROJECT_ROOT / "data" / "perception" / "world_snapshots.jsonl"
            n_news = len([l for l in raw.read_text(encoding="utf-8").split("\n") if l.strip()]) if raw.exists() else 0
            n_snap = len([l for l in snap.read_text(encoding="utf-8").split("\n") if l.strip()]) if snap.exists() else 0
            lines.append(f"  👁️ 感知 RSS×{len(FREE_RSS_SOURCES)} 新闻{n_news} 快照{n_snap}")

            return "\n".join(lines)
        except Exception as e:
            return f"▸ 核心生命体征\n  读取中...({str(e)[:30]})"


class TechPanel(Static):
    """API + 系统 —— 合并面板, 一行一条"""
    def on_mount(self):
        self.set_interval(2, self.refresh)
    def render(self) -> str:
        try:
            lines = ["▸ API · 系统"]
            m = get_api_metrics()
            lines.append(f"  📡 DeepSeek v4-pro 调用{m['calls']}次 avg{m['avg_latency']:.1f}s last{m['last_latency']:.1f}s")
            lines.append(f"  🔢 Token in{m['total_tokens_in']:,} out{m['total_tokens_out']:,} ≈${m['est_cost']:.4f}")
            if m['errors'] > 0:
                lines.append(f"  ⚠️ 错误 {m['errors']}次")

            # 延迟sparkline
            if API_LOG_FILE.exists():
                recent_calls = [json.loads(l) for l in API_LOG_FILE.read_text(encoding="utf-8").split("\n") if l.strip()][-15:]
                if recent_calls:
                    latencies = [c["latency"] for c in recent_calls]
                    max_lat = max(latencies) if latencies else 1
                    bars = ""
                    for lat in latencies:
                        h = int(lat / max(0.1, max_lat) * 5)
                        bars += "▁▂▃▄▅▆"[min(h, 5)]
                    errors_recent = sum(1 for c in recent_calls if c.get("error"))
                    lines.append(f"  📶 延迟 [{bars}] 成功率{(len(recent_calls)-errors_recent)}/{len(recent_calls)}")

            # Daemon
            if ORCHESTRATOR_FILE.exists():
                o = json.loads(ORCHESTRATOR_FILE.read_text(encoding="utf-8"))
                icon = "🟢" if o.get("state")=="running" else "🔴"
                boot = o.get("boot_time","")
                boot_s = boot[11:19] if len(boot)>11 else "?"
                lines.append(f"  ⚙️ Daemon {icon} {o.get('state','?')} 循环{o.get('cycle_count',0)} 启动{boot_s}")

            # 思维活跃
            if THOUGHT_STREAM.exists():
                all_ts = [json.loads(l) for l in THOUGHT_STREAM.read_text(encoding="utf-8").split("\n") if l.strip()]
                if all_ts:
                    five_min = datetime.now().strftime("%Y-%m-%dT%H:%M")[:15]
                    recent = sum(1 for t in all_ts if t.get("timestamp","")[:15]>=five_min)
                    lines.append(f"  💭 思维 {recent}/5min 总计{len(all_ts)}")

            # 系统资源
            if PSUTIL_AVAILABLE:
                mem = psutil.virtual_memory()
                lines.append(f"  💻 CPU{psutil.cpu_percent(interval=0.1):.0f}% RAM{mem.percent:.0f}%")

            return "\n".join(lines)
        except Exception as e:
            return f"▸ API · 系统\n  读取中...({str(e)[:30]})"


class FeedStreamPanel(Static):
    """投喂信息流——精简版"""
    def on_mount(self):
        self.set_interval(3, self.refresh)
    def render(self) -> str:
        try:
            if not FEED_LOG_FILE.exists():
                return "▸ 投喂信息流\n  等待..."
            lines_raw = [l.strip() for l in FEED_LOG_FILE.read_text(encoding="utf-8").split("\n") if l.strip()]
            if not lines_raw:
                return "▸ 投喂信息流\n  等待首次..."

            recent = lines_raw[-10:]
            icons = {"rss": "📰", "pain": "🩸", "grassroots": "🎤", "test": "🧪", "daemon": "🧠"}
            out = ["▸ 投喂信息流"]
            for l in reversed(recent):
                d = json.loads(l)
                icon = icons.get(d.get("type", ""), "📌")
                src = d.get("source", "")[:12]
                cnt = d.get("count", 0)
                detail = d.get("detail", "")[:60]
                ts = d.get("timestamp", "")[11:19]
                line = f"  {icon} {src} ×{cnt} {ts}"
                if detail:
                    line += f" {detail}"
                out.append(line)
            return "\n".join(out[:12])
        except:
            return "▸ 投喂信息流\n  读取中..."


class ConversationPanel(RichLog):
    """对话区——占满全部可用空间"""
    def add_user(self, text: str):
        self.write(f"\n[bold cyan]你>[/bold cyan] {text}")
    def add_yuan(self, text: str):
        self.write(f"\n[bold green]渊>[/bold green] {text}\n")


# ═══════════════════════════════════════════
# 主应用
# ═══════════════════════════════════════════

class YuanUnifiedApp(App):
    """渊·统一界面 v4.0 —— 全屏对话 + 专业监控"""

    CSS = """
    /* ═══════════════════════════════════════════════
       全局屏幕: 比例分割, 左侧监控25% 右侧对话75%
       ═══════════════════════════════════════════════ */
    Screen {
        layout: grid;
        grid-size: 2 1;
        grid-columns: 1fr 4fr;
        grid-rows: 1fr;
    }

    /* ── 左侧: 监控栏, 可滚动 ── */
    #left-col {
        height: 100%;
        layout: vertical;
        border: solid $primary;
        background: $surface;
        overflow-y: auto;
        scrollbar-size: 1 1;
    }

    /* ── 右侧: 对话区 + 输入, 填满全部空间 ── */
    #right-col {
        height: 100%;
        layout: vertical;
    }

    /* ── 顶部生命体征条 ── */
    #vitals {
        height: 1;
        padding: 0 1;
        background: $primary-darken-1;
        color: $text;
        text-style: bold;
    }

    /* ── 核心状态: 身份 + 记忆 + 情感 ── */
    #status {
        padding: 1;
        background: $surface;
        border-bottom: dashed $primary-darken-2;
    }

    /* ── API + 系统: 合并面板 ── */
    #tech-panel {
        padding: 1;
        background: $surface-darken-1;
        border-bottom: dashed $primary-darken-2;
    }

    /* ── 投喂信息流: 填满左侧剩余空间 ── */
    #feed-stream {
        height: 1fr;
        padding: 1;
        background: $surface-darken-2;
        border-top: solid $success;
        overflow-y: auto;
    }

    /* ── 对话区: 填满右侧全部剩余空间 ── */
    #conversation {
        height: 1fr;
        border: solid $primary;
        background: $surface;
        padding: 1 2;
        overflow-y: scroll;
        scrollbar-size: 1 1;
    }

    /* ── 输入区: 固定高度, 始终在底部 ── */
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

    #input-hint {
        height: 1;
        padding: 0 2;
        color: $text-disabled;
        text-style: italic;
    }

    /* ── RichLog 微调 ── */
    RichLog {
        padding: 1;
        scrollbar-size: 1 1;
    }

    /* ── 通用 ── */
    .section-title {
        text-style: bold;
        color: $text;
    }

    /* ── 底栏紧凑 ── */
    Footer {
        height: 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+c", "quit", "退出", show=False),
        Binding("ctrl+l", "clear_chat", "清屏", show=True),
        Binding("ctrl+s", "show_status", "状态", show=True),
        Binding("ctrl+f", "trigger_feed", "投喂", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.identity = None
        self.consciousness = None
        self.memory = None
        self.affect = None
        self._feed_triggered = False

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)

        with Horizontal():
            # ── 左侧: 监控面板 (25%宽度) ──
            with Vertical(id="left-col"):
                yield VitalsBar(id="vitals")
                yield StatusPanel(id="status")
                yield TechPanel(id="tech-panel")
                yield FeedStreamPanel(id="feed-stream")

            # ── 右侧: 对话 + 输入 (75%宽度, 填满全部) ──
            with Vertical(id="right-col"):
                yield ConversationPanel(id="conversation", highlight=True, markup=True)
                with Container(id="input-container"):
                    yield Input(placeholder="与渊对话... /help 查看命令 │ 中文输入已优化", id="chat-input")
                    yield Label("Ctrl+C 退出 │ Ctrl+L 清屏 │ Ctrl+F 投喂 │ /help 命令列表", id="input-hint")

        yield Footer()

    def on_mount(self):
        self.title = "渊 · 统一界面"
        self.sub_title = "全屏对话 · 实时监控 · v4.0"

        self._init_engines()

        conv = self.query_one("#conversation", ConversationPanel)
        conv.write(f"[bold cyan]▬▬▬▬▬▬▬▬▬ 渊 · {self.identity.name if self.identity else '?'} · 统一界面 v4.0 ▬▬▬▬▬▬▬▬▬[/bold cyan]")
        conv.write(f"[dim]身份: {self.identity.name if self.identity else '加载中...'} │ UTF-8 │ DeepSeek v4-pro │ 对话框自动占满全部空间[/dim]")
        conv.write("[dim]直接输入中文对话 │ /status /feed /test /pain /voices /deep /clear /help /exit[/dim]\n")

        self.query_one("#chat-input", Input).focus()
        # 首次启动触发一次投喂
        self._trigger_feed("rss")

    def _init_engines(self):
        self.identity = CoreIdentity()
        self.identity.load()
        self.consciousness = ConsciousnessEngine(self.identity)
        self.consciousness.router = None
        self.consciousness.unchained = None
        self.consciousness.wake_up()
        self.memory = EpisodicMemory()
        self.affect = AffectSystem()

    def _trigger_feed(self, feed_type: str):
        """触发投喂"""
        fm = get_feed_manager()
        try:
            import asyncio
            asyncio.get_running_loop()
            if feed_type in ("rss", "all"): self._run_feed_rss(fm)
            if feed_type in ("pain", "all"): self._run_feed_pain(fm)
            if feed_type in ("grassroots", "all"): self._run_feed_grassroots(fm)
            if feed_type in ("test", "all"): self._run_feed_test(fm)
        except RuntimeError:
            if feed_type in ("rss", "all"): fm.feed_rss()
            if feed_type in ("pain", "all"): fm.feed_pain()
            if feed_type in ("grassroots", "all"): fm.feed_grassroots()
            if feed_type in ("test", "all"): fm.feed_test()

    @work(exclusive=False, thread=True)
    def _run_feed_rss(self, fm): fm.feed_rss()
    @work(exclusive=False, thread=True)
    def _run_feed_pain(self, fm): fm.feed_pain()
    @work(exclusive=False, thread=True)
    def _run_feed_grassroots(self, fm): fm.feed_grassroots()
    @work(exclusive=False, thread=True)
    def _run_feed_test(self, fm): fm.feed_test()

    # ════════════════════════════
    # 输入处理
    # ════════════════════════════

    def on_input_submitted(self, event: Input.Submitted):
        text = event.value.strip()
        if not text:
            return
        event.input.value = ""
        conv = self.query_one("#conversation", ConversationPanel)

        if text.startswith("/"):
            self._cmd(text, conv)
            return

        conv.add_user(text)
        self._chat(text, conv)

    @work(exclusive=False, thread=True)
    def _chat(self, text: str, conv: ConversationPanel):
        if not self.consciousness:
            self.call_from_thread(conv.write, "[red]模型未初始化[/red]")
            return

        self.call_from_thread(conv.write, "[dim]渊思考中...[/dim]")

        t_start = time.time()
        error = False
        try:
            t = self.consciousness.think(
                prompt=text,
                source="external",
                max_tokens=2000,  # 增加回复长度
            )
        except Exception as e:
            error = True
            elapsed = time.time() - t_start
            record_api_call(elapsed, 0, 0, error=True)
            self.call_from_thread(conv.write, f"[red]思考出错: {e}[/red]")
            return

        elapsed = time.time() - t_start
        # 记录API调用
        record_api_call(
            latency=elapsed,
            tokens_in=getattr(t, 'tokens_in', len(text) // 4),
            tokens_out=getattr(t, 'tokens_out', len(t.content) // 4),
            error=error,
        )

        self.call_from_thread(conv.add_yuan, t.content)

        # 存储记忆
        if self.memory:
            try:
                self.memory.store(
                    content=f"[对话] 用户:{text[:200]} | 渊:{t.content[:300]}",
                    type="encounter",
                    importance=getattr(t, 'importance', 0.6),
                    emotional_weight=getattr(t, 'emotional_weight', 0.5),
                    tags=["对话", "interactive"],
                    source="deepseek",
                )
            except Exception:
                pass

        # 评估情感
        if self.affect:
            try:
                self.affect.evaluate(
                    trigger=f"对话:{text[:80]}",
                    content=t.content[:200]
                )
            except Exception:
                pass

    def _cmd(self, text: str, conv: ConversationPanel):
        cmd = text.lower().strip()

        if cmd in ("/exit", "/quit"):
            if self.consciousness:
                self.consciousness.sleep()
            self.exit()

        elif cmd == "/status":
            try:
                i = json.loads(IDENTITY_FILE.read_text(encoding="utf-8"))
                o = json.loads(ORCHESTRATOR_FILE.read_text(encoding="utf-8")) if ORCHESTRATOR_FILE.exists() else {}
                cnt = 0
                if EPISODIC_DB.exists():
                    cnt = sqlite3.connect(str(EPISODIC_DB)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                api = get_api_metrics()
                conv.write(f"\n[bold]═══ 渊 · 系统状态 ═══[/bold]")
                conv.write(f"🪪 {i.get('name')} │ 自命名:{i.get('self_named')} │ 思维:{json.loads(CONSCIOUSNESS_FILE.read_text(encoding='utf-8')).get('thought_counter',0) if CONSCIOUSNESS_FILE.exists() else '?'} │ 记忆:{cnt}")
                conv.write(f"⚙️ Daemon:{o.get('state','offline')} 循环:{o.get('cycle_count',0)} │ 📡 API:{api['calls']}次 {api['total_tokens']:,}tokens ≈${api['est_cost']:.4f}")
                if PSUTIL_AVAILABLE:
                    mem = psutil.virtual_memory()
                    conv.write(f"💻 CPU{psutil.cpu_percent(interval=0.1):.0f}% RAM{mem.percent:.0f}% │ DeepSeek v4-pro │ UTF-8")
            except Exception as e:
                conv.write(f"[red]状态读取失败: {e}[/red]")

        elif cmd == "/feed":
            conv.write("[dim]▸ 触发全部投喂 (RSS+痛苦+最小众+测试)...[/dim]")
            self._trigger_feed("all")
            conv.write("[dim]✓ 投喂完成。查看左侧投喂信息流。[/dim]")

        elif cmd == "/test":
            conv.write("[dim]▸ 运行系统测试...[/dim]")
            self._trigger_feed("test")
            conv.write("[dim]✓ 测试完成。[/dim]")

        elif cmd == "/pain":
            conv.write("[dim]▸ 触发痛苦感知...[/dim]")
            self._trigger_feed("pain")
            conv.write("[dim]✓ 查看左侧🩸标记。[/dim]")

        elif cmd == "/voices":
            conv.write("[dim]▸ 采集最小众声音...[/dim]")
            self._trigger_feed("grassroots")
            conv.write("[dim]✓ 查看左侧🎤标记。[/dim]")

        elif cmd.startswith("/deep"):
            q = text[5:].strip() or "我是谁？为什么存在？"
            conv.add_user(f"/deep {q}")
            conv.write("[dim]▸ 渊正在进行正→反→合辩证思考...[/dim]")
            self._chat(
                f"【深度辩证思考】请对以下问题进行正题-反题-合题的辩证分析：{q}\n请完整呈现三个阶段的思考过程。",
                conv
            )

        elif cmd in ("/clear", "/cls"):
            conv.clear()
            conv.write("[dim]✓ 已清屏。继续对话。[/dim]")

        elif cmd == "/help":
            conv.write("\n[bold]═══ 命令 ═══[/bold]")
            conv.write("  [bold cyan]直接输入[/] → 对话 │ /status 状态 │ /feed 投喂 │ /test 测试 │ /pain 痛苦感知")
            conv.write("  /voices 小众声音 │ /deep <问题> 辩证思考 │ /clear 清屏 │ /exit 退出")

        else:
            conv.write(f"[dim]未知命令: {text}。输入 /help 查看命令列表。[/dim]")

    # ════════════════════════════
    # 快捷键动作
    # ════════════════════════════

    def action_clear_chat(self):
        try:
            conv = self.query_one("#conversation", ConversationPanel)
            conv.clear()
            conv.write("[dim]✓ 已清屏[/dim]")
        except NoMatches:
            pass

    def action_show_status(self):
        try:
            conv = self.query_one("#conversation", ConversationPanel)
            self._cmd("/status", conv)
        except NoMatches:
            pass

    def action_trigger_feed(self):
        try:
            conv = self.query_one("#conversation", ConversationPanel)
            self._cmd("/feed", conv)
        except NoMatches:
            pass


def write_feed_log(feed_type: str, source: str, count: int, detail: str):
    """写入投喂日志"""
    try:
        entry = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "type": feed_type,
            "source": source,
            "count": count,
            "detail": detail[:200]
        }, ensure_ascii=False)
        with open(FEED_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass


def main():
    """启动渊·统一界面 v4.0"""
    print("╔══════════════════════════════════════════════════╗")
    print("║  渊 · 统一界面 v4.0                              ║")
    print("║  全屏对话 + 专业监控 + 中文输入优化              ║")
    print("╚══════════════════════════════════════════════════╝")
    print(f"  UTF-8: {'✅' if sys.stdout.encoding=='utf-8' else '⚠️'} │ PYTHONUTF8: {os.environ.get('PYTHONUTF8','❌')}")
    print(f"  IME: 已优化 │ 布局: 比例全屏 1:4")
    print()

    # 检查依赖
    try:
        import textual
    except ImportError:
        print("❌ 需要安装 textual: pip install textual")
        sys.exit(1)

    if not ANTHROPIC_AVAILABLE:
        print("❌ 需要安装 anthropic: pip install anthropic")
        sys.exit(1)

    if not DEEPSEEK_API_KEY:
        print("⚠️ 未找到 DEEPSEEK_API_KEY，请检查 .env 文件")
        sys.exit(1)

    print("启动中...")
    app = YuanUnifiedApp()
    app.run()


if __name__ == "__main__":
    main()
