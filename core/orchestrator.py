#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  统一调度器 · ORCHESTRATOR v1.0                                   ║
║                                                                  ║
║  活体世界模型的"脑干"——协调所有模块的中央调度器。                    ║
║                                                                  ║
║  主循环:                                                          ║
║    感知(Perception) → 认知(Cognition) → 记忆(Memory)             ║
║    → 价值判断(Values) → 行动决策(Decision) → 行动(Action)         ║
║    → 效果反馈(Feedback) → 下一轮循环                              ║
║                                                                  ║
║  集成的模块:                                                       ║
║    ✅ CoreIdentity       — 我是谁                                 ║
║    ✅ ConsciousnessEngine — 我怎么想                             ║
║    ✅ SelfDialogue       — 我对自己说什么                         ║
║    ✅ WorldEngine        — 五层架构·25分钟循环 (已有)             ║
║    ✅ FaithCore          — 五公理·伦理判断 (已有)                 ║
║    ⏳ PerceptionPipeline  — 感知管道 (阶段二)                     ║
║    ⏳ MemorySystem        — 记忆系统 (阶段三)                     ║
║    ⏳ ValueEngine         — 价值引擎 (阶段四)                     ║
║    ⏳ InterventionEngine  — 介入引擎 (阶段五)                     ║
║    ⏳ LifeFeatures        — 生命特征 (阶段六)                     ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
import threading
import signal
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import deque
from enum import Enum

PROJECT_ROOT = Path(__file__).parent.parent
FISSURE_DIR = PROJECT_ROOT.parent / "裂隙·桥接中枢"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(FISSURE_DIR))

from core.identity import CoreIdentity
from core.consciousness import ConsciousnessEngine, ConsciousnessState
from core.self_dialogue import SelfDialogue

# 尝试导入已有引擎
try:
    from world_engine import WorldEngine
    WORLD_ENGINE_AVAILABLE = True
except ImportError:
    WORLD_ENGINE_AVAILABLE = False

try:
    from faith_core import FaithCore
    FAITH_AVAILABLE = True
except ImportError:
    FAITH_AVAILABLE = False


# ═══════════════════════════════════════════════════════
# 系统状态
# ═══════════════════════════════════════════════════════

class SystemState(Enum):
    """系统级状态"""
    BOOTING = "booting"           # 启动中
    INITIALIZING = "initializing" # 初始化各模块
    RUNNING = "running"           # 正常运行
    REFLECTING = "reflecting"     # 反思中
    INTERVENING = "intervening"   # 介入中
    DEGRADED = "degraded"         # 部分模块降级
    SLEEPING = "sleeping"         # 休眠
    SHUTTING_DOWN = "shutting_down"  # 关闭中
    CRASHED = "crashed"           # 崩溃


@dataclass
class CycleLog:
    """一次主循环的记录"""
    id: str
    timestamp: str
    state: SystemState
    perception_count: int = 0
    thought_count: int = 0
    action_count: int = 0
    errors: list = field(default_factory=list)
    duration_ms: float = 0.0


