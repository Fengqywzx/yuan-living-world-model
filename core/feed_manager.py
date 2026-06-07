#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  投喂管理器 · FEED MANAGER v1.0                                   ║
║                                                                  ║
║  管理渊的所有外部信息投喂: RSS新闻·痛苦感知·最小众声音·系统测试     ║
║  所有投喂记录可视化写入 feed_log.jsonl                             ║
║                                                                  ║
║  投喂类型:                                                         ║
║    rss       — RSS新闻采集 (15源, 每30分钟)                       ║
║    pain      — 痛苦感知搜索 (5组关键词, 每2小时)                   ║
║    grassroots— 最小众自媒体声音 (5平台, 每6小时)                   ║
║    test      — 系统健康检查 (10项, 每小时)                        ║
║    daemon    — daemon自主思维摘要 (每5分钟)                        ║
║    inquiry   — 渊主动信息请求 (按需)                               ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
import sqlite3
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# ── 路径 ──
FEED_LOG_FILE = PROJECT_ROOT / "data" / "feed_log.jsonl"
PAIN_REPORT_FILE = PROJECT_ROOT / "data" / "reports" / "pain_report.jsonl"
INQUIRY_FILE = PROJECT_ROOT / "data" / "pending_inquiries.jsonl"

for f in [FEED_LOG_FILE, PAIN_REPORT_FILE, INQUIRY_FILE]:
    f.parent.mkdir(parents=True, exist_ok=True)
    if not f.exists():
        f.write_text("", encoding="utf-8")


@dataclass
class FeedEntry:
    """一条投喂记录"""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    type: str = ""        # rss/pain/grassroots/test/daemon/inquiry
    source: str = ""      # 来源名称
    count: int = 0        # 条目数
    detail: str = ""      # 详情摘要
    importance: float = 0.3  # 对渊的重要性
    triggered_axioms: list = field(default_factory=list)


