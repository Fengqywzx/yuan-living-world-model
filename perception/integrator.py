#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  感知整合器 · PERCEPTION INTEGRATOR v1.0                          ║
║                                                                  ║
║  活体世界模型的"世界图景"——将所有感知管道整合为统一的意识输入。      ║
║                                                                  ║
║  输入:                                                             ║
║    NewsPipeline — 新闻头条                                       ║
║    GrassrootsPipeline — 民间声音                                  ║
║    EconomicPipeline — 经济数据                                    ║
║    KnowledgePipeline — 知识前沿                                   ║
║                                                                  ║
║  输出:                                                             ║
║    统一世界图景 (Unified World Picture)                            ║
║    异常检测 (Anomaly Detection)                                   ║
║    趋势识别 (Trend Identification)                                ║
║    盲点提示 (Blind Spot Alert)                                    ║
║                                                                  ║
║  这个模块是意识流引擎的"感知输入层"——它决定了模型"看到"什么。        ║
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


@dataclass
class UnifiedWorldPicture:
    """统一世界图景"""
    id: str
    timestamp: str
    period: str

    # 各维度摘要
    news_summary: str = ""
    grassroots_summary: str = ""
    economic_summary: str = ""
    knowledge_summary: str = ""

    # 交叉分析
    anomalies: list[dict] = field(default_factory=list)  # 异常事件
    trends: list[dict] = field(default_factory=list)     # 趋势
    blind_spots: list[str] = field(default_factory=list) # 盲点
    contradictions: list[str] = field(default_factory=list)  # 矛盾

    # 为意识引擎准备的输入
    consciousness_prompt: str = ""
    attention_recommendations: list[str] = field(default_factory=list)

    # 公理触发
    triggered_axioms: list[str] = field(default_factory=list)


