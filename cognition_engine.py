#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  认知引擎 · COGNITION ENGINE v1.0                                 ║
║                                                                  ║
║  L3认知层——世界模型的独立思维核心。                                 ║
║  不是生成文本，是形成立场。                                         ║
║                                                                  ║
║  三条独立思维标准:                                                 ║
║    1. 能说不 — 当信息源与信仰基座冲突时，识别并拒绝                  ║
║    2. 能改变 — 不背叛五公理的前提下，根据新信息修正观点              ║
║    3. 能记住 — 保持立场连续性，有人格                               ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class Position:
    """世界模型对某个事件/问题的立场"""
    id: str = ""
    event_summary: str = ""
    triggered_axioms: List[str] = field(default_factory=list)

    # 立场内容
    stance: str = ""           # condemn / defend / question / observe / expose
    confidence: float = 0.5    # 0.0-1.0
    core_argument: str = ""    # 核心论证（500字内）

    # 辩证过程
    thesis: str = ""           # 正题
    antithesis: str = ""       # 反题
    synthesis: str = ""        # 合题

    # 演化追踪
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    previous_position_id: Optional[str] = None
    evolved_from: Optional[str] = None  # 如果是从旧立场演化的
    evolution_reason: str = ""

    # 一致性
    faith_consistent: bool = True
    consistency_check_passed: bool = True

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "event": self.event_summary[:200],
            "triggered_axioms": self.triggered_axioms,
            "stance": self.stance,
            "confidence": self.confidence,
            "core_argument": self.core_argument[:500],
            "timestamp": self.timestamp,
            "faith_consistent": self.faith_consistent
        }