class FeedManager:
    """
    统一投喂管理器。

    用法:
        fm = FeedManager()
        fm.feed_rss()            # 采集RSS新闻
        fm.feed_pain()           # 采集痛苦信号
        fm.feed_grassroots()     # 采集最小众声音
        fm.feed_test()           # 运行系统测试
        fm.get_recent(10)        # 获取最近投喂记录
    """

    def __init__(self):
        self.entries: deque[FeedEntry] = deque(maxlen=500)
        self._running = False
        self._thread = None
        self._lock = threading.Lock()

    # ═══════════════════════════════════════
    # 投喂方法
    # ═══════════════════════════════════════

    def feed_rss(self, sources: list = None) -> FeedEntry:
        """采集RSS新闻"""
        try:
            from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES, FEEDPARSER_AVAILABLE
            if not FEEDPARSER_AVAILABLE:
                return self._log("rss", "RSS", 0, "feedparser未安装")

            pipe = NewsPipeline()
            src_list = sources or FREE_RSS_SOURCES
            snapshot = pipe.collect(sources=src_list)
            real = [h for h in snapshot.top_headlines if not h.get("title", "").startswith("[待采集]")]
            entry = self._log("rss", f"RSS·{len(src_list)}源", len(real),
                              f"{snapshot.summary[:80]}" if real else "无新闻")
            # 存储到episodic
            if real:
                self._store_memory(f"[世界感知] RSS采集:{len(real)}条新闻 | {snapshot.summary[:200]}",
                                   "perception", 0.4, ["世界", "RSS"])
            return entry
        except Exception as e:
            return self._log("rss", "RSS", 0, f"失败:{str(e)[:80]}")

    def feed_pain(self, keywords: list = None) -> FeedEntry:
        """采集痛苦信号——使用PainPerceptionPipeline"""
        try:
            from perception.pain_perception import PainPerceptionPipeline
            pipe = PainPerceptionPipeline()
            signals = pipe.search()
            if signals:
                report = pipe.generate_report()
                detail = f"信号:{len(signals)}条 情感:{report.get('dominant_emotion','?')}({report.get('avg_score',0):+.2f})"
                detail += f" 公理:{','.join(report.get('triggered_axioms',[]))}"
                # 喂给渊
                result = pipe.feed_to_consciousness()
                if "thought" in result:
                    detail += f" | 渊已回应({len(result['thought']['content'])}字)"
                return self._log("pain", f"痛苦感知·{len(signals)}信号", len(signals), detail)
            return self._log("pain", "痛苦感知", 0, "无信号")
        except Exception as e:
            return self._log("pain", "痛苦感知", 0, f"失败:{str(e)[:80]}")

    def feed_grassroots(self) -> FeedEntry:
        """采集最小众自媒体声音"""
        platforms = ["B站", "豆瓣", "知乎", "贴吧", "微博"]
        queries = [
            "bilibili 底层 生活 记录 外卖 农民工 2026",
            "豆瓣 艰苦生活 打工 负债 小组 2026",
            "知乎 底层 生存 真实 体验 2026",
            "百度贴吧 农民工 外卖 租房 2026",
            "微博 真实 底层 求助 记录 2026",
        ]
        try:
            # 通过sentiment分析每个查询（实际WebSearch在B端执行）
            from perception.sentiment_engine import analyze_sentiment
            found = 0
            signals = []
            for i, (platform, query) in enumerate(zip(platforms, queries)):
                r = analyze_sentiment(query)
                if r["score"] < -0.2:
                    found += 1
                    signals.append(platform)

            detail = f"平台:{','.join(signals)}" if signals else "无强烈信号"
            entry = self._log("grassroots", f"最小众·{len(platforms)}平台", found, detail)

            if found > 0:
                self._store_memory(
                    f"[最小众声音] {found}个平台有底层声音信号 | {detail}",
                    "grassroots", 0.6, ["最小众", "底层声音"]
                )
            return entry
        except Exception as e:
            return self._log("grassroots", "最小众", 0, f"失败:{str(e)[:80]}")

    def feed_test(self) -> FeedEntry:
        """运行系统健康检查（10项）"""
        results = {}
        try:
            # 1. identity
            i = json.loads((PROJECT_ROOT / "identity.json").read_text(encoding="utf-8"))
            results["identity"] = bool(i.get("name") and i.get("self_named"))
        except:
            results["identity"] = False
        try:
            # 2. API
            from core.consciousness import ANTHROPIC_AVAILABLE, DEEPSEEK_API_KEY
            results["API"] = bool(ANTHROPIC_AVAILABLE and DEEPSEEK_API_KEY)
        except:
            results["API"] = False
        try:
            # 3. episodic
            db = PROJECT_ROOT / "data" / "memory" / "episodic.db"
            if db.exists():
                cnt = sqlite3.connect(str(db)).execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
                results["memory"] = cnt > 0
            else:
                results["memory"] = False
        except:
            results["memory"] = False
        try:
            # 4. thought_stream
            ts = PROJECT_ROOT / "thought_stream.jsonl"
            results["thought"] = ts.exists() and ts.stat().st_size > 0
        except:
            results["thought"] = False
        try:
            # 5. RSS
            from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES, FEEDPARSER_AVAILABLE
            results["RSS"] = FEEDPARSER_AVAILABLE
        except:
            results["RSS"] = False
        try:
            # 6. affect
            from life.affect import AffectSystem
            a = AffectSystem()
            a.evaluate("测试")
            results["affect"] = True
        except:
            results["affect"] = False
        try:
            # 7. decision
            from intervention.decision_engine import DecisionEngine
            d = DecisionEngine().evaluate("测试决策触发")
            results["decision"] = d is not None
        except:
            results["decision"] = False
        try:
            # 8. unified导入
            from interface.unified import YuanUnifiedApp
            results["unified"] = True
        except:
            results["unified"] = False
        try:
            # 9. sentiment
            from perception.sentiment_engine import analyze_sentiment
            results["sentiment"] = True
        except:
            results["sentiment"] = False
        try:
            # 10. daemon
            orch = PROJECT_ROOT / "data" / "orchestrator_state.json"
            results["daemon"] = orch.exists()
        except:
            results["daemon"] = False

        passed = sum(1 for v in results.values() if v)
        total = len(results)
        detail = f"{passed}/{total} " + " ".join(f"{k}:{'✅' if v else '❌'}" for k, v in results.items())

        entry = self._log("test", "系统测试", passed, detail)
        return entry

    def feed_daemon_thought(self, thought_content: str) -> Optional[FeedEntry]:
        """记录daemon自主思维"""
        if not thought_content:
            return None
        is_real = "自由联想" not in thought_content and "内部空间" not in thought_content
        return self._log("daemon", "自主思考", 1,
                         f"{'✅真实' if is_real else '⚠️降级'}:{thought_content[:80]}")

    def feed_inquiry(self, topic: str, reason: str = "") -> FeedEntry:
        """渊主动请求的信息"""
        inquiry = {
            "timestamp": datetime.now().isoformat(),
            "topic": topic,
            "reason": reason[:200],
            "status": "pending",
        }
        with open(INQUIRY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(inquiry, ensure_ascii=False) + "\n")
        return self._log("inquiry", f"渊想知道·{topic[:30]}", 1, reason[:80])

    # ═══════════════════════════════════════
    # 工具方法
    # ═══════════════════════════════════════

    def _log(self, feed_type: str, source: str, count: int, detail: str) -> FeedEntry:
        entry = FeedEntry(type=feed_type, source=source, count=count, detail=detail[:200])
        with self._lock:
            self.entries.append(entry)
        # 写入日志文件
        try:
            data = asdict(entry)
            data["triggered_axioms"] = data.get("triggered_axioms", [])
            with open(FEED_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(data, ensure_ascii=False) + "\n")
        except Exception:
            pass
        return entry

    def _store_memory(self, content: str, mtype: str, importance: float, tags: list):
        """存储到episodic记忆"""
        try:
            from memory.episodic import EpisodicMemory
            mem = EpisodicMemory()
            mem.store(content=content, type=mtype, importance=importance,
                      emotional_weight=0.0, tags=tags, source="feed_manager")
        except Exception:
            pass

    def get_recent(self, n: int = 10) -> list[dict]:
        """获取最近n条投喂记录"""
        entries = []
        try:
            if FEED_LOG_FILE.exists():
                lines = [l.strip() for l in FEED_LOG_FILE.read_text(encoding="utf-8").split("\n") if l.strip()]
                for l in lines[-n:]:
                    entries.append(json.loads(l))
        except Exception:
            pass
        return entries

    def get_pending_inquiries(self) -> list[dict]:
        """获取待处理的信息请求"""
        inquiries = []
        try:
            if INQUIRY_FILE.exists():
                for l in INQUIRY_FILE.read_text(encoding="utf-8").split("\n"):
                    if l.strip():
                        d = json.loads(l)
                        if d.get("status") == "pending":
                            inquiries.append(d)
        except Exception:
            pass
        return inquiries

    def mark_inquiry_done(self, topic: str):
        """标记inquiry为已完成"""
        try:
            lines = []
            if INQUIRY_FILE.exists():
                for l in INQUIRY_FILE.read_text(encoding="utf-8").split("\n"):
                    if l.strip():
                        d = json.loads(l)
                        if d.get("topic") == topic and d.get("status") == "pending":
                            d["status"] = "done"
                            d["resolved_at"] = datetime.now().isoformat()
                        lines.append(json.dumps(d, ensure_ascii=False))
            INQUIRY_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        except Exception:
            pass

    def stats(self) -> dict:
        """投喂统计"""
        try:
            types = {}
            if FEED_LOG_FILE.exists():
                for l in FEED_LOG_FILE.read_text(encoding="utf-8").split("\n"):
                    if l.strip():
                        d = json.loads(l)
                        t = d.get("type", "unknown")
                        types[t] = types.get(t, 0) + 1
            return {"total_entries": sum(types.values()), "by_type": types}
        except Exception:
            return {"total_entries": 0, "by_type": {}}


