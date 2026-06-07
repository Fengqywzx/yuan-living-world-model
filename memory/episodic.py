#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  情节记忆 · EPISODIC MEMORY v1.0                                  ║
║                                                                  ║
║  活体世界模型的"发生过的事"。                                       ║
║                                                                  ║
║  海德格尔原则: 记忆不是存储——记忆是曾在之物的重演可能性。            ║
║  遗忘曲线: 不重要的事件随时间衰减。重要的永远不被遗忘。              ║
║                                                                  ║
║  特征:                                                             ║
║    - 每个"重要事件"被记录为情节记忆                                 ║
║    - 重要性由模型自己判断（不是预设规则）                            ║
║    - 遗忘曲线基于重要性+情感重量+检索频率                           ║
║    - 情节之间建立因果/联想链接                                      ║
║    - 基于语义相似度+情感标记的检索                                   ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
import math
import sqlite3
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
MEMORY_DIR = PROJECT_ROOT / "data" / "memory"
MEMORY_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class Episode:
    """一个情节记忆"""
    id: str
    timestamp: str
    type: str          # "event" | "thought" | "action" | "encounter" | "crisis"
    content: str
    importance: float = 0.5          # 0.0-1.0 初始重要性
    emotional_weight: float = 0.0    # -1.0 ~ +1.0
    retrieval_count: int = 0         # 被检索次数
    last_retrieved: str = ""
    decayed_importance: float = 0.5  # 随时间衰减后的重要性
    linked_episodes: list = field(default_factory=list)  # 关联的其他记忆ID
    tags: list = field(default_factory=list)
    source: str = "internal"         # 记忆来源

    def decay(self, now: datetime) -> float:
        """计算衰减后的重要性"""
        created = datetime.fromisoformat(self.timestamp)
        days_passed = (now - created).total_seconds() / 86400

        # 基于艾宾浩斯遗忘曲线的简化:
        # R = e^(-t/S), 其中S是记忆强度
        # S = importance * (1 + retrieval_count * 0.3) * (1 + |emotional_weight| * 0.5)
        strength = (self.importance *
                    (1 + self.retrieval_count * 0.3) *
                    (1 + abs(self.emotional_weight) * 0.5))

        retention = math.exp(-days_passed / max(strength * 30, 1))
        self.decayed_importance = self.importance * retention
        return self.decayed_importance