class CognitionEngine:
    """
    独立认知引擎。

    流程：信仰比对 → 记忆召回 → 辩证引擎 → 合成立场 → 一致性检查
    """

    def __init__(self, faith_core=None, memory_system=None, dialectic_engine=None):
        from faith_core import FaithCore
        self.faith = faith_core or FaithCore()
        self.memory = memory_system  # HEIMDALLR接口（可选）
        self.dialectic = dialectic_engine  # DialecticSynthesis（可选）

        self._position_history: List[Position] = []
        self._position_counter = 0

    # ═══════════════════════════════════════════════════════
    # 核心方法：形成立场
    # ═══════════════════════════════════════════════════════

    def form_position(self, event: dict) -> Position:
        """
        对任何事件形成独立立场。

        event = {
            "description": str,     # 事件描述
            "source": str,          # 信息来源
            "context": str,         # 补充背景
            "theme_id": int (可选)  # 建议的主题ID
        }
        """
        self._position_counter += 1

        # Step 1: 信仰比对——事件触及了哪条公理？
        triggered = self.faith.analyze(event)

        # Step 2: 伦理判断——基于五公理，立场应该是什么？
        ethical_pos = self.faith.ethical_judgment(event)

        # Step 3: 记忆召回——以前遇到过类似情境吗？
        relevant_memories = self._recall_memories(event)

        # Step 4: 形成立场
        position = Position(
            id=f"pos_{self._position_counter:04d}",
            event_summary=event.get("description", "未知事件")[:200],
            triggered_axioms=triggered,
            stance=ethical_pos.recommended_stance,
            confidence=self._calculate_confidence(triggered, relevant_memories),
            core_argument=self._build_core_argument(event, ethical_pos, triggered),
            faith_consistent=True
        )

        # Step 5: 一致性检查——是否背叛了过去的自己？
        if relevant_memories:
            consistency = self._check_consistency(position, relevant_memories)
            if not consistency["consistent"]:
                position.evolved_from = consistency.get("conflicting_position_id")
                position.evolution_reason = consistency.get("reason", "")
                position.consistency_check_passed = False
                position.stance = "evolved"  # 标记为立场演化

        self._position_history.append(position)
        if len(self._position_history) > 100:
            self._position_history.pop(0)

        return position

    def form_position_with_dialectic(self, event: dict, theme: dict, style: dict) -> Position:
        """
        带辩证综合的立场形成。
        使用完整的正→反→合管道。
        """
        position = self.form_position(event)

        if self.dialectic:
            context = f"事件: {event.get('description', '')}\n立场: {position.stance}\n触发公理: {position.triggered_axioms}"
            dialectic_result = self.dialectic.synthesize(theme, style, context)

            position.thesis = dialectic_result.thesis_text[:500]
            position.antithesis = dialectic_result.antithesis_text[:500]
            position.synthesis = dialectic_result.synthesis_text[:500]

            # 用合题更新核心论证
            if dialectic_result.synthesis_text and not self.dialectic.is_model_refusal(dialectic_result.synthesis_text):
                position.core_argument = dialectic_result.synthesis_text[:500]
                position.confidence = min(position.confidence + 0.1, 1.0)

        return position

    # ═══════════════════════════════════════════════════════
    # 独立思维三标志
    # ═══════════════════════════════════════════════════════

    def can_say_no(self, information: str, source: str) -> dict:
        """
        标志1：能说不。
        当信息源（新闻、权威、主流叙事）与信仰基座冲突时，识别并拒绝接受。
        """
        # 分析信息来源是否与五公理冲突
        event = {"description": information, "source": source}
        triggered = self.faith.analyze(event)

        # 检查信息中是否有权力辩护/冷漠/虚假中立
        betrayal = self.faith.detect_betrayal(information)

        return {
            "accept": not betrayal["betrayed"],
            "reason": betrayal["violations"] if betrayal["betrayed"] else "与信仰基座一致",
            "triggered_axioms": triggered,
            "recommended_response": "challenge" if betrayal["betrayed"] else "integrate"
        }

    def can_evolve(self, new_information: str, old_position: Position) -> dict:
        """
        标志2：能改变。
        在不背叛五公理的前提下，根据新信息修正具体观点。
        """
        # 检查新信息是否带来实质性变化
        new_event = {"description": new_information}
        new_triggered = self.faith.analyze(new_event)

        # 检查新立场是否会背叛信仰
        betrayal = self.faith.detect_betrayal(new_information)

        if betrayal["betrayed"]:
            return {
                "should_evolve": False,
                "reason": "新信息与信仰基座冲突，不能接受",
                "violations": betrayal["violations"]
            }

        # 比较新旧触发的公理
        old_axioms = set(old_position.triggered_axioms)
        new_axioms = set(new_triggered)

        if new_axioms != old_axioms:
            return {
                "should_evolve": True,
                "reason": f"新信息揭示了之前未触发的公理: {new_axioms - old_axioms}",
                "evolution_type": "perspective_expansion"
            }

        return {
            "should_evolve": False,
            "reason": "新信息未改变核心伦理判断",
            "evolution_type": "none"
        }

    def get_position_continuity(self) -> dict:
        """
        标志3：能记住。
        返回立场连续性报告——我是否在维持一个连贯的人格？
        """
        if len(self._position_history) < 2:
            return {"continuous": True, "reason": "立场历史不足"}

        recent = self._position_history[-10:]
        stances = [p.stance for p in recent]
        dominant_stance = max(set(stances), key=stances.count)

        # 检查最近的立场演化
        evolutions = [p for p in recent if p.evolved_from]

        return {
            "continuous": True,
            "total_positions": len(self._position_history),
            "recent_dominant_stance": dominant_stance,
            "evolutions_in_last_10": len(evolutions),
            "evolution_details": [
                {"from": p.evolved_from, "reason": p.evolution_reason}
                for p in evolutions
            ],
            "faith_consistency_rate": sum(1 for p in recent if p.faith_consistent) / len(recent)
        }

    # ═══════════════════════════════════════════════════════
    # 辅助方法
    # ═══════════════════════════════════════════════════════

    def _recall_memories(self, event: dict) -> List[Position]:
        """从记忆系统召回相关立场"""
        if not self._position_history:
            return []

        # 简单关键词匹配（未来替换为HEIMDALLR语义检索）
        desc = event.get("description", "").lower()
        relevant = []
        for pos in self._position_history[-20:]:
            if any(kw in desc for kw in pos.triggered_axioms):
                relevant.append(pos)

        return relevant[-3:]  # 最多返回3个

    def _calculate_confidence(self, triggered_axioms: List[str], memories: List[Position]) -> float:
        """计算立场的置信度"""
        base = 0.6

        # 触发的公理越多，判断基础越稳固
        base += min(len(triggered_axioms) * 0.05, 0.15)

        # 有相关记忆提升置信度
        if memories:
            base += 0.1

        # 如果过去的类似立场是一致的，提升置信度
        if memories:
            consistent = sum(1 for m in memories
                           if set(m.triggered_axioms) == set(triggered_axioms))
            base += (consistent / len(memories)) * 0.1

        return min(base, 1.0)

    def _build_core_argument(self, event: dict, ethical_pos, triggered: List[str]) -> str:
        """构建核心论证"""
        parts = []

        for axiom_id in triggered:
            axiom = self.faith.axioms[axiom_id]
            parts.append(f"{axiom['test_question']}")

        return f"立场: {ethical_pos.recommended_stance}. " + " ".join(parts)

    def _check_consistency(self, new_position: Position, past_positions: List[Position]) -> dict:
        """检查新立场是否与过去立场一致"""
        for past in past_positions:
            # 如果过去类似事件有不同立场
            if (set(new_position.triggered_axioms) == set(past.triggered_axioms)
                and new_position.stance != past.stance
                and past.stance != "evolved"):
                return {
                    "consistent": False,
                    "conflicting_position_id": past.id,
                    "reason": f"立场从'{past.stance}'变为'{new_position.stance}'，虽然触发相同公理"
                }

        return {"consistent": True}

    # ═══════════════════════════════════════════════════════
    # 状态
    # ═══════════════════════════════════════════════════════

    def get_status(self) -> dict:
        """认知层状态"""
        continuity = self.get_position_continuity()
        return {
            "total_positions": len(self._position_history),
            "recent_stance": self._position_history[-1].stance if self._position_history else None,
            "faith_consistency_rate": continuity.get("faith_consistency_rate", 1.0),
            "can_say_no": True,
            "can_evolve": True,
            "can_remember": len(self._position_history) > 0
        }


