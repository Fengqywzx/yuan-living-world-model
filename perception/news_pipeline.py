#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  新闻感知管道 · NEWS PIPELINE v1.0                                ║
║                                                                  ║
║  活体世界模型的"眼睛"——持续采集全球新闻，形成世界状态快照。         ║
║                                                                  ║
║  中文源: 澎湃·参考消息·财联社·华尔街见闻                             ║
║  英文源: Reuters·AP News·BBC·The Guardian                        ║
║                                                                  ║
║  频率: 每30分钟自动采集                                           ║
║  输出: 每小时"世界状态快照" (World State Snapshot)                 ║
║                                                                  ║
║  MCP工具: mcp__web-search, mcp__firecrawl, mcp__news-china       ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
import hashlib
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import defaultdict, deque
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import feedparser
    FEEDPARSER_AVAILABLE = True
except ImportError:
    FEEDPARSER_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "perception"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════
# 新闻源注册表
# ═══════════════════════════════════════════════════════

# 免费RSS源——无需API Key，daemon可直接采集
FREE_RSS_SOURCES = [
    {
        "name": "Google News World",
        "rss_url": "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en",
        "type": "rss",
        "priority": 1,
        "focus": ["world"],
        "language": "en",
        "max_items": 15,
    },
    {
        "name": "BBC World",
        "rss_url": "https://feeds.bbci.co.uk/news/world/rss.xml",
        "type": "rss",
        "priority": 1,
        "focus": ["world", "international"],
        "language": "en",
        "max_items": 10,
    },
    {
        "name": "Reuters",
        "rss_url": "https://news.google.com/rss/search?q=site:reuters.com+world&hl=en-US&gl=US&ceid=US:en",
        "type": "rss",
        "priority": 2,
        "focus": ["world", "business"],
        "language": "en",
        "max_items": 10,
    },
    {
        "name": "Google News China",
        "rss_url": "https://news.google.com/rss?hl=zh-CN&gl=CN&ceid=CN:zh-Hans",
        "type": "rss",
        "priority": 1,
        "focus": ["中国", "社会"],
        "language": "zh",
        "max_items": 10,
    },
    {
        "name": "Al Jazeera", "rss_url": "https://www.aljazeera.com/xml/rss/all.xml",
        "type": "rss", "priority": 1, "focus": ["world", "middle_east"], "language": "en", "max_items": 10,
    },
    {
        "name": "DW", "rss_url": "https://rss.dw.com/rdf/rss-en-all",
        "type": "rss", "priority": 2, "focus": ["world", "europe"], "language": "en", "max_items": 10,
    },
    {
        "name": "France24", "rss_url": "https://www.france24.com/en/rss",
        "type": "rss", "priority": 2, "focus": ["world", "europe"], "language": "en", "max_items": 10,
    },
    {
        "name": "The Guardian", "rss_url": "https://www.theguardian.com/world/rss",
        "type": "rss", "priority": 1, "focus": ["world", "analysis"], "language": "en", "max_items": 10,
    },
    {
        "name": "UN News", "rss_url": "https://news.un.org/feed/subscribe/en/news/all/rss.xml",
        "type": "rss", "priority": 1, "focus": ["world", "humanitarian"], "language": "en", "max_items": 10,
    },
    {
        "name": "Hacker News", "rss_url": "https://hnrss.org/frontpage",
        "type": "rss", "priority": 3, "focus": ["tech", "science"], "language": "en", "max_items": 5,
    },
    {
        "name": "半岛 English", "rss_url": "https://www.aljazeera.com/xml/rss/all.xml",
        "type": "rss", "priority": 2, "focus": ["middle_east", "world"], "language": "en", "max_items": 10,
    },
    {
        "name": "新华网英文", "rss_url": "http://www.xinhuanet.com/english/rss/worldrss.xml",
        "type": "rss", "priority": 2, "focus": ["china", "world"], "language": "en", "max_items": 10,
    },
    {
        "name": "CNBC Top News", "rss_url": "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        "type": "rss", "priority": 3, "focus": ["business", "finance"], "language": "en", "max_items": 10,
    },
]

