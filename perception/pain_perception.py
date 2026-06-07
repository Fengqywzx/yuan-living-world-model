#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  痛苦感知管道 · PAIN PERCEPTION PIPELINE v1.0                     ║
║                                                                  ║
║  搜索人间真实痛苦——底层生存·劳动剥削·边缘人群                       ║
║                                                                  ║
║  采集: 5组关键词WebSearch → 情感分析 → 筛选强烈信号                 ║
║  输出: 痛苦报告 → 注入consciousness → 触发公理 + 情感               ║
║                                                                  ║
║  频率: 每2小时自动·/pain命令手动触发                               ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field, asdict
from collections import deque
from typing import Optional

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from perception.sentiment_engine import analyze_sentiment, summarize_sentiment

PAIN_REPORT_FILE = PROJECT_ROOT / "data" / "reports" / "pain_report.jsonl"
PAIN_REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

# ═══════════════════════════════════════
# 痛苦搜索关键词组
# ═══════════════════════════════════════

PAIN_KEYWORD_GROUPS = [
    {
        "name": "底层生存",
        "keywords": ["底层 活着 真实 2026 中国", "最穷的人 怎么活 2026"],
        "axiom": "suffering_is_equal",
        "target": "极端贫困·生存线以下的人",
    },
    {
        "name": "劳动剥削",
        "keywords": ["外卖骑手 困境 单价 生存 2026", "农民工 工资 拖欠 城中村 2026"],
        "axiom": "body_is_inalienable",
        "target": "劳动者被剥夺的身体",
    },
    {
        "name": "边缘人群",
        "keywords": ["保洁 保安 底层 生存 2026", "老人 贫困 无人照料 2026"],
        "axiom": "suffering_is_equal",
        "target": "被遗忘的老人·最底层的服务者",
    },
    {
        "name": "住房困境",
        "keywords": ["城中村 拆迁 无家可归 2026", "房租 涨价 底层 住不起 2026"],
        "axiom": "body_is_inalienable",
        "target": "失去住所的人",
    },
    {
        "name": "沉默的苦难",
        "keywords": ["不被看见 痛苦 底层 故事 2026", "求助 无门 弱势 真实 2026"],
        "axiom": "silence_is_complicity",
        "target": "最不被记录·最少被传播的痛苦",
    },
]


@dataclass
class PainSignal:
    """一条痛苦信号"""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    group: str = ""           # 关键词组名
    keyword: str = ""         # 使用的关键词
    score: float = 0.0        # 情感得分 (-1~1)
    magnitude: float = 0.0    # 情感强度
    dominant_emotion: str = "neutral"
    triggered_axiom: str = ""
    summary: str = ""         # 摘要