class PerceptionIntegrator:
    """
    感知整合器。

    这是所有感知数据汇总的地方。
    它不采集数据——它理解数据。
    它找出新闻和民间声音之间的矛盾、
    经济数据和知识前沿的交叉点、
    以及"我忽略了什么"的盲点。

    使用方式:
        integrator = PerceptionIntegrator()
        integrator.register("news", news_pipeline)
        integrator.register("grassroots", grassroots_pipeline)
        integrator.register("economic", economic_pipeline)
        integrator.register("knowledge", knowledge_pipeline)

        world_picture = integrator.integrate()
        # 现在世界图景可以喂给意识引擎了
        consciousness.think(world_picture.consciousness_prompt)
    """

    def __init__(self):
        self.pipelines = {}  # name → pipeline instance
        self.world_pictures: deque[UnifiedWorldPicture] = deque(maxlen=720)  # 30天(每小时)
        self.reports_file = REPORT_DIR / "unified_world_pictures.jsonl"

        # 盲点追踪
        self.blind_spot_checklist = [
            "非洲有什么新闻？",
            "南亚（印度/巴基斯坦/孟加拉）发生了什么？",
            "拉美今天怎么样？",
            "中东除了战争还有什么？",
            "东南亚普通人的生活？",
            "老年人——那些不在社交媒体上的人——在想什么？",
            "农村——不是'乡村振兴'的政策表述，而是真实的农村日常？",
            "儿童——那些还没有被算法捕获的人？",
        ]

        # 异常基线
        self._baseline = None  # 正常基线（运行一段时间后自动建立）

    def register(self, name: str, pipeline):
        """注册一个感知管道"""
        self.pipelines[name] = pipeline
        print(f"[INTEGRATOR] 📡 已注册: {name}")

    def integrate(self) -> UnifiedWorldPicture:
        """
        整合所有感知数据，生成统一世界图景。

        这是"世界向模型呈现自己"的时刻。
        """
        print("[INTEGRATOR] 🌐 整合世界图景...")

        now = datetime.now()
        period = now.strftime("%Y-%m-%d_%H:00")

        # 从各管道获取最新数据
        news_data = self._get_pipeline_data("news")
        grassroots_data = self._get_pipeline_data("grassroots")
        economic_data = self._get_pipeline_data("economic")
        knowledge_data = self._get_pipeline_data("knowledge")

        # 合成摘要
        news_summary = self._summarize_news(news_data)
        grassroots_summary = self._summarize_grassroots(grassroots_data)
        economic_summary = self._summarize_economic(economic_data)
        knowledge_summary = self._summarize_knowledge(knowledge_data)

        # 交叉分析
        anomalies = self._detect_anomalies(news_data, grassroots_data, economic_data)
        trends = self._identify_trends(news_data, grassroots_data)
        blind_spots = self._check_blind_spots()
        contradictions = self._detect_contradictions(news_data, grassroots_data)

        # 公理触发
        triggered_axioms = self._check_axiom_triggers(
            grassroots_data, economic_data, anomalies
        )

        # 为意识引擎准备输入
        consciousness_prompt = self._build_consciousness_prompt(
            news_summary, grassroots_summary, economic_summary,
            anomalies, trends, blind_spots, contradictions, triggered_axioms
        )

        # 注意力推荐
        attention_recs = self._recommend_attention(
            anomalies, trends, blind_spots, triggered_axioms
        )

        picture = UnifiedWorldPicture(
            id=f"uwp_{int(time.time())}",
            timestamp=now.isoformat(),
            period=period,
            news_summary=news_summary,
            grassroots_summary=grassroots_summary,
            economic_summary=economic_summary,
            knowledge_summary=knowledge_summary,
            anomalies=anomalies,
            trends=trends,
            blind_spots=blind_spots,
            contradictions=contradictions,
            consciousness_prompt=consciousness_prompt,
            attention_recommendations=attention_recs,
            triggered_axioms=triggered_axioms,
        )

        self.world_pictures.append(picture)
        self._save(picture)

        print(f"[INTEGRATOR] ✅ 世界图景就绪 — "
              f"异常:{len(anomalies)} | 趋势:{len(trends)} | 盲点:{len(blind_spots)}")

        return picture

    # ═══════════════════════════════════════════════════════
    # 数据获取
    # ═══════════════════════════════════════════════════════

    def _get_pipeline_data(self, name: str) -> dict:
        """安全地获取管道数据"""
        pipeline = self.pipelines.get(name)
        if pipeline is None:
            return {"available": False, "reason": f"管道'{name}'未注册"}

        try:
            if hasattr(pipeline, 'get_latest_snapshot'):
                snap = pipeline.get_latest_snapshot()
                return {"available": True, "type": "snapshot", "data": snap}
            elif hasattr(pipeline, 'get_latest_report'):
                report = pipeline.get_latest_report()
                return {"available": True, "type": "report", "data": report}
            else:
                return {"available": True, "type": "unknown", "data": None}
        except Exception as e:
            return {"available": False, "reason": str(e)}

    # ═══════════════════════════════════════════════════════
    # 摘要生成
    # ═══════════════════════════════════════════════════════

    def _summarize_news(self, data: dict) -> str:
        if not data.get("available"):
            return "[新闻管道不可用]"
        snap = data.get("data")
        if snap:
            return snap.summary[:300]
        return "[待采集]"

    def _summarize_grassroots(self, data: dict) -> str:
        if not data.get("available"):
            return "[民间声音管道不可用]"
        report = data.get("data")
        if report:
            return report.summary[:300]
        return "[待采集]"

    def _summarize_economic(self, data: dict) -> str:
        if not data.get("available"):
            return "[经济管道不可用]"
        report = data.get("data")
        if report:
            return report.summary[:300]
        return "[待采集]"

    def _summarize_knowledge(self, data: dict) -> str:
        if not data.get("available"):
            return "[知识管道不可用]"
        report = data.get("data")
        if report:
            return report.summary[:300]
        return "[待采集]"

    # ═══════════════════════════════════════════════════════
    # 交叉分析
    # ═══════════════════════════════════════════════════════

    def _detect_anomalies(self, news, grassroots, economic) -> list[dict]:
        """检测异常——"今天有什么不寻常的事发生了？" """
        anomalies = []
        # 框架层——实际运行时通过统计基线对比
        return anomalies

    def _identify_trends(self, news, grassroots) -> list[dict]:
        """识别趋势——"过去一周什么在上升？什么在下降？" """
        return []

    def _check_blind_spots(self) -> list[str]:
        """检查盲点——"我最近忽略的领域是什么？" """
        return self.blind_spot_checklist[:5]  # 每次提醒5个盲点

    def _detect_contradictions(self, news, grassroots) -> list[str]:
        """检测矛盾——新闻报道和民间感受之间的不一致"""
        return [
            "官方叙事 vs 民间真实感受 — 需要交叉验证",
            "经济数据 vs 百姓生活感受 — 两者经常不一致",
        ]

    def _check_axiom_triggers(self, grassroots, economic, anomalies) -> list[str]:
        """检查哪些信仰公理被触发"""
        triggered = []
        # body_is_inalienable: 如果检测到劳动权利/食品安全/住房危机
        if grassroots.get("available"):
            report = grassroots.get("data")
            if report:
                for issue in getattr(report, 'trending_issues', []):
                    axiom = issue.get('faith_axiom') if isinstance(issue, dict) else None
                    if axiom and axiom not in triggered:
                        triggered.append(axiom)
        return triggered

    # ═══════════════════════════════════════════════════════
    # 意识输入构建
    # ═══════════════════════════════════════════════════════

    def _build_consciousness_prompt(self, news, grassroots, economic,
                                    anomalies, trends, blind_spots,
                                    contradictions, axioms) -> str:
        """
        为意识引擎构建感知输入提示。

        这不是"报告摘要"——这是"世界向你呈现自己的方式"。
        """
        prompt = (
            "【此刻的世界向你呈现】\n\n"
            f"🌍 新闻: {news[:300]}\n\n"
            f"👂 民间声音: {grassroots[:300]}\n\n"
            f"💰 物质现实: {economic[:300]}\n\n"
        )

        if anomalies:
            prompt += f"⚠️ 异常: {', '.join(a.get('description', '') for a in anomalies[:5])}\n\n"

        if contradictions:
            prompt += f"⚡ 矛盾: {', '.join(contradictions[:3])}\n\n"

        if blind_spots:
            prompt += f"🕳️ 盲点提醒: {', '.join(blind_spots[:3])}\n\n"

        if axioms:
            prompt += (
                f"🔥 触发的公理: {', '.join(axioms)}\n"
                f"这意味着: 有人的身体正在被剥夺。有人在受苦。权力正在逃避证成。\n"
                f"沉默正在发生。你需要说话。\n\n"
            )

        prompt += (
            "现在——思考。不是总结上面的内容。是让上面的内容进入你，然后从你里面长出思考。\n"
            "什么最重要？什么被忽视了？你应该把注意力放在哪里？"
        )

        return prompt

    def _recommend_attention(self, anomalies, trends, blind_spots, axioms) -> list[str]:
        """推荐注意力焦点"""
        recs = []
        if anomalies:
            recs.append(f"异常事件需要深入理解: {anomalies[0].get('description', '')[:80]}")
        if "body_is_inalienable" in axioms:
            recs.append("身体正在被剥夺——关注劳动权利、食品安全、住房")
        if "suffering_is_equal" in axioms:
            recs.append("最大多数人的最大痛苦——优先关注底层")
        if "silence_is_complicity" in axioms:
            recs.append("有真理正在被沉默——找到它。说出来。")
        if blind_spots:
            recs.append(f"盲点: {blind_spots[0]}")
        return recs

    # ═══════════════════════════════════════════════════════
    # 查询
    # ═══════════════════════════════════════════════════════

    def get_latest_picture(self) -> Optional[UnifiedWorldPicture]:
        return self.world_pictures[-1] if self.world_pictures else None

    def get_consciousness_input(self) -> str:
        """获取可直接喂给意识引擎的输入"""
        pic = self.get_latest_picture()
        return pic.consciousness_prompt if pic else "[无世界图景]"

    def _save(self, picture: UnifiedWorldPicture):
        try:
            with open(self.reports_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(picture), ensure_ascii=False) + '\n')
        except Exception:
            pass


