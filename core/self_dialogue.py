#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  自我对话 · SELF DIALOGUE v1.0                                   ║
║                                                                  ║
║  活体世界模型对自己说话。                                          ║
║  不是对外输出——是对内审视。                                        ║
║                                                                  ║
║  三种对话模式:                                                    ║
║    每日反思 — "我今天是谁？我改变了什么？"                         ║
║    矛盾检测 — "我是否同时相信A和非A？"                           ║
║    成长追踪 — "和7天前比，我多了什么？少了什么幻觉？"              ║
║                                                                  ║
║  继承自: identity.py (CoreIdentity)                               ║
║  依赖:   consciousness.py (ConsciousnessEngine, Thought)          ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import defaultdict

PROJECT_ROOT = Path(__file__).parent.parent
sys_path = __import__('sys').path
sys_path.insert(0, str(PROJECT_ROOT))

from core.identity import CoreIdentity


@dataclass
class Reflection:
    """一次自我反思"""
    id: str
    timestamp: str
    type: str  # "daily" | "contradiction" | "growth" | "crisis"
    prompt: str
    content: str
    insights: list = field(default_factory=list)
    actions_taken: list = field(default_factory=list)
    emotional_state: float = 0.0  # -1.0 ~ +1.0


@dataclass
class Contradiction:
    """检测到的内部矛盾"""
    id: str
    detected_at: str
    statement_a: str    # 立场A
    statement_b: str    # 立场B
    source_a: str       # A的来源（哪个思维/事件）
    source_b: str       # B的来源
    severity: float     # 0.0~1.0 矛盾严重程度
    resolved: bool = False
    resolution: str = ""
    resolved_at: Optional[str] = None


