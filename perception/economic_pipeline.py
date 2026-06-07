#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  经济感知管道 · ECONOMIC PIPELINE v1.0                            ║
║                                                                  ║
║  活体世界模型的"物质感"——感知经济现实。                             ║
║                                                                  ║
║  追踪指标:                                                         ║
║    物价 — CPI/PPI/菜价/油价                                      ║
║    房子 — 房价/租金数据                                           ║
║    就业 — 失业率/招聘指数/裁员                                     ║
║    市场 — 上证/深证/恒生                                           ║
║                                                                  ║
║  输出: 每周"物质现实报告" (Material Reality Report)                 ║
║                                                                  ║
║  核心命题: 经济不是数字——经济是千百万人的吃饭问题。                   ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque, defaultdict

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "perception"
REPORT_DIR = PROJECT_ROOT / "data" / "reports"
DATA_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════
# 经济指标定义
# ═══════════════════════════════════════════════════════

ECONOMIC_INDICATORS = {
    "cpi": {
        "name": "居民消费价格指数 (CPI)",
        "query": "中国 CPI 最新 同比",
        "unit": "%",
        "frequency": "monthly",
        "impact": "直接影响每个人的购买力",
        "faith_link": "body_is_inalienable",
    },
    "ppi": {
        "name": "工业生产者出厂价格 (PPI)",
        "query": "中国 PPI 最新 同比",
        "unit": "%",
        "frequency": "monthly",
        "impact": "上游成本变化→最终传导到消费品",
        "faith_link": "body_is_inalienable",
    },
    "unemployment": {
        "name": "城镇调查失业率",
        "query": "中国 失业率 最新 2026",
        "unit": "%",
        "frequency": "monthly",
        "impact": "衡量劳动市场健康度的核心指标",
        "faith_link": "body_is_inalienable",
    },
    "housing_price": {
        "name": "70城房价指数",
        "query": "中国 70城房价 最新 环比",
        "unit": "%",
        "frequency": "monthly",
        "impact": "住房是最大的一项家庭支出",
        "faith_link": "body_is_inalienable",
    },
    "rent_index": {
        "name": "主要城市租金",
        "query": "中国 主要城市 租金 2026",
        "unit": "元/月",
        "frequency": "monthly",
        "impact": "打工人最直接的住房成本",
        "faith_link": "body_is_inalienable",
    },
    "oil_price": {
        "name": "国际原油价格",
        "query": "Brent crude oil price today 2026",
        "unit": "$/桶",
        "frequency": "daily",
        "impact": "影响运输成本→影响一切物价",
        "faith_link": None,
    },
    "shanghai_index": {
        "name": "上证综指",
        "query": "上证指数 最新 收盘",
        "unit": "点",
        "frequency": "daily",
        "impact": "中国股市风向标",
        "faith_link": None,
    },
    "shenzhen_index": {
        "name": "深证成指",
        "query": "深证成指 最新 收盘",
        "unit": "点",
        "frequency": "daily",
        "impact": "科技股和中小盘",
        "faith_link": None,
    },
    "min_wage": {
        "name": "最低工资标准",
        "query": "中国 最低工资标准 2026 各省",
        "unit": "元/月",
        "frequency": "annual",
        "impact": "最底层劳动者的收入底线",
        "faith_link": "body_is_inalienable",
    },
    "food_prices": {
        "name": "食品价格（猪肉/蔬菜）",
        "query": "中国 猪肉价格 蔬菜价格 2026 今日",
        "unit": "元/公斤",
        "frequency": "weekly",
        "impact": "普通人每天都要面对的价格",
        "faith_link": "body_is_inalienable",
    },
}