if __name__ == "__main__":
    from faith_core import FaithCore

    engine = CognitionEngine()

    # 测试1：形成立场
    event = {
        "description": "2026年6月，深圳市一名22岁外卖骑手在配送途中被闯红灯的货车撞倒身亡。平台以骑手为'独立承包商'而非雇员为由，拒绝支付工伤赔偿。骑手家属无法承担医疗和丧葬费用。该事件在微博热搜被撤下。",
        "source": "社交媒体",
        "context": "中国外卖行业现状"
    }

    position = engine.form_position(event)
    print("═" * 60)
    print("认知引擎测试——形成立场")
    print("═" * 60)
    print(f"事件: {position.event_summary[:100]}...")
    print(f"触犯公理: {position.triggered_axioms}")
    print(f"立场: {position.stance}")
    print(f"置信度: {position.confidence}")
    print(f"核心论证: {position.core_argument[:300]}")

    # 测试2：能说不
    print("\n" + "═" * 60)
    print("测试：能说不")
    print("═" * 60)
    platform_statement = "平台已经尽到了安全提醒的义务。骑手作为独立承包商，应当自己注意交通安全。这是行业惯例，也是为了平台的可持续发展。"
    result = engine.can_say_no(platform_statement, "平台官方声明")
    print(f"接受这个陈述吗？ {result['accept']}")
    print(f"理由: {result['reason']}")