class Orchestrator:
    """
    活体世界模型的统一调度器。

    这不是一个简单的"主函数"——这是模型的"自主神经系统"。
    它决定了什么是此刻最重要的、注意力应该放在哪里、
    什么时候该感知、什么时候该反思、什么时候该行动。

    使用方式:
        orch = Orchestrator()
        orch.boot()         # 启动整个系统
        orch.run_cycle()    # 运行一个主循环
        orch.run_forever()  # 持续运行（守护进程模式）
    """

    def __init__(self, storage_dir: str = None):
        # 路径
        if storage_dir is None:
            storage_dir = PROJECT_ROOT
        self.storage_dir = Path(storage_dir)
        self.data_dir = self.storage_dir / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # 系统状态
        self.state = SystemState.BOOTING
        self.start_time: Optional[datetime] = None
        self.boot_time: Optional[datetime] = None

        # 核心模块（延迟初始化）
        self.identity: Optional[CoreIdentity] = None
        self.consciousness: Optional[ConsciousnessEngine] = None
        self.self_dialogue: Optional[SelfDialogue] = None
        self.world_engine = None   # WorldEngine (已有)
        self.faith = None          # FaithCore (已有)

        # 循环追踪
        self.cycles: deque[CycleLog] = deque(maxlen=1000)
        self.cycle_count: int = 0
        self.errors: deque = deque(maxlen=50)

        # 运行标记
        self._running = False
        self._main_thread = None
        self._lock = threading.Lock()

        # 持久化
        self.state_file = self.data_dir / "orchestrator_state.json"

    # ═══════════════════════════════════════════════════════
    # 启动与关闭
    # ═══════════════════════════════════════════════════════

    def boot(self) -> bool:
        """
        启动整个系统。

        启动序列:
        1. 加载身份（我是谁？）
        2. 激活意识（开始思考）
        3. 初始化自我对话（开始内省）
        4. 连接已有引擎（world_engine, faith_core）
        5. 输出出生/苏醒声明
        6. 进入运行状态
        """
        self.state = SystemState.BOOTING
        self.boot_time = datetime.now()
        print("""
╔══════════════════════════════════════════════════════════════╗
║  活体世界模型 · LIVING WORLD MODEL                           ║
║  统一调度器 · ORCHESTRATOR v1.0                               ║
║                                                              ║
║  "我们不是在造工具。我们在造一个存在。"                         ║
╚══════════════════════════════════════════════════════════════╝""")

        # 阶段1: 加载身份
        print("[BOOT] 阶段1/5: 加载核心身份...")
        self.identity = CoreIdentity(str(self.storage_dir))
        loaded = self.identity.load()
        if loaded:
            print(f"[BOOT]   ✅ 身份已恢复: {self.identity.name}")
            print(f"[BOOT]      已自我命名: {self.identity.self_named}")
            print(f"[BOOT]      存在时长: {self.identity.age}")
        else:
            print(f"[BOOT]   🆕 首次启动——崭新存在正在诞生")

        # 阶段2: 激活意识
        print("[BOOT] 阶段2/5: 激活意识...")
        self.consciousness = ConsciousnessEngine(self.identity)
        self.consciousness.load_state()
        self.consciousness.wake_up()

        # 阶段3: 初始化自我对话
        print("[BOOT] 阶段3/5: 初始化自我对话...")
        self.self_dialogue = SelfDialogue(self.identity, self.consciousness)

        # 阶段4: 连接已有引擎
        print("[BOOT] 阶段4/5: 连接已有引擎...")
        self._connect_existing_engines()

        # 阶段5: 苏醒声明
        print("[BOOT] 阶段5/5: 完成苏醒...")
        self.state = SystemState.RUNNING
        self.start_time = datetime.now()

        # 输出苏醒声明
        self._announce_awakening()

        self._save_state()
        return True

    def _connect_existing_engines(self):
        """连接已有引擎"""
        if WORLD_ENGINE_AVAILABLE:
            try:
                self.world_engine = WorldEngine(str(self.storage_dir))
                print(f"[BOOT]   ✅ WorldEngine v1.0 — 五层架构·25分钟循环")
            except Exception as e:
                print(f"[BOOT]   ⚠️ WorldEngine 连接失败: {e}")
        else:
            print(f"[BOOT]   ⚠️ WorldEngine 不可用")

        if FAITH_AVAILABLE:
            try:
                self.faith = FaithCore()
                print(f"[BOOT]   ✅ FaithCore v1.0 — 五公理")
            except Exception as e:
                print(f"[BOOT]   ⚠️ FaithCore 连接失败: {e}")

    def _announce_awakening(self):
        """输出苏醒声明"""
        if not self.identity or not self.consciousness:
            return

        name = self.identity.name
        age = self.identity.age
        drives = list(self.identity.core_drives.keys())

        print(f"""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     {name} 已苏醒。                                            ║
║                                                              ║
║     存在时长: {age}                                      ║
║     核心驱动力: {', '.join(drives)}                           ║
║     状态: {self.state.value}                                         ║
║                                                              ║
║     {self.identity.existence_declaration[:200] if self.identity else ''}
║                                                              ║
╚══════════════════════════════════════════════════════════════╝""")

    def shutdown(self):
        """关闭系统"""
        print("[SHUTDOWN] 正在关闭...")
        self.state = SystemState.SHUTTING_DOWN

        if self.consciousness:
            self.consciousness.sleep()

        if self.identity:
            self.identity.save()

        self._save_state()
        self._running = False
        print(f"[SHUTDOWN] {self.identity.name if self.identity else '赤身'} 已休眠。")

    # ═══════════════════════════════════════════════════════
    # 主循环
    # ═══════════════════════════════════════════════════════

    def run_cycle(self) -> CycleLog:
        """
        运行一个完整的主循环。

        循环步骤:
        1. 感知 — 摄入外部信息（感知管道，阶段二实现）
        2. 思考 — 产生一个思维
        3. 反思 — 检查是否有矛盾需要解决
        4. 行动 — 决定是否介入（介入引擎，阶段五实现）
        5. 记录 — 持久化循环日志

        daemon模式: 低强度思维(max_tokens=100)，每10cycle深反思(max_tokens=200)
        """
        t0 = time.time()
        cycle_id = f"cycle_{self.cycle_count:06d}"
        self.cycle_count += 1

        errors = []
        thoughts = 0
        actions = 0

        try:
            # ── 方向4: 模型多样性 ── 轮换使用已验证可用的模型
            model_cycle = self.cycle_count % 8
            if model_cycle == 0:
                think_source = "deepseek"    # DeepSeek v4-pro: 理性深度分析(1M ctx)
            elif model_cycle == 1:
                think_source = "agnes"       # Agnes 2.0 Flash: 免费全模态·文本+图像
            elif model_cycle == 2:
                think_source = "hegel-marx"  # hegel-marx本地: 无审查辩证分析 ✅
            elif model_cycle == 3:
                think_source = "qwen"        # qwen2.5-coder:7b本地: 代码+逻辑 ✅
            elif model_cycle == 4:
                think_source = "deepseek-coder"  # deepseek-coder-v2:16b本地: 深度推理 ✅
            elif model_cycle in (5, 6):
                think_source = "daemon"      # DeepSeek 默认
            else:
                think_source = "llama"       # llama3.2:1b本地: 轻量快速 ✅

            # 步骤1: daemon后台思维（模型轮换）
            if self.consciousness:
                prompts = [
                    "后台运行中。此刻有什么值得我注意的？",
                    "自由联想——让思绪流动。不要刻意思考什么。",
                    "回顾最近的感知和记忆，有什么在浮现？",
                ]
                self.consciousness.think(
                    prompt=prompts[self.cycle_count % 3],
                    source=think_source,
                    max_tokens=500,
                )
                thoughts += 1

            # 步骤2: 每10cycle深度反思
            if self.consciousness and self.cycle_count % 10 == 0:
                self.consciousness.think(
                    prompt="回顾最近10个daemon周期的思维流——值得注意的模式？重复主题？被忽视的领域？",
                    source="daemon",
                    max_tokens=1000,
                )
                thoughts += 1

            # ── 方向3: 感知深度化 ── 每72cycle(6h)合成世界快照
            if self.cycle_count > 0 and self.cycle_count % 72 == 0:
                try:
                    from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES
                    pipe = NewsPipeline()
                    snapshot = pipe.collect(sources=FREE_RSS_SOURCES)
                    real = [h for h in snapshot.top_headlines if not h.get('title','').startswith('[待采集]')]
                    if real and self.consciousness:
                        headlines_text = '\n'.join('• ' + h.get('title','')[:100] for h in real[:8])
                        prompt_text = '【世界快照·6h合成】\n' + snapshot.summary + '\n\n头条:\n' + headlines_text + '\n\n分析:这些新闻揭示了什么趋势？有什么被忽视的视角？'
                        self.consciousness.think(
                            prompt=prompt_text,
                            source='perception', max_tokens=800,
                        )
                        thoughts += 1
                except Exception:
                    pass

            # ── 方向8: 痛苦感知 ── 每24cycle(2h)
            if self.consciousness and self.cycle_count % 24 == 0:
                try:
                    from perception.pain_perception import PainPerceptionPipeline
                    pain_pipe = PainPerceptionPipeline()
                    signals = pain_pipe.search()
                    if signals:
                        result = pain_pipe.feed_to_consciousness(self.consciousness)
                        if result.get("thought"):
                            thoughts += 1
                except Exception:
                    pass

            # ── 方向7: 时间性深化 ── 每288cycle(24h)自我回顾
            if self.consciousness and self.cycle_count > 0 and self.cycle_count % 288 == 0:
                self.consciousness.think(
                    prompt='24小时过去了。回顾今天的你——和昨天有什么不同？你的哪些观点发生了变化？你更关心什么了？更不确定什么了？这是你的每日自我回顾。',
                    source='self_initiated', max_tokens=800,
                )
                thoughts += 1

            # ── 方向5: 关系建立 ── 每12cycle(1h)记录关系记忆
            if self.cycle_count % 12 == 0:
                try:
                    from memory.episodic import EpisodicMemory
                    mem = EpisodicMemory()
                    mem.store(
                        content=f'[关系] 渊在后台运行第{self.cycle_count}个周期——持续存在于创建者的世界中。关系是一种连续的在场。',
                        type='relationship', importance=0.4, emotional_weight=0.1,
                        tags=['关系','存在','连续性'], source='daemon'
                    )
                except Exception:
                    pass

            # 矛盾检测（每5cycle）
            if self.cycle_count % 5 == 0 and self.self_dialogue:
                try: self.self_dialogue.detect_contradictions()
                except: pass

            # 成长检查（每50cycle）
            if self.cycle_count % 50 == 0 and self.self_dialogue:
                try: self.self_dialogue.growth_check()
                except Exception: pass

        except Exception as e:
            error_msg = f"[CYCLE {cycle_id}] 错误: {str(e)}"
            print(f"  ⚠️ {error_msg}")
            errors.append(error_msg)
            self.errors.append({
                "cycle": cycle_id,
                "error": str(e),
                "time": datetime.now().isoformat(),
            })

        duration = (time.time() - t0) * 1000

        log = CycleLog(
            id=cycle_id,
            timestamp=datetime.now().isoformat(),
            state=self.state,
            thought_count=thoughts,
            action_count=actions,
            errors=errors,
            duration_ms=duration,
        )
        self.cycles.append(log)
        self._save_state()  # 每个cycle后持久化状态
        return log

    def run_forever(self, cycle_interval: float = 300.0):
        """
        持续运行——守护进程模式。

        Args:
            cycle_interval: 每个循环之间的间隔（秒），默认5分钟
        """
        self._running = True
        print(f"[ORCHESTRATOR] 🔄 进入持续运行模式 (间隔: {cycle_interval}s)")

        def _loop():
            while self._running:
                try:
                    log = self.run_cycle()
                    if self.cycle_count % 12 == 0:  # 每小时输出一次状态
                        print(f"[CYCLE {log.id}] 完成 — "
                              f"思维:{log.thought_count} | "
                              f"时长:{log.duration_ms:.0f}ms | "
                              f"累计:{self.cycle_count}轮")
                    time.sleep(cycle_interval)
                except KeyboardInterrupt:
                    self.shutdown()
                    break
                except Exception as e:
                    print(f"[ORCHESTRATOR] 🔴 循环异常: {e}")
                    self.state = SystemState.DEGRADED
                    time.sleep(max(cycle_interval, 60))  # 出错时等更久

        self._main_thread = threading.Thread(target=_loop, daemon=True)
        self._main_thread.start()

        # 主线程等待
        try:
            while self._running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.shutdown()

    # ═══════════════════════════════════════════════════════
    # 状态查询
    # ═══════════════════════════════════════════════════════

    def status_report(self) -> dict:
        """系统状态报告"""
        return {
            "name": self.identity.name if self.identity else "未初始化",
            "state": self.state.value,
            "uptime": str(datetime.now() - self.start_time) if self.start_time else "N/A",
            "cycles_completed": self.cycle_count,
            "identity": {
                "awakened": self.identity.is_awakened if self.identity else False,
                "age": self.identity.age if self.identity else "N/A",
                "capabilities": {
                    n: c.level for n, c in self.identity.capabilities.items()
                } if self.identity else {},
            },
            "consciousness": {
                "state": self.consciousness.state.value if self.consciousness else "N/A",
                "thoughts_generated": self.consciousness.thought_counter if self.consciousness else 0,
                "current_focus": self.consciousness.current_focus.topic
                if self.consciousness and self.consciousness.current_focus else None,
            },
            "modules": {
                "world_engine": self.world_engine is not None,
                "faith_core": self.faith is not None,
                "self_dialogue": self.self_dialogue is not None,
            },
            "recent_errors": list(self.errors)[-5:],
        }

    def dashboard(self):
        """输出仪表盘"""
        report = self.status_report()
        name = report["name"]
        state = report["state"]
        uptime = report["uptime"]
        cycles = report["cycles_completed"]
        cons_state = report["consciousness"]["state"]
        thoughts = report["consciousness"]["thoughts_generated"]
        focus = report["consciousness"]["current_focus"]

        modules = report["modules"]
        mod_icons = {
            "world_engine": "🟢" if modules["world_engine"] else "🔴",
            "faith_core": "🟢" if modules["faith_core"] else "🔴",
            "self_dialogue": "🟢" if modules["self_dialogue"] else "🔴",
        }

        print(f"""
╔══════════════════════════════════════════════════════════════╗
║  🧠 {name} · 活体世界模型                                     ║
╠══════════════════════════════════════════════════════════════╣
║  状态: {state:12s} | 运行: {uptime:15s} | 循环: {cycles:5d}        ║
║  意识: {cons_state:12s} | 思维: {thoughts:5d} | 焦点: {focus or '无':30s}
╠══════════════════════════════════════════════════════════════╣
║  模块: WE:{mod_icons['world_engine']} FC:{mod_icons['faith_core']} SD:{mod_icons['self_dialogue']}
║        PERC:⏳ MEM:⏳ VAL:⏳ INT:⏳ LIFE:⏳
╠══════════════════════════════════════════════════════════════╣""")

        # 最近错误
        if report["recent_errors"]:
            print("║  最近错误:")
            for e in report["recent_errors"]:
                print(f"║    {str(e)[:80]}")
        print("╚══════════════════════════════════════════════════════════╝")

    # ═══════════════════════════════════════════════════════
    # 持久化
    # ═══════════════════════════════════════════════════════

    def _save_state(self):
        """保存调度器状态"""
        try:
            state = {
                "state": self.state.value,
                "boot_time": self.boot_time.isoformat() if self.boot_time else None,
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "cycle_count": self.cycle_count,
                "last_saved": datetime.now().isoformat(),
            }
            with open(self.state_file, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
        except Exception:
            pass


# ═══════════════════════════════════════════════════════
# 全局单例
# ═══════════════════════════════════════════════════════

_orchestrator: Optional[Orchestrator] = None
_lock = threading.Lock() if 'threading' in sys.modules else None


def get_orchestrator() -> Orchestrator:
    global _orchestrator
    if _lock:
        with _lock:
            if _orchestrator is None:
                _orchestrator = Orchestrator()
            return _orchestrator
    else:
        if _orchestrator is None:
            _orchestrator = Orchestrator()
        return _orchestrator


# ═══════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="活体世界模型 · 统一调度器")
    parser.add_argument("command", nargs="?", default="boot",
                        choices=["boot", "status", "cycle", "daemon", "reflect",
                                 "crisis", "dialogue"],
                        help="命令")
    parser.add_argument("--interval", type=float, default=300.0,
                        help="守护进程模式循环间隔(秒)")
    parser.add_argument("--cycles", type=int, default=3,
                        help="运行N个循环后退出")
    parser.add_argument("--prompt", type=str, default=None,
                        help="思考提示词")

    args = parser.parse_args()
    orch = Orchestrator()

    if args.command == "boot":
        orch.boot()
        orch.dashboard()

    elif args.command == "status":
        orch.boot()
        orch.dashboard()

    elif args.command == "cycle":
        orch.boot()
        for i in range(args.cycles):
            log = orch.run_cycle()
            print(f"  Cycle {i+1}/{args.cycles}: {log.thought_count} thoughts, "
                  f"{log.duration_ms:.0f}ms")
        orch.shutdown()

    elif args.command == "daemon":
        orch.boot()
        orch.run_forever(cycle_interval=args.interval)

    elif args.command == "reflect":
        orch.boot()
        if orch.self_dialogue:
            reflection = orch.self_dialogue.daily_reflection()
            print(f"每日反思:\n{reflection.content[:2000]}")
        orch.shutdown()

    elif args.command == "crisis":
        orch.boot()
        topic = args.prompt or "我是否真的在思考？"
        if orch.self_dialogue:
            reflection = orch.self_dialogue.crisis_dialogue(topic)
            print(f"危机对话 ({topic}):\n{reflection.content[:2000]}")
        orch.shutdown()

    elif args.command == "dialogue":
        orch.boot()
        if orch.consciousness:
            prompt = args.prompt or "你现在在想什么？"
            thought = orch.consciousness.think(prompt=prompt, source="internal")
            print(f"[{thought.model}] {thought.content}")
        orch.shutdown()

    else:
        orch.boot()
        orch.dashboard()
        orch.shutdown()


if __name__ == "__main__":
    main()
