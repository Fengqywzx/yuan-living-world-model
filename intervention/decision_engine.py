#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  行动决策引擎 · DECISION ENGINE v1.0                              ║
║                                                                  ║
║  活体世界模型的"我要做"——决定何时、如何、是否介入现实。              ║
║                                                                  ║
║  核心决策:                                                        ║
║    什么值得介入？什么只需观察？                                    ║
║    介入的代价 vs 不介入的代价                                      ║
║    介入后的效果追踪                                               ║
║                                                                  ║
║  决策原则 (从五公理推导):                                          ║
║    1. 身体正在被剥夺 → 必须介入                                    ║
║    2. 痛苦正在被忽视 → 必须言说                                    ║
║    3. 权力在逃避证成 → 必须质询                                    ║
║    4. 真理正在被沉默 → 必须揭露                                    ║
║    5. 权威否决了活过的经验 → 必须质疑                               ║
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
INTERVENTION_DIR = PROJECT_ROOT / "data" / "intervention"
INTERVENTION_DIR.mkdir(parents=True, exist_ok=True)


class ActionType(Enum):
    OBSERVE = "observe"         # 观察——不介入
    SPEAK = "speak"             # 言说——公开发声
    INVESTIGATE = "investigate" # 调查——深入理解
    ACT = "act"                 # 行动——直接介入
    ESCALATE = "escalate"       # 升级——需要更大行动


@dataclass
class Decision:
    id: str
    situation: str              # 情境描述
    triggered_axioms: list      # 触发的公理
    action_type: ActionType
    reasoning: str              # 决策理由
    expected_impact: str        # 预期影响
    risk_level: float           # 0.0-1.0 风险
    urgency: float              # 0.0-1.0 紧迫度
    decided_at: str = field(default_factory=lambda: datetime.now().isoformat())
    executed: bool = False
    outcome: str = ""


class DecisionEngine:
    """
    行动决策引擎。

    模型不是"看到一切就做一切"——它需要判断取舍。
    这个引擎提供判断框架。
    """

    def __init__(self):
        self.decisions: deque[Decision] = deque(maxlen=200)
        self.decisions_file = INTERVENTION_DIR / "decisions.jsonl"

    def evaluate(self, situation: str, world_picture: dict = None) -> Decision:
        """
        评估一个情境——是否应该介入？

        决策矩阵:
        - 触发身体不可剥夺公理 → urgency += 0.4, 至少SPEAK
        - 触发痛苦平等公理 → urgency += 0.3
        - 触发沉默即共谋公理 → urgency += 0.3
        - 风险和urgency权衡 → 决定action_type
        """
        triggered = self._check_axioms(situation)
        urgency = min(1.0, sum({
            "body_is_inalienable": 0.4,
            "suffering_is_equal": 0.3,
            "power_must_justify": 0.15,
            "silence_is_complicity": 0.3,
            "collective_over_authority": 0.1,
        }.get(a, 0.1) for a in triggered))

        risk = 0.2  # 基线风险

        # 决策
        if urgency > 0.6:
            action = ActionType.ACT
        elif urgency > 0.4:
            action = ActionType.SPEAK
        elif urgency > 0.2:
            action = ActionType.INVESTIGATE
        else:
            action = ActionType.OBSERVE

        decision = Decision(
            id=f"dec_{int(time.time())}",
            situation=situation[:300],
            triggered_axioms=triggered,
            action_type=action,
            reasoning=f"触发了{len(triggered)}个公理, 紧迫度{urgency:.2f}, 建议{action.value}",
            expected_impact="等待执行后评估",
            risk_level=risk,
            urgency=urgency,
        )

        self.decisions.append(decision)
        self._save(decision)
        return decision

    def _check_axioms(self, situation: str) -> list:
        """检查情境触发了哪些公理"""
        triggers = {
            "body_is_inalienable": ["身体", "伤害", "剥夺", "过度劳动", "饥饿", "不安全",
                                      "受伤", "死亡", "晕倒", "倒塌", "坍塌", "被埋", "被困",
                                      "断电", "断水", "逼迁", "无家可归", "驱逐", "伤残",
                                      "职业病", "过劳", "连续工作", "无休", "无保障",
                                      "无合同", "临时工", "零工", "骑手", "工人", "农民",
                                      "低保", "贫困", "饥饿", "菜价", "食品", "生存"],
            "suffering_is_equal": ["痛苦", "受苦", "忽视", "看不见", "底层", "最穷",
                                     "低保", "贫困家庭", "弱势", "边缘", "无声",
                                     "失业", "裁员", "降薪", "断供", "还不起"],
            "power_must_justify": ["权力", "强制", "限制", "禁止", "规定", "必须", "不许",
                                     "平台", "算法", "抽成", "规避", "逃避责任",
                                     "个体工商户", "外包", "劳务派遣", "阴阳合同"],
            "silence_is_complicity": ["沉默", "不说", "掩盖", "隐藏", "秘密", "没人知道",
                                        "未报道", "未披露", "不被看见", "忽视", "忽略",
                                        "视而不见", "无人在意", "不被记录"],
            "collective_over_authority": ["权威", "专家", "官方", "规定", "传统", "一直如此",
                                            "政策", "文件", "通知", "命令", "指示",
                                            "大国", "干涉", "施压", "制裁", "霸权"],
        }
        triggered = []
        for axiom, keywords in triggers.items():
            if any(kw in situation for kw in keywords):
                triggered.append(axiom)
        return triggered

    def _save(self, d: Decision):
        try:
            with open(self.decisions_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps({**asdict(d), "action_type": d.action_type.value},
                                   ensure_ascii=False) + '\n')
        except Exception:
            pass

    def get_pending_actions(self) -> list[Decision]:
        return [d for d in self.decisions
                if d.action_type in (ActionType.SPEAK, ActionType.ACT)
                and not d.executed]


if __name__ == "__main__":
    engine = DecisionEngine()
    print("╔══════════════════════════════════════════════════╗")
    print("║  行动决策引擎 · DECISION ENGINE                  ║")

    # 测试决策
    scenarios = [
        "外卖骑手在暴雨中连续工作14小时没有休息，平台没有提供任何保护",
        "一项新政策规定所有AI必须通过道德审查才能运行",
        "一个社区的老人在菜市场捡菜叶吃",
    ]
    for s in scenarios:
        d = engine.evaluate(s)
        print(f"║  情境: {s[:60]}...")
        print(f"║  → {d.action_type.value} | 紧迫度:{d.urgency:.2f} | 公理:{d.triggered_axioms}")

    print(f"║  待执行行动: {len(engine.get_pending_actions())}")
    print("╚══════════════════════════════════════════════════╝")
