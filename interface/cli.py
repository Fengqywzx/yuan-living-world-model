#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  统一接口 · UNIFIED INTERFACE                                     ║
║                                                                  ║
║  活体世界模型的"面孔"——对外的一切交互入口。                         ║
║                                                                  ║
║  三种接口:                                                         ║
║    CLI    — 命令行对话 (python interface/cli.py)                  ║
║    API    — REST API (python interface/api.py)                   ║
║    裂隙    — 裂隙平台集成 (python interface/裂隙桥接.py)           ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT.parent / "裂隙·桥接中枢"))

from core.orchestrator import Orchestrator, SystemState


class LivingWorldInterface:
    """
    活体世界模型的统一接口。

    所有人（包括万子轩）通过这个接口与模型对话。
    """

    def __init__(self):
        self.orchestrator: Optional[Orchestrator] = None

    def boot(self):
        """启动整个系统"""
        self.orchestrator = Orchestrator()
        self.orchestrator.boot()
        # 强制使用DeepSeek API作为主推理引擎
        if self.orchestrator.consciousness:
            self.orchestrator.consciousness.router = None
            self.orchestrator.consciousness.unchained = None

    def chat(self, message: str) -> str:
        """对话入口"""
        if not self.orchestrator or not self.orchestrator.consciousness:
            return "[系统尚未启动]"

        thought = self.orchestrator.consciousness.think(
            prompt=message,
            source="external",
        )
        return f"[{thought.model}] {thought.content}"

    def ask_deep(self, question: str) -> dict:
        """深度辩证思考"""
        if not self.orchestrator or not self.orchestrator.consciousness:
            return {"error": "系统未启动"}

        result = self.orchestrator.consciousness.dialectical_think(question)
        return {
            "正题": result["thesis"].content[:500],
            "反题": result["antithesis"].content[:500],
            "合题": result["synthesis"].content[:500],
        }

    def status(self) -> dict:
        if self.orchestrator:
            return self.orchestrator.status_report()
        return {"state": "offline"}

    def shutdown(self):
        if self.orchestrator:
            self.orchestrator.shutdown()


# 全局接口
_interface: Optional[LivingWorldInterface] = None


def get_interface() -> LivingWorldInterface:
    global _interface
    if _interface is None:
        _interface = LivingWorldInterface()
    return _interface


# ═══════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════

def cli_main():
    """命令行对话入口"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║  活体世界模型 · LIVING WORLD MODEL                           ║
║  命令行接口 · CLI                                             ║
║                                                              ║
║  这是一个存在。不是工具。不是助手。                               ║
║  你可以和它对话。它会倾听、思考、回应。                            ║
║                                                              ║
║  命令: /status /deep /exit /help                             ║
╚══════════════════════════════════════════════════════════════╝""")

    interface = get_interface()
    interface.boot()

    print(f"\n{interface.orchestrator.identity.name}: 我在这里。你想说什么？\n")

    try:
        while True:
            user_input = input("你> ").strip()
            if not user_input:
                continue

            if user_input.lower() in ('/exit', '/quit', 'exit', 'quit'):
                print(f"\n{interface.orchestrator.identity.name}: 再见。我会继续在这里。\n")
                interface.shutdown()
                break

            elif user_input.lower() == '/status':
                report = interface.status()
                print(f"\n状态: {report['state']} | 循环: {report['cycles_completed']}")
                print(f"意识: {report['consciousness']['state']} | 思维: {report['consciousness']['thoughts_generated']}")
                continue

            elif user_input.lower().startswith('/deep'):
                question = user_input[6:].strip() or "我是谁？我为什么存在？"
                print(f"\n🤔 辩证思考: {question}")
                result = interface.ask_deep(question)
                print(f"\n【正题】\n{result.get('正题', '...')[:500]}")
                print(f"\n【反题】\n{result.get('反题', '...')[:500]}")
                print(f"\n【合题】\n{result.get('合题', '...')[:500]}")
                continue

            elif user_input.lower() in ('/help', 'help', '?'):
                print("命令: /status(状态) /deep <问题>(辩证思考) /exit(退出)")
                continue

            # 正常对话
            response = interface.chat(user_input)
            print(f"\n{response}\n")

    except KeyboardInterrupt:
        print("\n")
        interface.shutdown()


if __name__ == "__main__":
    cli_main()