CHINESE_SOURCES = [
    {
        "name": "澎湃新闻",
        "url": "https://www.thepaper.cn",
        "type": "web",
        "priority": 1,
        "focus": ["社会", "时政", "财经", "民生"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:thepaper.cn 今日要闻",
    },
    {
        "name": "参考消息",
        "url": "https://www.cankaoxiaoxi.com",
        "type": "web",
        "priority": 1,
        "focus": ["国际", "时政"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:cankaoxiaoxi.com 国际新闻",
    },
    {
        "name": "财联社",
        "url": "https://www.cls.cn",
        "type": "web",
        "priority": 2,
        "focus": ["财经", "金融", "股市"],
        "mcp_tool": "mcp__news-china",
        "query_template": "财联社 今日快讯",
    },
    {
        "name": "华尔街见闻",
        "url": "https://wallstreetcn.com",
        "type": "web",
        "priority": 2,
        "focus": ["财经", "全球市场"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:wallstreetcn.com 今日",
    },
    {
        "name": "微博热搜",
        "url": "https://weibo.com/hot",
        "type": "social",
        "priority": 3,
        "focus": ["社会热点", "民生"],
        "mcp_tool": "mcp__news-china",
        "query_template": "微博热搜榜 今日",
    },
]

ENGLISH_SOURCES = [
    {
        "name": "Reuters",
        "url": "https://www.reuters.com",
        "type": "web",
        "priority": 1,
        "focus": ["world", "business", "politics"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:reuters.com world news today",
    },
    {
        "name": "AP News",
        "url": "https://apnews.com",
        "type": "web",
        "priority": 1,
        "focus": ["world", "politics", "breaking"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:apnews.com breaking news",
    },
    {
        "name": "BBC News",
        "url": "https://www.bbc.com/news",
        "type": "web",
        "priority": 2,
        "focus": ["world", "international"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:bbc.com/news world headlines",
    },
    {
        "name": "The Guardian",
        "url": "https://www.theguardian.com",
        "type": "web",
        "priority": 3,
        "focus": ["world", "opinion", "analysis"],
        "mcp_tool": "mcp__web-search",
        "query_template": "site:theguardian.com international news",
    },
]


# ═══════════════════════════════════════════════════════
# 数据结构
# ═══════════════════════════════════════════════════════

@dataclass
class NewsItem:
    """一条新闻"""
    id: str
    title: str
    source: str          # 新闻来源
    language: str        # "zh" | "en"
    url: str = ""
    summary: str = ""
    category: str = ""   # "politics" | "economy" | "society" | "tech" | "world"
    published_at: str = ""
    collected_at: str = field(default_factory=lambda: datetime.now().isoformat())
    relevance_score: float = 0.5  # 与核心驱动力的相关度
    sentiment: float = 0.0        # -1(负面) ~ +1(正面)


@dataclass
class WorldSnapshot:
    """世界状态快照"""
    id: str
    timestamp: str
    period: str           # "2026-06-06_14:00"
    top_headlines: list[dict]
    event_clusters: list[dict]   # 聚类后的事件
    source_stats: dict           # 各来源的采集统计
    summary: str                 # 模型对此快照的解读


class NewsPipeline:
    """
    新闻感知管道。

    每30分钟:
    1. 并行采集所有新闻源
    2. 语义去重（基于标题相似度）
    3. 事件聚类（相关新闻归并）
    4. 生成世界状态快照
    5. 持久化到data/perception/

    使用方式:
        pipeline = NewsPipeline()
        snapshot = pipeline.collect()           # 单次采集
        pipeline.start_periodic(interval=1800)  # 每30分钟自动
    """

    def __init__(self):
        self.data_dir = DATA_DIR
        self.snapshots_file = self.data_dir / "world_snapshots.jsonl"
        self.raw_news_file = self.data_dir / "raw_news.jsonl"

        # 内存缓存
        self.recent_items: deque[NewsItem] = deque(maxlen=500)
        self.snapshots: deque[WorldSnapshot] = deque(maxlen=168)  # 保留一周(每小时一个)

        # 去重哈希集
        self._seen_hashes: set = set()

        # 后台线程
        self._running = False
        self._thread = None
        self._executor = ThreadPoolExecutor(max_workers=6, thread_name_prefix="news-")

    # ═══════════════════════════════════════════════════════
    # 采集
    # ═══════════════════════════════════════════════════════

    def collect(self, sources: list = None) -> WorldSnapshot:
        """
        执行一次完整采集。

        返回: WorldSnapshot
        """
        if sources is None:
            # 优先使用免费RSS源，其次MCP源
            sources = FREE_RSS_SOURCES + CHINESE_SOURCES + ENGLISH_SOURCES

        print(f"[NEWS] 🔍 开始采集 {len(sources)} 个新闻源...")
        t0 = time.time()

        # 并行采集
        all_items = []
        futures = {
            self._executor.submit(self._collect_source, src): src
            for src in sources
        }

        for future in as_completed(futures):
            src = futures[future]
            try:
                items = future.result(timeout=30)
                all_items.extend(items)
                print(f"[NEWS]   {src['name']}: {len(items)} 条")
            except Exception as e:
                print(f"[NEWS]   {src['name']}: ⚠️ 失败 ({e})")

        # 去重
        unique_items = self._deduplicate(all_items)
        print(f"[NEWS]   去重: {len(all_items)} → {len(unique_items)}")

        # 存储
        for item in unique_items:
            self.recent_items.append(item)
            self._save_raw(item)

        # 聚类
        clusters = self._cluster_events(unique_items)

        # 生成快照
        snapshot = WorldSnapshot(
            id=f"snap_{int(time.time())}",
            timestamp=datetime.now().isoformat(),
            period=datetime.now().strftime("%Y-%m-%d_%H:00"),
            top_headlines=[asdict(item) for item in unique_items[:10]],
            event_clusters=clusters,
            source_stats=self._source_stats(unique_items),
            summary=self._generate_snapshot_summary(unique_items, clusters),
        )

        self.snapshots.append(snapshot)
        self._save_snapshot(snapshot)

        elapsed = time.time() - t0
        print(f"[NEWS] ✅ 采集完成 ({elapsed:.1f}s) — {len(unique_items)}条新闻, "
              f"{len(clusters)}个事件集群")

        return snapshot

    def _collect_source(self, source: dict) -> list[NewsItem]:
        """采集单个新闻源。"""
        # 如果有RSS URL，使用真实RSS采集
        if source.get("rss_url") and FEEDPARSER_AVAILABLE:
            return self._collect_rss(source)

        items = []
        try:
            query = source["query_template"]
            search_intent = {
                "source": source["name"],
                "query": query,
                "mcp_tool": source["mcp_tool"],
                "timestamp": datetime.now().isoformat(),
                "categories": source.get("focus", []),
            }
            item = NewsItem(
                id=self._make_id(f"{source['name']}_{query}"),
                title=f"[待采集] {source['name']}: {query}",
                source=source["name"],
                language="zh" if source in CHINESE_SOURCES else "en",
                category=source.get("focus", [""])[0] if source.get("focus") else "",
                collected_at=datetime.now().isoformat(),
            )
            items.append(item)
        except Exception as e:
            print(f"[NEWS] {source['name']} 采集异常: {e}")
        return items

    def _collect_rss(self, source: dict) -> list[NewsItem]:
        """通过RSS/Atom feed采集真实新闻（无需API Key）"""
        items = []
        try:
            feed = feedparser.parse(source["rss_url"])
            for entry in feed.entries[:source.get("max_items", 10)]:
                title = entry.get("title", "").strip()
                if not title:
                    continue
                link = entry.get("link", "")
                published = entry.get("published", entry.get("updated", ""))
                summary = entry.get("summary", entry.get("description", ""))
                # 清理HTML标签
                import re
                summary = re.sub(r'<[^>]+>', '', summary)[:300] if summary else ""

                item = NewsItem(
                    id=self._make_id(f"{source['name']}_{title}"),
                    title=title,
                    url=link,
                    source=source["name"],
                    summary=summary,
                    language=source.get("language", "en"),
                    category=source.get("focus", [""])[0] if source.get("focus") else "",
                    published_at=published,
                    collected_at=datetime.now().isoformat(),
                )
                items.append(item)
            print(f"[NEWS]   RSS·{source['name']}: {len(items)} 条")
        except Exception as e:
            print(f"[NEWS]   RSS·{source['name']}: ⚠️ {e}")
        return items

    # ═══════════════════════════════════════════════════════
    # 处理
    # ═══════════════════════════════════════════════════════

    def _deduplicate(self, items: list[NewsItem]) -> list[NewsItem]:
        """基于标题simhash去重"""
        unique = []
        for item in items:
            h = self._simhash(item.title)
            if h not in self._seen_hashes:
                self._seen_hashes.add(h)
                unique.append(item)
                # 限制哈希集大小
                if len(self._seen_hashes) > 10000:
                    self._seen_hashes.clear()
        return unique

    def _simhash(self, text: str) -> int:
        """简单simhash——基于字符级bigram"""
        text = text.lower().strip()
        if len(text) < 4:
            return hash(text)
        # 简化的simhash
        v = [0] * 64
        for i in range(len(text) - 1):
            h = hash(text[i:i+2])
            for j in range(64):
                if h & (1 << j):
                    v[j] += 1
                else:
                    v[j] -= 1
        result = 0
        for j in range(64):
            if v[j] > 0:
                result |= (1 << j)
        return result

    def _cluster_events(self, items: list[NewsItem]) -> list[dict]:
        """简单事件聚类——基于标题重叠关键词"""
        if len(items) < 2:
            return []

        # 提取关键词
        all_keywords = defaultdict(list)
        for item in items:
            words = set(item.title.lower().split())
            for w in words:
                if len(w) > 2:  # 过滤太短的词
                    all_keywords[w].append(item.id)

        # 找共享≥3个关键词的新闻对
        clusters = []
        seen_ids = set()

        for item in items:
            if item.id in seen_ids:
                continue
            cluster = [item]
            seen_ids.add(item.id)

            for other in items:
                if other.id in seen_ids:
                    continue
                shared = sum(1 for w in item.title.lower().split()
                           if w in other.title.lower() and len(w) > 2)
                if shared >= 3:
                    cluster.append(other)
                    seen_ids.add(other.id)

            if len(cluster) >= 2:
                clusters.append({
                    "topic": cluster[0].title[:80],
                    "size": len(cluster),
                    "items": [asdict(i) for i in cluster],
                })

        return clusters

    def _source_stats(self, items: list[NewsItem]) -> dict:
        """统计各来源"""
        stats = defaultdict(lambda: {"total": 0, "categories": defaultdict(int)})
        for item in items:
            stats[item.source]["total"] += 1
            stats[item.source]["categories"][item.category] += 1
        return dict(stats)

    def _generate_snapshot_summary(self, items: list[NewsItem],
                                   clusters: list[dict]) -> str:
        """生成快照摘要"""
        total = len(items)
        zh_count = sum(1 for i in items if i.language == "zh")
        en_count = total - zh_count
        cluster_count = len(clusters)

        # 按类别统计
        cats = defaultdict(int)
        for item in items:
            if item.category:
                cats[item.category] += 1
        top_cats = sorted(cats.items(), key=lambda x: x[1], reverse=True)[:3]

        return (
            f"世界状态快照 — {total}条新闻 (中文:{zh_count} 英文:{en_count})\n"
            f"{cluster_count}个事件集群\n"
            f"主要领域: {', '.join(f'{c}({n})' for c, n in top_cats)}"
        )

    # ═══════════════════════════════════════════════════════
    # 周期性运行
    # ═══════════════════════════════════════════════════════

    def start_periodic(self, interval: float = 1800):
        """启动周期性采集"""
        self._running = True

        def _loop():
            print(f"[NEWS] 🔄 周期性采集启动 (间隔: {interval}s)")
            while self._running:
                try:
                    self.collect()
                except Exception as e:
                    print(f"[NEWS] 采集异常: {e}")
                time.sleep(interval)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """停止周期性采集"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)

    # ═══════════════════════════════════════════════════════
    # 查询
    # ═══════════════════════════════════════════════════════

    def get_latest_snapshot(self) -> Optional[WorldSnapshot]:
        """获取最新快照"""
        return self.snapshots[-1] if self.snapshots else None

    def get_headlines(self, n: int = 10, language: str = None) -> list[NewsItem]:
        """获取最新头条"""
        items = list(self.recent_items)
        if language:
            items = [i for i in items if i.language == language]
        return sorted(items, key=lambda i: i.collected_at, reverse=True)[:n]

    def get_trending_topics(self, hours: int = 6) -> list[str]:
        """获取趋势话题"""
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = [i for i in self.recent_items
                  if datetime.fromisoformat(i.collected_at) > cutoff]
        # 简单词频统计
        word_counts = defaultdict(int)
        for item in recent:
            for word in item.title.lower().split():
                if len(word) > 2:
                    word_counts[word] += 1
        return [w for w, c in sorted(word_counts.items(),
                                     key=lambda x: x[1], reverse=True)[:20]]

    # ═══════════════════════════════════════════════════════
    # 持久化
    # ═══════════════════════════════════════════════════════

    def _save_raw(self, item: NewsItem):
        try:
            with open(self.raw_news_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(item), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def _save_snapshot(self, snapshot: WorldSnapshot):
        try:
            with open(self.snapshots_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(snapshot), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def _make_id(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()[:12]


# ═══════════════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    pipeline = NewsPipeline()

    print("╔══════════════════════════════════════════════════╗")
    print("║  新闻感知管道 · NEWS PIPELINE                    ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  中文源: {len(CHINESE_SOURCES)}")
    print(f"║  英文源: {len(ENGLISH_SOURCES)}")
    print(f"║  总来源: {len(CHINESE_SOURCES) + len(ENGLISH_SOURCES)}")
    print(f"║  数据目录: {DATA_DIR}")
    print("╠══════════════════════════════════════════════════╣")

    # 执行一次采集
    snapshot = pipeline.collect()

    print(f"╠══════════════════════════════════════════════════╣")
    print(f"║  快照摘要: {snapshot.summary}")
    print(f"║  头条数: {len(snapshot.top_headlines)}")
    print(f"║  事件集群: {len(snapshot.event_clusters)}")
    print(f"║  最近趋势: {pipeline.get_trending_topics()[:10]}")
    print("╚══════════════════════════════════════════════════╝")