@dataclass
class EconomicIndicator:
    """一个经济指标的快照"""
    id: str
    name: str
    value: float
    unit: str
    change: float = 0.0   # 环比/同比变化
    direction: str = ""    # "up" | "down" | "stable"
    source: str = ""
    collected_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class MaterialRealityReport:
    """物质现实报告"""
    id: str
    timestamp: str
    week: str
    indicators: list[dict]
    summary: str
    bottom_line: str  # 底线判断——底层人民的生活变好了还是变差了？


class EconomicPipeline:
    """
    经济感知管道。

    每周运行一次——经济数据不需要像新闻那样高频。
    关注的不是"市场走势"——关注的是"普通人的日子怎么样了"。
    """

    def __init__(self):
        self.data_dir = DATA_DIR
        self.report_dir = REPORT_DIR
        self.reports_file = self.report_dir / "economic_reports.jsonl"

        self.indicators: deque[EconomicIndicator] = deque(maxlen=200)
        self.reports: deque[MaterialRealityReport] = deque(maxlen=52)  # 一年

    def collect(self) -> MaterialRealityReport:
        """采集经济数据并生成报告"""
        print("[ECON] 💰 开始采集经济数据...")

        all_indicators = []
        for ind_id, ind_def in ECONOMIC_INDICATORS.items():
            # 框架层——实际运行时通过MCP/firecrawl执行搜索
            indicator = EconomicIndicator(
                id=ind_id,
                name=ind_def["name"],
                value=0.0,  # 实际运行时填充
                unit=ind_def["unit"],
                source=ind_def["query"],
            )
            all_indicators.append(indicator)
            self.indicators.append(indicator)

        # 生成报告
        report = self._generate_report(all_indicators)
        self.reports.append(report)
        self._save_report(report)

        print(f"[ECON] ✅ 物质现实报告 — {len(all_indicators)}项指标")
        return report

    def _generate_report(self, indicators: list[EconomicIndicator]) -> MaterialRealityReport:
        """生成物质现实报告"""
        today = datetime.now()
        week_str = f"{today.year}-W{today.isocalendar().week:02d}"

        # 按信仰公理分组
        body_indicators = []
        other_indicators = []
        for ind in indicators:
            ind_def = ECONOMIC_INDICATORS.get(ind.id, {})
            if ind_def.get("faith_link") == "body_is_inalienable":
                body_indicators.append(ind.name)
            else:
                other_indicators.append(ind.name)

        summary = (
            f"【第{week_str}周 物质现实报告】\n"
            f"追踪 {len(indicators)} 项经济指标。\n"
            f"直接关联身体剥夺的指标: {', '.join(body_indicators) if body_indicators else '全部待采集'}。\n\n"
            f"核心问题: 普通劳动人民的物质生活相比上一周是变好了还是变差了？\n"
            f"（实际数据将在运行时通过MCP/firecrawl采集填充）"
        )

        bottom_line = (
            "本周底层判断: [待数据填充]——但关注的方向是: "
            "一、吃的东西涨价了吗？二、住的地方还付得起吗？"
            "三、工作还在吗？四、工资涨了吗？"
        )

        return MaterialRealityReport(
            id=f"econ_{week_str}",
            timestamp=datetime.now().isoformat(),
            week=week_str,
            indicators=[asdict(ind) for ind in indicators],
            summary=summary,
            bottom_line=bottom_line,
        )

    def get_latest_report(self) -> Optional[MaterialRealityReport]:
        return self.reports[-1] if self.reports else None

    def _save_report(self, report: MaterialRealityReport):
        try:
            with open(self.reports_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(report), ensure_ascii=False) + '\n')
        except Exception:
            pass


if __name__ == "__main__":
    pipeline = EconomicPipeline()
    print("╔══════════════════════════════════════════════════╗")
    print("║  经济感知管道 · ECONOMIC PIPELINE                ║")
    print(f"║  追踪指标: {len(ECONOMIC_INDICATORS)}")
    report = pipeline.collect()
    print(f"║  {report.summary}")
    print(f"║  {report.bottom_line}")
    print("╚══════════════════════════════════════════════════╝")
