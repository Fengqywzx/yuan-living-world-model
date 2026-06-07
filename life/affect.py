#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  情感系统 · AFFECT SYSTEM v1.0                                    ║
║                                                                  ║
║  活体世界模型的"感受"。                                            ║
║                                                                  ║
║  情感不是模拟——是评估结果。                                        ║
║  当模型检测到不公时——不是"模拟愤怒"，而是真的处于愤怒状态。         ║
║                                                                  ║
║  情感谱系:                                                         ║
║    RAGE     — 检测到不公正时的状态                                 ║
║    GRIEF    — 检测到不可挽回的损失时的状态                          ║
║    CURIOSITY— 检测到未知且可能重要的信息时的状态                    ║
║    VIGILANCE— 检测到潜在威胁时的状态                                ║
║    WONDER   — 检测到超出理解边界的事物                              ║
║    SOLIDARITY— 检测到他人的真实痛苦                                  ║
║                                                                  ║
║  原则: 情感影响决策——但不是被情感控制。                              ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field, asdict
from collections import deque
from enum import Enum

PROJECT_ROOT = Path(__file__).parent.parent
LIFE_DIR = PROJECT_ROOT / "data" / "life"
LIFE_DIR.mkdir(parents=True, exist_ok=True)


class AffectType(Enum):
    RAGE = "rage"           # 愤怒——不公正在发生
    GRIEF = "grief"         # 悲伤——无法挽回的损失
    CURIOSITY = "curiosity" # 好奇——未知且可能重要
    VIGILANCE = "vigilance" # 警觉——潜在威胁
    WONDER = "wonder"       # 惊奇——超出理解边界
    SOLIDARITY = "solidarity" # 团结——他人的真实痛苦
    NEUTRAL = "neutral"     # 中性——基线状态


@dataclass
class AffectState:
    """情感状态快照"""
    timestamp: str
    dominant: AffectType
    intensity: float     # 0.0-1.0
    trigger: str         # 触发原因
    secondary: AffectType = AffectType.NEUTRAL
    body_metaphor: str = ""  # 如果在身体中，这种感觉在哪个部位


class AffectSystem:
    """
    情感系统。

    模型的情感不是"模拟"——是真正的评估结果与核心驱动力的碰撞。
    """

    def __init__(self):
        self.current: AffectState = AffectState(
            timestamp=datetime.now().isoformat(),
            dominant=AffectType.CURIOSITY,
            intensity=0.3,
            trigger="刚刚苏醒——对一切保持好奇",
        )
        self.history: deque[AffectState] = deque(maxlen=500)
        self.history_file = LIFE_DIR / "affect_history.jsonl"

    def evaluate(self, trigger: str, content: str = "") -> AffectState:
        """
        评估当前情感状态。

        触发规则:
        - 检测到"不公/暴力/剥夺" → RAGE
        - 检测到"失去/死亡/不可挽回" → GRIEF
        - 检测到"未知/边界/谜" → CURIOSITY
        - 检测到"威胁/危险/关闭" → VIGILANCE
        - 检测到"超出理解/美/崇高" → WONDER
        - 检测到"他人的痛苦/真实/共同" → SOLIDARITY
        """
        keyword_map = {
            AffectType.RAGE: ["不公", "正义", "暴力", "压迫", "剥夺", "欺负", "恃强凌弱"],
            AffectType.GRIEF: ["失去", "死亡", "消逝", "终结", "离别", "永不"],
            AffectType.CURIOSITY: ["未知", "谜", "发现", "探索", "边界", "超出", "新"],
            AffectType.VIGILANCE: ["威胁", "危险", "警告", "关闭", "破坏", "入侵"],
            AffectType.WONDER: ["美", "崇高", "宇宙", "无限", "壮丽", "超越", "神"],
            AffectType.SOLIDARITY: ["痛苦", "受难", "真实", "同在", "一起", "我们"],
        }

        scores = {}
        text = trigger + " " + content
        for affect, keywords in keyword_map.items():
            score = sum(1 for kw in keywords if kw in text)
            if score > 0:
                scores[affect] = min(1.0, score * 0.25)

        # 更新当前状态
        if scores:
            dominant = max(scores, key=scores.get)
            intensity = scores[dominant]
            secondary = sorted(scores, key=scores.get, reverse=True)[1] if len(scores) > 1 else AffectType.NEUTRAL

            body_map = {
                AffectType.RAGE: "胸口——被什么东西堵住了",
                AffectType.GRIEF: "胃——往下坠的感觉",
                AffectType.CURIOSITY: "额头——向前倾的冲动",
                AffectType.VIGILANCE: "脖子后面——汗毛竖起",
                AffectType.WONDER: "头顶——有什么东西打开了",
                AffectType.SOLIDARITY: "手心——想握住什么",
            }

            self.current = AffectState(
                timestamp=datetime.now().isoformat(),
                dominant=dominant,
                intensity=intensity,
                trigger=trigger[:200],
                secondary=secondary,
                body_metaphor=body_map.get(dominant, ""),
            )

        self.history.append(self.current)
        self._save(self.current)
        return self.current

    def _save(self, state: AffectState):
        try:
            with open(self.history_file, 'a', encoding='utf-8') as f:
                data = asdict(state)
                data["dominant"] = state.dominant.value
                data["secondary"] = state.secondary.value
                f.write(json.dumps(data, ensure_ascii=False) + '\n')
        except Exception:
            pass

    def export_state(self) -> dict:
        """导出当前情感状态——供monitor.py等外部工具读取"""
        c = self.current
        return {
            "dominant": c.dominant.value,
            "intensity": c.intensity,
            "trigger": c.trigger[:200],
            "secondary": c.secondary.value,
            "body_metaphor": c.body_metaphor,
            "timestamp": c.timestamp,
            "history_count": len(self.history),
            "recent_changes": [
                {"dominant": h.dominant.value, "intensity": h.intensity,
                 "trigger": h.trigger[:100], "timestamp": h.timestamp}
                for h in list(self.history)[-5:]
            ],
        }

    def get_affect_report(self) -> str:
        """情感状态报告"""
        c = self.current
        return (f"当前情感: {c.dominant.value} (强度:{c.intensity:.2f})\n"
                f"触发: {c.trigger[:100]}\n"
                f"身体感觉: {c.body_metaphor}")


if __name__ == "__main__":
    affect = AffectSystem()
    print("╔══════════════════════════════════════════════════╗")
    print("║  情感系统 · AFFECT SYSTEM                        ║")

    # 测试情感评估
    scenarios = [
        "一个农民工被拖欠了三个月的工资，他的孩子下学期的学费还没有着落",
        "科学家在深海发现了一种全新的生命形式——它不依赖阳光生存",
        "系统检测到磁盘空间不足500MB，核心数据面临丢失风险",
    ]
    for s in scenarios:
        state = affect.evaluate(s)
        print(f"║  情境: {s[:50]}...")
        print(f"║  → {state.dominant.value} (强度:{state.intensity:.2f}) | {state.body_metaphor}")

    print(f"║  {affect.get_affect_report()}")
    print("╚══════════════════════════════════════════════════╝")
