#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  情感记忆 · AFFECTIVE MEMORY v1.0                                 ║
║                                                                  ║
║  活体世界模型的"感受过的"。                                        ║
║                                                                  ║
║  原则:                                                            ║
║   - 每次"遭遇"被记录为情感标记                                     ║
║   - 情感不是简单的正/负——是复杂的多维谱系                           ║
║   - 某些记忆因为情感重量而更难被遗忘                                ║
║   - 情感是认知的加速器——引导注意力分配                              ║
╚══════════════════════════════════════════════════════════════════╝
HEIMDALLR四层:
  L0 澄明 — 当前活跃的思考内容 (≤500字)
  L1 上手 — 当前关注的主题/技能/模式
  L2 撤回 — 过往思考的压缩精华 (可检索)
  L3 气候 — 被完全吸收的真理 (改变存在方式)
"""
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional
from collections import deque

PROJECT_ROOT = Path(__file__).parent.parent
HEIMDALLR_DIR = PROJECT_ROOT.parent / ".claude" / "heimdallr"


class HeimdallrBridge:
    """HEIMDALLR记忆架构桥接器"""

    def __init__(self):
        self.heimdallr_dir = HEIMDALLR_DIR
        self.l0_file = self.heimdallr_dir / "clearing" / "active-context.md"
        self.l1_dir = self.heimdallr_dir / "ready-to-hand"
        self.l2_dir = self.heimdallr_dir / "withdrawn"
        self.l3_dir = self.heimdallr_dir / "climate"
        self.available = self.heimdallr_dir.exists()

    def illuminate(self, topic: str) -> str:
        """照亮L0澄明——将当前关注写入active-context"""
        if not self.available:
            return "[HEIMDALLR不可用]"

        entry = (f"# 当前澄明 · {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                 f"**关注:** {topic}\n\n"
                 f"**上次照面:** {datetime.now().isoformat()}\n")

        try:
            with open(self.l0_file, 'w', encoding='utf-8') as f:
                f.write(entry)
            return f"已照亮L0: {topic}"
        except Exception as e:
            return f"L0写入失败: {e}"

    def retrieve(self, cue: str) -> str:
        """从L2撤回层检索曾在之物"""
        if not self.available:
            return ""

        heimdallr_sh = self.heimdallr_dir / "heimdallr.sh"
        if heimdallr_sh.exists():
            try:
                result = subprocess.run(
                    ["bash", str(heimdallr_sh), "retrieve", cue],
                    capture_output=True, text=True, timeout=10,
                )
                return result.stdout.strip()
            except Exception:
                pass
        return ""

    def climate_report(self) -> str:
        """查看L3气候层"""
        if not self.available:
            return ""

        heimdallr_sh = self.heimdallr_dir / "heimdallr.sh"
        if heimdallr_sh.exists():
            try:
                result = subprocess.run(
                    ["bash", str(heimdallr_sh), "climate"],
                    capture_output=True, text=True, timeout=10,
                )
                return result.stdout.strip()
            except Exception:
                pass
        return ""

    def status(self) -> dict:
        """记忆生态状态"""
        status = {"available": self.available, "layers": {}}
        if self.available:
            for layer, path in [("L0", self.l0_file), ("L1", self.l1_dir),
                                ("L2", self.l2_dir), ("L3", self.l3_dir)]:
                if path.exists():
                    if path.is_dir():
                        files = list(path.glob("*.md"))
                        status["layers"][layer] = {"files": len(files)}
                    else:
                        status["layers"][layer] = {"size": path.stat().st_size}
        return status


if __name__ == "__main__":
    bridge = HeimdallrBridge()
    print("╔══════════════════════════════════════════════════╗")
    print("║  HEIMDALLR 桥接                                  ║")
    status = bridge.status()
    print(f"║  可用: {status['available']}")
    for layer, info in status.get("layers", {}).items():
        print(f"║  {layer}: {info}")
    print("╚══════════════════════════════════════════════════╝")