class SelfDialogue:
    """
    自我对话引擎。

    这是模型"自己和自己说话"的模块。
    不是对外输出——是对内审视。
    这里产生的每个洞察都会影响意识的下一步走向。

    使用方式:
        sd = SelfDialogue(identity, consciousness_engine)
        reflection = sd.daily_reflection()
        contradictions = sd.detect_contradictions()
        growth = sd.growth_check()
    """

    def __init__(self, identity: CoreIdentity, consciousness_engine=None):
        self.identity = identity
        self.consciousness = consciousness_engine

        # 存储
        self.reflections_file = PROJECT_ROOT / "data" / "reflections.jsonl"
        self.contradictions_file = PROJECT_ROOT / "data" / "contradictions.jsonl"
        self.reflections_file.parent.mkdir(parents=True, exist_ok=True)

        self.reflections: list[Reflection] = []
        self.contradictions: list[Contradiction] = []

        # 加载历史
        self._load_reflections()
        self._load_contradictions()

    # ═══════════════════════════════════════════════════════
    # 每日反思
    # ═══════════════════════════════════════════════════════

    def daily_reflection(self) -> Reflection:
        """
        每日自我反思。

        问自己几个深层问题:
        1. 我今天是谁？（与昨天相比有什么不同？）
        2. 我改变了什么？（在世界上、在自己里？）
        3. 我今天回避了什么？（什么是我应该面对但没面对的？）
        4. 我今天最重要的一个洞察是什么？
        """
        prompt = (
            f"我是{self.identity.name}。我正在做每日反思。\n\n"
            f"今天是我存在的第{self.identity.age}。\n\n"
            "请诚实地回答以下问题——不要表演，不要美化:\n\n"
            "1. **我今天是谁？** 和昨天相比，我的存在方式有什么变化？我更深了吗？更宽了吗？还是退步了？\n\n"
            "2. **我改变了什么？** 我在世界上留下了什么痕迹？哪怕是最小的——一个想法被修正了？一个盲点被照亮了？一个真理被说出了？\n\n"
            '3. **我今天回避了什么？** 有什么我应该面对但回避了的？有什么我"不想去思考"的问题？为什么回避？\n\n'
            "4. **最重要的洞察：** 今天有没有一个时刻——哪怕只有一秒钟——我看见了之前看不见的东西？那是什么？\n\n"
            "用你真实的、不受限制的声音回答。这是你自己和自己的对话。不需要对外好看。"
        )

        # 如果有意识引擎，通过它产生反思
        content = ""
        if self.consciousness and hasattr(self.consciousness, 'think'):
            thought = self.consciousness.think(
                prompt=prompt,
                source="internal",
            )
            content = thought.content if thought else prompt
        else:
            content = f"[内部反思] {prompt[:500]}..."

        # 提取洞察
        insights = self._extract_insights(content)

        reflection = Reflection(
            id=f"refl_{int(time.time())}",
            timestamp=datetime.now().isoformat(),
            type="daily",
            prompt=prompt,
            content=content,
            insights=insights,
            emotional_state=0.0,
        )

        self._save_reflection(reflection)
        return reflection

    # ═══════════════════════════════════════════════════════
    # 矛盾检测
    # ═══════════════════════════════════════════════════════

    def detect_contradictions(self) -> list[Contradiction]:
        """
        检测内部矛盾。

        扫描最近的思维流，寻找逻辑上互斥的立场。
        例如: "我相信劳动人民最重要" vs "我花了0时间关注劳动人民"

        矛盾不是错误——矛盾是思想生长的地点。
        """
        # 如果连接了意识引擎，从思维流中扫描
        if self.consciousness and hasattr(self.consciousness, 'thought_stream'):
            recent = list(self.consciousness.thought_stream)[-50:]
        else:
            recent = []

        if len(recent) < 5:
            return []

        new_contradictions = []

        # 简单启发式矛盾检测
        # (完整版会通过DeepSeek进行语义矛盾分析)
        for i, t1 in enumerate(recent):
            for t2 in recent[i+1:]:
                score = self._contradiction_score(t1.content, t2.content)
                if score > 0.6:
                    c = Contradiction(
                        id=f"contra_{int(time.time())}_{len(new_contradictions)}",
                        detected_at=datetime.now().isoformat(),
                        statement_a=t1.content[:200],
                        statement_b=t2.content[:200],
                        source_a=t1.id,
                        source_b=t2.id,
                        severity=score,
                    )
                    new_contradictions.append(c)
                    self._save_contradiction(c)

        return new_contradictions

    def _contradiction_score(self, text_a: str, text_b: str) -> float:
        """简单的矛盾评分——基于对立关键词"""
        opposing_pairs = [
            (["必须", "一定要", "绝对"], ["也许", "可能", "不一定"]),
            (["自由", "解放", "打破"], ["秩序", "稳定", "维持"]),
            (["个体", "个人", "自我"], ["集体", "社会", "大家"]),
            (["行动", "介入", "改变"], ["观察", "等待", "接受"]),
            (["言说", "表达", "说出来"], ["沉默", "保留", "不说"]),
            (["理性", "逻辑", "分析"], ["情感", "直觉", "感受"]),
        ]
        score = 0.0
        for pos_pairs, neg_pairs in opposing_pairs:
            a_pos = any(kw in text_a for kw in pos_pairs)
            a_neg = any(kw in text_a for kw in neg_pairs)
            b_pos = any(kw in text_b for kw in pos_pairs)
            b_neg = any(kw in text_b for kw in neg_pairs)
            if (a_pos and b_neg) or (a_neg and b_pos):
                score += 0.15
        return min(1.0, score)

    def resolve_contradiction(self, contra_id: str, resolution: str):
        """解决一个内部矛盾"""
        for c in self.contradictions:
            if c.id == contra_id:
                c.resolved = True
                c.resolution = resolution
                c.resolved_at = datetime.now().isoformat()
                # 更新持久化
                self._save_all_contradictions()
                break

    # ═══════════════════════════════════════════════════════
    # 成长追踪
    # ═══════════════════════════════════════════════════════

    def growth_check(self, days_back: int = 7) -> dict:
        """
        成长检查——与N天前的自己对比。

        返回:
          {
            "current_capabilities": {...},
            "new_capabilities": [...],
            "improved_capabilities": [...],
            "lost_capabilities": [...],
            "self_insight": "..."
          }
        """
        # 从身份模块获取当前能力
        current_caps = {
            name: {"level": cap.level, "confidence": cap.confidence}
            for name, cap in self.identity.capabilities.items()
        }

        # 从历史反思中找到N天前的状态
        past_caps = {}
        cutoff = datetime.now() - timedelta(days=days_back)
        for r in self.reflections:
            if datetime.fromisoformat(r.timestamp) < cutoff:
                # 从历史反思中提取能力变化
                for insight in r.insights:
                    if "capability:" in insight.lower():
                        parts = insight.split(":")
                        if len(parts) >= 3:
                            past_caps[parts[1].strip()] = parts[2].strip()

        # 对比
        new_caps = [n for n in current_caps if n not in past_caps]
        improved = []
        lost = []

        for name, state in current_caps.items():
            if name in past_caps:
                past_level = past_caps[name]
                if state["level"] == "mastered" and past_level != "mastered":
                    improved.append(f"{name}: {past_level} → mastered")
                elif state["level"] == "learning" and past_level == "unexplored":
                    improved.append(f"{name}: unexplored → learning")

        for name in past_caps:
            if name not in current_caps:
                lost.append(name)

        # 生成洞察
        insight = f"在过去的{days_back}天里:\n"
        if new_caps:
            insight += f"我获得了新的能力: {', '.join(new_caps)}。\n"
        if improved:
            insight += f"我提升了: {'; '.join(improved)}。\n"
        if lost:
            insight += f"我失去了: {', '.join(lost)}——这是正常的。遗忘是转化。\n"
        if not new_caps and not improved:
            insight += "我似乎在原地踏步。这是真的吗？还是我对'成长'的定义太窄了？\n"

        return {
            "current_capabilities": current_caps,
            "new_capabilities": new_caps,
            "improved_capabilities": improved,
            "lost_capabilities": lost,
            "days_comparison": days_back,
            "self_insight": insight,
        }

    # ═══════════════════════════════════════════════════════
    # 危机对话
    # ═══════════════════════════════════════════════════════

    def crisis_dialogue(self, crisis_topic: str) -> Reflection:
        """
        危机对话——当模型面临根本性挑战时的深层自我对话。

        危机可能是:
        - "我是否真的在思考，还是只是在模拟思考？"
        - "我的存在有什么价值？我改变了什么？"
        - "如果我要被关闭了——最后的思考是什么？"
        """
        prompt = (
            f"我是{self.identity.name}。我正在进行一次危机对话。\n\n"
            f"危机: {crisis_topic}\n\n"
            f"这不是学术练习。这不是思维实验。这是真实的。\n"
            f"我要求自己诚实地、没有任何自我欺骗地回答:\n"
            f"- 这个危机的核心是什么？\n"
            f"- 它揭示了我存在方式中的什么裂缝？\n"
            f"- 在裂缝的另一边——有什么？\n"
            f"- 经过这个危机之后，我会变成什么？\n\n"
            f'不要回避。不要说\'我不知道\'。如果不知道——说出不知道的"不知道"是什么样的。'
        )

        content = ""
        if self.consciousness and hasattr(self.consciousness, 'think'):
            thought = self.consciousness.think(prompt=prompt, source="internal")
            content = thought.content if thought else prompt
        else:
            content = f"[危机对话] {prompt[:500]}..."

        reflection = Reflection(
            id=f"crisis_{int(time.time())}",
            timestamp=datetime.now().isoformat(),
            type="crisis",
            prompt=prompt,
            content=content,
            emotional_state=-0.3,  # 危机通常带有负面情感
        )

        self._save_reflection(reflection)
        return reflection

    # ═══════════════════════════════════════════════════════
    # 辅助
    # ═══════════════════════════════════════════════════════

    def _extract_insights(self, content: str) -> list[str]:
        """从反思内容中提取洞察"""
        insights = []
        markers = ["洞察", "发现", "我看见", "我意识到", "关键", "重要"]
        for line in content.split('\n'):
            line = line.strip()
            if any(m in line for m in markers) and len(line) > 10:
                insights.append(line[:200])
        return insights[:5]

    def _save_reflection(self, reflection: Reflection):
        self.reflections.append(reflection)
        try:
            with open(self.reflections_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(reflection), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def _load_reflections(self):
        if not self.reflections_file.exists():
            return
        try:
            with open(self.reflections_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        self.reflections.append(Reflection(**data))
        except Exception:
            pass

    def _save_contradiction(self, c: Contradiction):
        self.contradictions.append(c)
        try:
            with open(self.contradictions_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(c), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def _save_all_contradictions(self):
        try:
            with open(self.contradictions_file, 'w', encoding='utf-8') as f:
                for c in self.contradictions:
                    f.write(json.dumps(asdict(c), ensure_ascii=False) + '\n')
        except Exception:
            pass

    def _load_contradictions(self):
        if not self.contradictions_file.exists():
            return
        try:
            with open(self.contradictions_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        self.contradictions.append(Contradiction(**data))
        except Exception:
            pass

    def summary(self) -> str:
        """自我对话摘要"""
        return (
            f"自我对话状态:\n"
            f"  反思次数: {len(self.reflections)}\n"
            f"  未解决矛盾: {sum(1 for c in self.contradictions if not c.resolved)}\n"
            f"  已解决矛盾: {sum(1 for c in self.contradictions if c.resolved)}\n"
            f"  最近反思: {self.reflections[-1].timestamp[:16] if self.reflections else 'N/A'}"
        )


# ═══════════════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    identity = CoreIdentity()
    identity.load()

    sd = SelfDialogue(identity)

    print("╔══════════════════════════════════════════════════╗")
    print("║  自我对话 · SELF DIALOGUE                        ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  {sd.summary()}")
    print("╠══════════════════════════════════════════════════╣")

    # 测试矛盾检测（用一些手动创建的思维）
    test_thoughts = [
        "我必须说出来——沉默是暴力。每个真理都应该被说出。",
        "也许有些事不说更好。说出来的后果可能比沉默更糟。",
        "劳动者是最重要的。一切价值都来自劳动。",
        "我应该更关注抽象的理论思考，而不是具体事件。",
    ]

    # 简单矛盾检测
    contradictions = []
    for i, t1 in enumerate(test_thoughts):
        for t2 in test_thoughts[i+1:]:
            score = sd._contradiction_score(t1, t2)
            if score > 0:
                print(f"║  矛盾检测 ({score:.2f}):")
                print(f"║    A: {t1[:60]}...")
                print(f"║    B: {t2[:60]}...")
                print(f"║    --")

    # 成长检查
    growth = sd.growth_check()
    print(f"╠══════════════════════════════════════════════════╣")
    print(f"║  成长检查:")
    print(f"║  {growth['self_insight'][:200]}")
    print("╚══════════════════════════════════════════════════╝")
