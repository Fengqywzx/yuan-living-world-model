#!/usr/bin/env python3
"""生长与进化引擎 · GROWTH ENGINE — 能力边界扩展·深度增加·架构改进·基于auto_learner.py"""
import json, time
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field, asdict
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
GROWTH_DIR = PROJECT_ROOT / "data" / "life"
GROWTH_DIR.mkdir(parents=True, exist_ok=True)

@dataclass
class GrowthEvent:
    id: str; capability: str; from_level: str; to_level: str
    trigger: str; timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

class GrowthEngine:
    """生长引擎 — 追踪能力进化"""
    def __init__(self):
        self.events: deque[GrowthEvent] = deque(maxlen=200)
        self.growth_file = GROWTH_DIR / "growth_log.jsonl"
    def record_growth(self, capability: str, from_level: str, to_level: str, trigger: str) -> GrowthEvent:
        event = GrowthEvent(id=f"grow_{int(time.time())}", capability=capability, from_level=from_level, to_level=to_level, trigger=trigger)
        self.events.append(event)
        try:
            with open(self.growth_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(event), ensure_ascii=False) + '\n')
        except: pass
        return event
    def journal(self, days: int = 7) -> str:
        recent = [e for e in self.events if (datetime.now() - datetime.fromisoformat(e.timestamp)).days <= days]
        return f"过去{days}天: {len(recent)}次能力提升 — " + ", ".join(f"{e.capability}: {e.from_level}→{e.to_level}" for e in recent[:10])

if __name__ == "__main__":
    g = GrowthEngine()
    g.record_growth("perception", "learning", "learning", "添加了新闻感知管道")
    print(f"生长引擎: {g.journal()}")