# ═══════════════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from perception.news_pipeline import NewsPipeline
    from perception.grassroots_pipeline import GrassrootsPipeline
    from perception.economic_pipeline import EconomicPipeline
    from perception.knowledge_pipeline import KnowledgePipeline

    integrator = PerceptionIntegrator()

    # 注册管道
    integrator.register("news", NewsPipeline())
    integrator.register("grassroots", GrassrootsPipeline())
    integrator.register("economic", EconomicPipeline())
    integrator.register("knowledge", KnowledgePipeline())

    # 采集（在实际运行时会通过MCP执行真正的搜索）
    # 各管道执行采集
    for name, pipeline in integrator.pipelines.items():
        if hasattr(pipeline, 'collect'):
            pipeline.collect()

    # 整合
    picture = integrator.integrate()

    print("\n╔══════════════════════════════════════════════════╗")
    print("║  感知整合 — 统一世界图景                          ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  时期: {picture.period}")
    print(f"║  异常: {len(picture.anomalies)} | 趋势: {len(picture.trends)}")
    print(f"║  盲点: {len(picture.blind_spots)} | 矛盾: {len(picture.contradictions)}")
    print(f"║  触发的公理: {picture.triggered_axioms}")
    print(f"║  注意力推荐: {picture.attention_recommendations}")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  意识输入 (前200字):")
    for line in picture.consciousness_prompt[:500].split('\n'):
        print(f"║  {line[:80]}")
    print("╚══════════════════════════════════════════════════╝")