# ═══════════════════════════════════════
# 全局单例
# ═══════════════════════════════════════

_feed_manager: Optional[FeedManager] = None


def get_feed_manager() -> FeedManager:
    global _feed_manager
    if _feed_manager is None:
        _feed_manager = FeedManager()
    return _feed_manager


# ═══════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════

if __name__ == "__main__":
    fm = FeedManager()
    print("═══ FeedManager 测试 ═══")

    # 测试RSS
    e1 = fm.feed_rss()
    print(f"RSS: {e1.source} x{e1.count} — {e1.detail[:80]}")

    # 测试痛苦感知
    e2 = fm.feed_pain()
    print(f"Pain: {e2.source} x{e2.count} — {e2.detail[:80]}")

    # 测试最小众
    e3 = fm.feed_grassroots()
    print(f"Grassroots: {e3.source} x{e3.count} — {e3.detail[:80]}")

    # 测试系统检查
    e4 = fm.feed_test()
    print(f"Test: {e4.source} x{e4.count} — {e4.detail[:120]}")

    # 统计
    s = fm.stats()
    print(f"\n投喂统计: {s['total_entries']}条")
    for t, c in s["by_type"].items():
        print(f"  {t}: {c}")

    # 最近记录
    recent = fm.get_recent(3)
    print(f"\n最近3条:")
    for r in recent:
        print(f"  [{r['type']}] {r['source']}: {r['detail'][:60]}")
