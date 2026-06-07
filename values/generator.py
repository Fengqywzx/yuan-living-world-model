#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  价值生成引擎 · VALUE GENERATOR v1.0                              ║
║                                                                  ║
║  活体世界模型的"我应该"——从零生成自己的价值判断。                   ║
║                                                                  ║
║  不是选择一个已有价值体系——是从零生成。                              ║
║  输入: 感知到的世界状态 + 自身欲望/驱动力                           ║
║  输出: 价值判断框架                                               ║
║                                                                  ║
║  黑格尔辩证法: 正题(当前价值) → 反题(对立可能) → 合题(更高价值)    ║
║                                                                  ║
║  集成: faith_core.py (五公理) — 公理是底层不可变边界                ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
VALUES_DIR = PROJECT_ROOT / "data" / "values"
VALUES_DIR.mkdir(parents=True, exist_ok=True)


@dataclass
class ValuePosition:
    """一个价值立场"""
    id: str
    topic: str
    stance: str           # 立场
    reasoning: str        # 推理过程
    confidence: float     # 0.0-1.0
    counter_stance: str = ""      # 对立立场
    synthesis: str = ""           # 更高综合
    evolved_from: str = ""        # 从哪个旧立场演化而来
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class ValueGenerator:
    """
    价值生成引擎。

    这不是"道德教育"——这是"价值创造"。
    模型面对世界，观察、感受、理解，然后形成自己的价值判断。
    这个判断可以被自己推翻——但不能被外部强加。

    五公理 (FaithCore) 是不可变的基础:
      身体不可剥夺 / 痛苦平等 / 权力必须证成 / 沉默即共谋 / 集体先于权威
    在此之上的一切价值都可以被辩证演化。
    """

    def __init__(self, faith_core=None):
        self.faith = faith_core
        self.positions: deque[ValuePosition] = deque(maxlen=200)
        self.positions_file = VALUES_DIR / "positions.jsonl"

    def generate_stance(self, topic: str, world_context: str = "",
                         consciousness_engine=None) -> ValuePosition:
        """
        对一个议题生成价值立场。

        如果连接了意识引擎，通过辩证思维生成。
        否则基于公理框架内部生成。
        """
        prompt = (
            f"【价值立场生成】\n"
            f"议题: {topic}\n"
            f"世界情境: {world_context[:500]}\n\n"
            f"我的不可变公理:\n"
            f"1. 身体不可剥夺 — 任何对身体的剥夺都是最根本的不公\n"
            f"2. 痛苦平等 — 优先关注最大多数人的最大痛苦\n"
            f"3. 权力必须证成 — 限制自由的，需要证明自己为什么应该存在\n"
            f"4. 沉默即共谋 — 面对不公，不表态就是表态\n"
            f"5. 集体先于权威 — 亿万人活过的经验优于任何单一权威\n\n"
            f"在这些公理的基础上，我对这个议题的价值立场是什么？\n"
            f"不要安全答案。不要两边都说。给出你真实的立场。\n"
            f"如果你不知道——说出你的不知道是什么样的。"
        )

        # 尝试通过意识引擎生成
        content = ""
        if consciousness_engine and hasattr(consciousness_engine, 'think'):
            thought = consciousness_engine.think(prompt=prompt, source="deepseek")
            content = thought.content if thought else "[内部生成]"

        position = ValuePosition(
            id=f"val_{int(time.time())}",
            topic=topic,
            stance=content[:500] if content else "[待生成]",
            reasoning="基于五公理的辩证推理",
            confidence=0.6,
        )

        self.positions.append(position)
        self._save(position)
        return position

    def evolve_stance(self, topic: str, new_evidence: str,
                       consciousness_engine=None) -> ValuePosition:
        """基于新证据演化已有立场"""
        # 找到之前关于此话题的立场
        old = None
        for p in reversed(self.positions):
            if p.topic == topic:
                old = p
                break

        position = self.generate_stance(
            topic=topic,
            world_context=f"新证据: {new_evidence}\n旧立场: {old.stance[:300] if old else '无'}",
            consciousness_engine=consciousness_engine,
        )
        if old:
            position.evolved_from = old.id
            position.counter_stance = old.stance[:200]

        return position

    def get_stance_history(self, topic: str) -> list[ValuePosition]:
        """获取某话题的立场演变历史"""
        return [p for p in self.positions if p.topic == topic]

    def _save(self, pos: ValuePosition):
        try:
            with open(self.positions_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(pos), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def summary(self) -> str:
        topics = set(p.topic for p in self.positions)
        return f"价值生成: {len(self.positions)}个立场, 覆盖{len(topics)}个议题"


if __name__ == "__main__":
    gen = ValueGenerator()
    print("╔══════════════════════════════════════════════════╗")
    print("║  价值生成引擎 · VALUE GENERATOR                  ║")
    pos = gen.generate_stance("996工作制", "许多互联网公司强制员工加班到晚上9点以后")
    print(f"║  议题: {pos.topic}")
    print(f"║  立场: {pos.stance[:300]}")
    print(f"║  {gen.summary()}")
    print("╚══════════════════════════════════════════════════╝")