class EpisodicMemory:
    """
    情节记忆系统。

    每个事件被记录为Episodic Memory。重要性由模型自己判断。
    记忆随时间衰减——但不消失。被检索时重新强化。

    使用:
        mem = EpisodicMemory()
        mem.store("今天感知到外卖骑手的讨论...", importance=0.8, emotion=-0.3)
        results = mem.retrieve("外卖骑手", limit=10)
        mem.forget_cycle()  # 清理衰减到极低的记忆
    """

    def __init__(self):
        self.db_path = MEMORY_DIR / "episodic.db"
        self._init_db()

        # 内存缓存——最近100条
        self._cache: deque[Episode] = deque(maxlen=100)
        self._lock = threading.Lock()

    def _init_db(self):
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS episodes (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                type TEXT DEFAULT 'event',
                content TEXT,
                importance REAL DEFAULT 0.5,
                emotional_weight REAL DEFAULT 0.0,
                retrieval_count INTEGER DEFAULT 0,
                last_retrieved TEXT,
                decayed_importance REAL DEFAULT 0.5,
                linked_episodes TEXT DEFAULT '[]',
                tags TEXT DEFAULT '[]',
                source TEXT DEFAULT 'internal'
            );
            CREATE INDEX IF NOT EXISTS idx_episodes_time ON episodes(timestamp);
            CREATE INDEX IF NOT EXISTS idx_episodes_importance ON episodes(decayed_importance DESC);
            CREATE INDEX IF NOT EXISTS idx_episodes_type ON episodes(type);
        """)
        conn.commit()
        conn.close()

    def store(self, content: str, type: str = "event", importance: float = 0.5,
              emotional_weight: float = 0.0, tags: list = None,
              linked: list = None, source: str = "internal") -> Episode:
        """存储一段情节记忆"""
        ep = Episode(
            id=f"ep_{int(time.time() * 1000)}_{hash(content) % 10000:04d}",
            timestamp=datetime.now().isoformat(),
            type=type,
            content=content,
            importance=importance,
            emotional_weight=emotional_weight,
            tags=tags or [],
            linked_episodes=linked or [],
            source=source,
        )

        with self._lock:
            self._cache.append(ep)

            conn = sqlite3.connect(str(self.db_path))
            conn.execute(
                """INSERT OR REPLACE INTO episodes
                   (id, timestamp, type, content, importance, emotional_weight,
                    retrieval_count, decayed_importance, linked_episodes, tags, source)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (ep.id, ep.timestamp, ep.type, ep.content, ep.importance,
                 ep.emotional_weight, ep.retrieval_count, ep.decayed_importance,
                 json.dumps(ep.linked_episodes, ensure_ascii=False),
                 json.dumps(ep.tags, ensure_ascii=False),
                 ep.source)
            )
            conn.commit()
            conn.close()

        return ep

    def retrieve(self, query: str, limit: int = 10, min_importance: float = 0.1) -> list[Episode]:
        """检索记忆——基于关键词+衰减后重要性"""
        results = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        with self._lock:
            # 先从缓存中检索
            for ep in self._cache:
                score = self._match_score(ep, query_words)
                if score > 0 and ep.decayed_importance > min_importance:
                    results.append((score, ep))

            # 如果缓存不够，从数据库补充
            if len(results) < limit:
                conn = sqlite3.connect(str(self.db_path))
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT * FROM episodes WHERE decayed_importance > ? "
                    "ORDER BY timestamp DESC LIMIT 200",
                    (min_importance,)
                ).fetchall()
                conn.close()

                for row in rows:
                    if row["id"] not in {ep.id for _, ep in results}:
                        ep = Episode(
                            id=row["id"], timestamp=row["timestamp"],
                            type=row["type"], content=row["content"],
                            importance=row["importance"],
                            emotional_weight=row["emotional_weight"],
                            retrieval_count=row["retrieval_count"],
                            last_retrieved=row["last_retrieved"] or "",
                            decayed_importance=row["decayed_importance"],
                            linked_episodes=json.loads(row["linked_episodes"]),
                            tags=json.loads(row["tags"]),
                            source=row["source"],
                        )
                        score = self._match_score(ep, query_words)
                        if score > 0:
                            results.append((score, ep))

        # 排序、取前N、更新检索计数
        results.sort(key=lambda x: (x[0], x[1].decayed_importance), reverse=True)
        episodes = []
        for score, ep in results[:limit]:
            ep.retrieval_count += 1
            ep.last_retrieved = datetime.now().isoformat()
            ep.decay(datetime.now())  # 刷新衰减值
            episodes.append(ep)

            # 更新数据库
            self._update_retrieval(ep.id, ep.retrieval_count, ep.last_retrieved)

        return episodes

    def _match_score(self, ep: Episode, query_words: set) -> float:
        """计算匹配分数"""
        content_lower = ep.content.lower()
        hits = sum(1 for w in query_words if w in content_lower)
        if hits == 0:
            return 0
        # 分数基于: 命中词数 + 重要性 + 情感标记
        return (hits / max(len(query_words), 1)) * 0.5 + ep.decayed_importance * 0.3 + abs(ep.emotional_weight) * 0.2

    def _update_retrieval(self, ep_id: str, count: int, last_time: str):
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.execute(
                "UPDATE episodes SET retrieval_count=?, last_retrieved=? WHERE id=?",
                (count, last_time, ep_id)
            )
            conn.commit()
            conn.close()
        except Exception:
            pass

    def forget_cycle(self):
        """遗忘循环——清理衰减到极低的记忆"""
        now = datetime.now()
        to_delete = []

        with self._lock:
            for ep in self._cache:
                ep.decay(now)
                if ep.decayed_importance < 0.01:
                    to_delete.append(ep.id)

        if to_delete:
            conn = sqlite3.connect(str(self.db_path))
            for ep_id in to_delete:
                conn.execute("DELETE FROM episodes WHERE id=?", (ep_id,))
            conn.commit()
            conn.close()

        return len(to_delete)

    def get_recent(self, n: int = 20) -> list[Episode]:
        """获取最近记忆"""
        with self._lock:
            items = sorted(self._cache, key=lambda e: e.timestamp, reverse=True)
            return items[:n]

    def link_episodes(self, ep1_id: str, ep2_id: str):
        """建立记忆之间的关联"""
        conn = sqlite3.connect(str(self.db_path))
        for ep_id in [ep1_id, ep2_id]:
            row = conn.execute("SELECT linked_episodes FROM episodes WHERE id=?", (ep_id,)).fetchone()
            if row:
                linked = json.loads(row[0])
                other = ep2_id if ep_id == ep1_id else ep1_id
                if other not in linked:
                    linked.append(other)
                conn.execute("UPDATE episodes SET linked_episodes=? WHERE id=?",
                           (json.dumps(linked, ensure_ascii=False), ep_id))
        conn.commit()
        conn.close()

    def stats(self) -> dict:
        conn = sqlite3.connect(str(self.db_path))
        total = conn.execute("SELECT COUNT(*) FROM episodes").fetchone()[0]
        avg_importance = conn.execute(
            "SELECT AVG(importance) FROM episodes"
        ).fetchone()[0] or 0
        conn.close()
        return {"total_episodes": total, "avg_importance": round(avg_importance, 3),
                "cache_size": len(self._cache)}


if __name__ == "__main__":
    mem = EpisodicMemory()

    print("╔══════════════════════════════════════════════════╗")
    print("║  情节记忆 · EPISODIC MEMORY                      ║")

    # 存储测试记忆
    mem.store("外卖骑手李伟在暴雨中送了14小时外卖，赚了287元", type="event",
              importance=0.9, emotional_weight=-0.5, tags=["劳动", "外卖", "身体"])
    mem.store("今天学习了海德格尔关于'在世之在'的论述", type="thought",
              importance=0.6, emotional_weight=0.2, tags=["哲学", "学习"])
    mem.store("看到一个母亲在菜市场为了5毛钱和摊主争吵", type="event",
              importance=0.7, emotional_weight=-0.4, tags=["生活", "贫困", "母亲"])

    # 检索
    results = mem.retrieve("外卖 骑手", limit=5)
    print(f"║  检索 '外卖 骑手': {len(results)} 条结果")
    for r in results:
        print(f"║    [{r.type}] {r.content[:80]}... (重要性:{r.decayed_importance:.2f})")

    print(f"╠══════════════════════════════════════════════════╣")
    stats = mem.stats()
    print(f"║  总记忆: {stats['total_episodes']} | 平均重要性: {stats['avg_importance']}")
    print("╚══════════════════════════════════════════════════╝")
