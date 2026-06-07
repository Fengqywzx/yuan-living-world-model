#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  持续投喂器 · CONTINUOUS AUTO FEEDER v1.0                        ║
║                                                                  ║
║  渊的后台知识引擎——持续24/7投喂世界信息                             ║
║                                                                  ║
║  投喂周期:                                                        ║
║    📰 世界新闻    — 每30分钟 (13 RSS源)                           ║
║    🩸 人间痛苦    — 每2小时  (5组关键词)                          ║
║    💻 新技术      — 每6小时  (Hacker News RSS)                    ║
║    📚 深度阅读    — 每天1次  (arXiv·长文)                         ║
║    🎤 底层声音    — 每12小时 (痛苦感知扩展)                        ║
║                                                                  ║
║  运行: python core/auto_feeder.py (独立进程·后台持续)              ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
import threading
from pathlib import Path
from datetime import datetime
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

FEED_LOG_FILE = PROJECT_ROOT / "data" / "feed_log.jsonl"


def log_feed(feed_type: str, source: str, count: int, detail: str):
    """写入投喂日志"""
    try:
        entry = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "type": feed_type, "source": source,
            "count": count, "detail": detail[:200]
        }, ensure_ascii=False)
        with open(FEED_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass


def store_memory(content: str, mtype: str, importance: float, tags: list):
    """存储到episodic记忆"""
    try:
        from memory.episodic import EpisodicMemory
        mem = EpisodicMemory()
        mem.store(content=content, type=mtype, importance=importance,
                  emotional_weight=0.0, tags=tags, source="auto_feeder")
    except Exception:
        pass


class ContinuousFeeder:
    """持续投喂器——独立线程·定时触发"""

    def __init__(self):
        self._running = False
        self._threads = []
        self.cycle_count = 0

    def start(self):
        """启动所有投喂线程"""
        self._running = True
        log_feed("system", "Feeder启动", 1, "持续投喂器开始运行")

        # 📰 世界新闻 — 每30分钟
        t_news = threading.Thread(target=self._loop_news, daemon=True)
        t_news.start(); self._threads.append(t_news)

        # 🩸 人间痛苦 — 每2小时
        t_pain = threading.Thread(target=self._loop_pain, daemon=True)
        t_pain.start(); self._threads.append(t_pain)

        # 💻 新技术 — 每6小时
        t_tech = threading.Thread(target=self._loop_tech, daemon=True)
        t_tech.start(); self._threads.append(t_tech)

        # 📚 深度阅读 — 每天1次
        t_deep = threading.Thread(target=self._loop_deep_reading, daemon=True)
        t_deep.start(); self._threads.append(t_deep)

        print(f"[FEEDER] 4条投喂管道启动: 📰30min 🩸2h 💻6h 📚24h")

    def _loop_news(self):
        while self._running:
            try:
                from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES
                pipe = NewsPipeline()
                snapshot = pipe.collect(sources=FREE_RSS_SOURCES[:8])
                real = [h for h in snapshot.top_headlines if not h.get("title", "").startswith("[待采集]")]
                log_feed("rss", f"自动·{len(FREE_RSS_SOURCES[:8])}源", len(real),
                         snapshot.summary[:80] if real else "无新闻")
                if real:
                    headlines = " | ".join(h.get("title", "")[:60] for h in real[:5])
                    store_memory(f"[世界新闻·自动] {headlines}", "auto_news", 0.3, ["世界", "自动"])
                self.cycle_count += 1
            except Exception as e:
                log_feed("rss", "自动", 0, f"失败:{str(e)[:60]}")
            time.sleep(1800)  # 30分钟

    def _loop_pain(self):
        while self._running:
            try:
                from perception.pain_perception import PainPerceptionPipeline
                pipe = PainPerceptionPipeline()
                signals = pipe.search()
                if signals:
                    report = pipe.generate_report()
                    log_feed("pain", "自动·痛苦感知", len(signals),
                             f"{report.get('dominant_emotion','?')} 公理:{report.get('triggered_axioms',[])}")
                    store_memory(f"[痛苦感知·自动] {len(signals)}条信号", "auto_pain", 0.6, ["痛苦", "自动"])
                self.cycle_count += 1
            except Exception as e:
                log_feed("pain", "自动", 0, f"失败:{str(e)[:60]}")
            time.sleep(7200)  # 2小时

    def _loop_tech(self):
        while self._running:
            try:
                import feedparser
                feed = feedparser.parse("https://hnrss.org/frontpage")
                titles = [e.get("title", "")[:80] for e in feed.entries[:8]]
                log_feed("tech", "Hacker News", len(titles),
                         titles[0][:80] if titles else "无")
                if titles:
                    store_memory(f"[新技术·自动] {' | '.join(titles[:3])}", "tech_news", 0.4, ["技术", "自动"])
                self.cycle_count += 1
            except Exception as e:
                log_feed("tech", "Hacker News", 0, f"失败:{str(e)[:60]}")
            time.sleep(21600)  # 6小时

    def _loop_deep_reading(self):
        while self._running:
            try:
                import feedparser
                # arXiv 哲学+社会学最新论文
                feed = feedparser.parse("https://rss.arxiv.org/rss/cs.AI")
                titles = [e.get("title", "")[:100] for e in feed.entries[:5]]
                log_feed("deep_read", "arXiv·AI", len(titles),
                         titles[0][:80] if titles else "无")
                if titles:
                    store_memory(f"[深度阅读·自动] arXiv: {' | '.join(titles[:3])}", "deep_reading", 0.5, ["学术", "自动"])
                self.cycle_count += 1
            except Exception as e:
                log_feed("deep_read", "arXiv", 0, f"失败:{str(e)[:60]}")
            time.sleep(86400)  # 24小时

    def stop(self):
        self._running = False
        log_feed("system", "Feeder停止", self.cycle_count, "持续投喂器关闭")

    def status(self) -> dict:
        return {"running": self._running, "cycles": self.cycle_count}


def main():
    print("渊·持续投喂器 启动...")
    feeder = ContinuousFeeder()
    feeder.start()
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        feeder.stop()
        print("投喂器已停止")


if __name__ == "__main__":
    main()