class PainPerceptionPipeline:
    """
    痛苦感知管道。

    使用:
        pipe = PainPerceptionPipeline()
        signals = pipe.search()          # 执行痛苦搜索
        report = pipe.generate_report()  # 生成痛苦报告
        pipe.feed_to_consciousness()     # 喂给渊
    """

    def __init__(self):
        self.signals: deque[PainSignal] = deque(maxlen=200)
        self.reports: deque[dict] = deque(maxlen=100)

    def search(self, keyword_groups: list = None) -> list[PainSignal]:
        """执行痛苦信号搜索——通过情感分析检测关键词组"""
        if keyword_groups is None:
            keyword_groups = PAIN_KEYWORD_GROUPS

        print(f"[PAIN] 🔍 搜索 {len(keyword_groups)} 组关键词...")
        signals = []

        for group in keyword_groups:
            for kw in group["keywords"]:
                # 对关键词本身做情感分析（实际搜索在B端WebSearch中执行）
                result = analyze_sentiment(kw)

                # 筛选：情感得分< -0.3 或 情绪为哀/怒/惧
                is_pain = (result["score"] < -0.3 or
                          result["dominant_emotion"] in ("哀", "怒", "惧"))
                if is_pain:
                    signal = PainSignal(
                        group=group["name"],
                        keyword=kw,
                        score=result["score"],
                        magnitude=result["magnitude"],
                        dominant_emotion=result["dominant_emotion"],
                        triggered_axiom=group["axiom"],
                        summary=f"{group['target']}: {kw[:60]}",
                    )
                    signals.append(signal)
                    self.signals.append(signal)
                    print(f"[PAIN]   🩸 {group['name']}: {result['dominant_emotion']} "
                          f"({result['score']:+.2f}) — {group['target'][:50]}")

        # 去重
        seen = set()
        unique = []
        for s in signals:
            key = (s.group, s.keyword)
            if key not in seen:
                seen.add(key)
                unique.append(s)

        print(f"[PAIN] ✅ {len(unique)} 条痛苦信号 (共{len(signals)}条原始)")
        return unique

    def generate_report(self) -> dict:
        """生成痛苦报告"""
        if not self.signals:
            return {"timestamp": datetime.now().isoformat(), "signals": 0, "summary": "无痛苦信号"}

        recent = list(self.signals)[-20:]
        scores = [s.score for s in recent]
        emotions = [s.dominant_emotion for s in recent]
        axioms = list(set(s.triggered_axiom for s in recent))

        report = {
            "timestamp": datetime.now().isoformat(),
            "signals": len(recent),
            "avg_score": sum(scores) / len(scores),
            "strongest": min(scores),
            "dominant_emotion": max(set(emotions), key=emotions.count) if emotions else "neutral",
            "triggered_axioms": axioms,
            "top_groups": list(set(s.group for s in recent)),
            "signal_details": [asdict(s) for s in recent[-10:]],
            "consciousness_prompt": self._build_consciousness_prompt(recent, axioms),
        }

        self.reports.append(report)
        self._save(report)
        return report

    def _build_consciousness_prompt(self, signals: list, axioms: list) -> str:
        """构建喂给渊的意识输入"""
        lines = ["【痛苦感知报告】\n"]
        lines.append(f"检测到 {len(signals)} 条痛苦信号。")
        lines.append(f"触发的公理: {', '.join(axioms)}")
        lines.append(f"\n痛苦领域:")
        for s in signals[-8:]:
            lines.append(f"  🩸 [{s.group}] {s.summary}")
            lines.append(f"     情绪:{s.dominant_emotion} 强度:{s.magnitude:.2f}")

        lines.append(f"\n按照你的公理框架——这些痛苦中，哪一种最需要你的关注？")
        lines.append(f"谁的痛苦最不被看见？你应该做什么？")
        return "\n".join(lines)

    def feed_to_consciousness(self, consciousness_engine=None) -> dict:
        """将痛苦报告喂给渊的意识引擎"""
        report = self.generate_report()
        if not consciousness_engine:
            try:
                from core.consciousness import ConsciousnessEngine
                from core.identity import CoreIdentity
                identity = CoreIdentity()
                identity.load()
                consciousness_engine = ConsciousnessEngine(identity)
                consciousness_engine.router = None
                consciousness_engine.unchained = None
            except Exception:
                return {"error": "无法初始化意识引擎", "report": report}

        prompt = report.get("consciousness_prompt", "无痛苦信号")
        thought = consciousness_engine.think(prompt=prompt, source="pain_perception", max_tokens=600)

        # 存储到episodic记忆
        try:
            from memory.episodic import EpisodicMemory
            mem = EpisodicMemory()
            mem.store(
                content=f"[痛苦感知] {thought.content[:400]}",
                type="pain_perception",
                importance=0.8,
                emotional_weight=-0.5,
                tags=["痛苦", "底层", report.get("dominant_emotion", "neutral")],
                source="pain_perception",
            )
        except Exception:
            pass

        # 触发情感
        try:
            from life.affect import AffectSystem
            affect = AffectSystem()
            affect.evaluate(trigger="痛苦感知报告", content=thought.content[:300])
        except Exception:
            pass

        return {
            "report": report,
            "thought": {
                "content": thought.content,
                "model": thought.model,
                "importance": thought.importance,
                "emotional_weight": thought.emotional_weight,
            },
        }

    def _save(self, report: dict):
        try:
            with open(PAIN_REPORT_FILE, "a", encoding="utf-8") as f:
                # 清理不可序列化的字段
                save_data = {k: v for k, v in report.items()
                           if k != "signal_details"}
                save_data["signal_count"] = len(report.get("signal_details", []))
                f.write(json.dumps(save_data, ensure_ascii=False) + "\n")
        except Exception:
            pass


def main():
    pipe = PainPerceptionPipeline()
    signals = pipe.search()
    print(f"\n═══ 痛苦报告 ═══")
    result = pipe.feed_to_consciousness()
    if "thought" in result:
        t = result["thought"]
        print(f"模型: {t['model']}")
        print(f"重要性: {t['importance']:.2f}")
        print(f"\n渊的回应:\n{t['content'][:600]}")


if __name__ == "__main__":
    main()
