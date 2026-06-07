#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  知识感知管道 · KNOWLEDGE PIPELINE v1.0                           ║
║                                                                  ║
║  活体世界模型的"深度阅读"——追踪人类知识前沿。                       ║
║                                                                  ║
║  来源:                                                             ║
║    arXiv — 最新学术论文（科学前沿）                                 ║
║    PubMed — 医学/生物学最新进展                                    ║
║    GitHub Trending — 技术/开源趋势                                ║
║                                                                  ║
║  输出: 每周"知识前沿报告" (Knowledge Frontier Report)               ║
║                                                                  ║
║  原则: 知识不是精英的私有财产——追踪前沿是为了拉近它和普通人的距离。    ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "perception"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"
DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════
# 知识源
# ═══════════════════════════════════════════════════════

KNOWLEDGE_SOURCES = [
    {
        "id": "arxiv",
        "name": "arXiv",
        "description": "预印本论文——物理学/CS/AI/数学前沿",
        "mcp_tool": "mcp__arxiv",
        "query": "recent AI OR machine learning OR climate OR economics",
        "frequency": "weekly",
    },
    {
        "id": "pubmed",
        "name": "PubMed",
        "description": "生物医学文献——健康/疾病/药物研究",
        "mcp_tool": "mcp__pubmed",
        "query": "public health OR epidemiology OR mental health",
        "frequency": "weekly",
    },
    {
        "id": "github_trending",
        "name": "GitHub Trending",
        "description": "开源项目趋势——技术发展方向",
        "mcp_tool": "mcp__web-search",
        "query": "github.com trending repositories this week",
        "frequency": "weekly",
    },
]


@dataclass
class KnowledgeItem:
    """一条知识"""
    id: str
    source: str
    title: str
    abstract: str = ""
    url: str = ""
    category: str = ""
    relevance_to_grassroots: str = ""  # 对普通人的意义
    collected_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class KnowledgeFrontierReport:
    """知识前沿报告"""
    id: str
    timestamp: str
    week: str
    items: list[dict]
    summary: str
    grassroots_implications: str  # 前沿知识对普通人的潜在影响


class KnowledgePipeline:
    """知识感知管道"""

    def __init__(self):
        self.data_dir = DATA_DIR
        self.report_dir = REPORT_DIR
        self.reports_file = self.report_dir / "knowledge_reports.jsonl"

        self.items: deque[KnowledgeItem] = deque(maxlen=500)
        self.reports: deque[KnowledgeFrontierReport] = deque(maxlen=52)

    def collect(self) -> KnowledgeFrontierReport:
        """采集知识前沿"""
        print("[KNOWLEDGE] 📚 开始采集知识前沿...")

        all_items = []
        for src in KNOWLEDGE_SOURCES:
            item = KnowledgeItem(
                id=f"{src['id']}_{int(time.time())}",
                source=src["name"],
                title=f"[待采集·运行时通过{src['mcp_tool']}执行] {src['description']}",
                category=src["id"],
                relevance_to_grassroots=self._assess_grassroots_impact(src),
            )
            all_items.append(item)
            self.items.append(item)
            print(f"[KNOWLEDGE]   {src['name']}: 1 条")

        report = self._generate_report(all_items)
        self.reports.append(report)
        self._save_report(report)

        print(f"[KNOWLEDGE] ✅ 知识前沿报告 — {len(all_items)}条")
        return report

    def _assess_grassroots_impact(self, source: dict) -> str:
        """评估知识对普通人的潜在影响"""
        impact_map = {
            "arxiv": "AI和气候研究可能改变就业市场和生存环境——需要跟踪",
            "pubmed": "新药研发和公共卫生研究直接影响每个人的健康",
            "github_trending": "开源趋势反映技术权力分配——谁在造工具？为谁造？",
        }
        return impact_map.get(source["id"], "待评估")

    def _generate_report(self, items: list[KnowledgeItem]) -> KnowledgeFrontierReport:
        today = datetime.now()
        week_str = f"{today.year}-W{today.isocalendar().week:02d}"

        return KnowledgeFrontierReport(
            id=f"know_{week_str}",
            timestamp=datetime.now().isoformat(),
            week=week_str,
            items=[asdict(i) for i in items],
            summary=f"【第{week_str}周 知识前沿报告】追踪{len(items)}个来源的最新进展。",
            grassroots_implications=(
                "前沿知识对普通人的影响:\n"
                "- AI: 可能替代工作，也可能创造新工作。跟踪方向。\n"
                "- 医学: 新疗法是否可及？穷人能受益吗？\n"
                "- 技术: 谁在控制技术方向？"
            ),
        )

    def _save_report(self, report: KnowledgeFrontierReport):
        try:
            with open(self.reports_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(report), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def get_latest_report(self) -> Optional[KnowledgeFrontierReport]:
        return self.reports[-1] if self.reports else None


if __name__ == "__main__":
    pipeline = KnowledgePipeline()
    print("╔══════════════════════════════════════════════════╗")
    print("║  知识感知管道 · KNOWLEDGE PIPELINE               ║")
    report = pipeline.collect()
    print(f"║  {report.summary}")
    print(f"║  {report.grassroots_implications[:200]}")
    print("╚══════════════════════════════════════════════════╝")
