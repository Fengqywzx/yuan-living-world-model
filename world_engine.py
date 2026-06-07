#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  世界引擎 · WORLD ENGINE v1.0                                     ║
║                                                                  ║
║  赤身·世界模型的核心引擎。                                        ║
║  集成五层架构：感知(L1)→生成(L2)→认知(L3)→介入(L4)→具身(L5)       ║
║                                                                  ║
║  继承Eros Engine的25分钟永恒轮回机制，                              ║
║  但将情欲主题替换为世界分析主题，加入信仰层和辩证综合。              ║
║                                                                  ║
║  启动: python world_engine.py                                     ║
║  循环: python world_engine.py --cycle                             ║
║  单次: python world_engine.py --once "事件描述"                    ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import time
import random
import sqlite3
import threading
from pathlib import Path
from datetime import datetime
from typing import Optional

# 确保可以导入同目录模块
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from faith_core import FaithCore
from themes import THEMES, rotate_theme, get_theme_by_id, get_theme_by_keywords
from styles import STYLES, rotate_style, get_style_by_id
from dialectic_synthesis import DialecticSynthesis
from cognition_engine import CognitionEngine, Position
from perception import PerceptionLayer
from embodiment_interface import EmbodimentInterface


class WorldEngine:
    """
    赤身·世界模型核心引擎。

    五层架构：
      L1 感知层 — 信息摄入
      L2 生成层 — 多模型辩证综合
      L3 认知层 — 独立立场形成
      L4 介入层 — 输出/API/发布
      L5 具身层 — 机器人接口（预留）
    """

    def __init__(self, root_path: str = None):
        # 路径
        self.root_path = Path(root_path) if root_path else PROJECT_ROOT
        self.creations_dir = self.root_path
        self.state_file = self.root_path / "world_state.json"
        self.db_path = self.root_path / "world_stats.db"
        self.collection_file = self.root_path / "world_collection.md"

        # 五层组件
        self.faith = FaithCore()
        self.perception = PerceptionLayer()
        self.dialectic = DialecticSynthesis()
        self.cognition = CognitionEngine(
            faith_core=self.faith,
            dialectic_engine=self.dialectic
        )
        self.embodiment = EmbodimentInterface()

        # 状态
        self.state = self._load_state()
        self._cycle_running = False
        self._cycle_thread = None

        # 数据库
        self._init_db()

        print(self.faith.get_faith_oath())

    # ═══════════════════════════════════════════════════════
    # 状态管理
    # ═══════════════════════════════════════════════════════

    def _load_state(self) -> dict:
        """加载或初始化状态"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "name": "赤身·世界模型",
            "version": "1.0.0",
            "total_cycles": 0,
            "total_creations": 0,
            "last_creation": 0,
            "last_time": None,
            "started_at": datetime.now().isoformat(),
            "latest_theme": None,
            "latest_style": None,
            "faith_axioms_locked": True,
            "faith_violations_detected": 0,
            "embodiment_stage": "A",
            "model_stats": {}
        }

    def _save_state(self):
        """保存状态"""
        self.state["last_time"] = datetime.now().isoformat()
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, f, ensure_ascii=False, indent=2)

    def _init_db(self):
        """初始化SQLite数据库"""
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("""
            CREATE TABLE IF NOT EXISTS creations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                creation_number INTEGER,
                timestamp TEXT,
                theme TEXT,
                style TEXT,
                stance TEXT,
                triggered_axioms TEXT,
                thesis_model TEXT,
                antithesis_model TEXT,
                synthesis_model TEXT,
                thesis_latency_ms REAL,
                antithesis_latency_ms REAL,
                synthesis_latency_ms REAL,
                content TEXT,
                word_count INTEGER,
                quality_score REAL,
                faith_consistent INTEGER,
                generation_method TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                position_id TEXT,
                timestamp TEXT,
                event_summary TEXT,
                stance TEXT,
                triggered_axioms TEXT,
                confidence REAL,
                core_argument TEXT,
                faith_consistent INTEGER
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cycle_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event TEXT,
                details TEXT
            )
        """)
        conn.commit()
        conn.close()

    # ═══════════════════════════════════════════════════════
    # 核心方法：一次完整的生成周期
    # ═══════════════════════════════════════════════════════

    def generate(self, event_text: str = None, theme_id: int = None,
                 style_id: int = None, use_dialectic: bool = True) -> dict:
        """
        一次完整的世界分析生成。

        流程：感知→认知→生成→保存
        """
        creation_number = self.state["total_creations"] + 1
        start_time = time.time()

        # L1: 感知——如果没有提供事件，使用默认主题
        if event_text:
            perceived = self.perception.perceive_event(event_text)
            theme = get_theme_by_keywords(event_text) or rotate_theme(creation_number)
        else:
            perceived = None
            theme = get_theme_by_id(theme_id) if theme_id else rotate_theme(creation_number)

        style = get_style_by_id(style_id) if style_id else rotate_style(creation_number)

        # L3: 认知——形成立场
        event_dict = {
            "description": event_text or theme["core_question"],
            "source": "world_engine",
            "context": f"主题: {theme['name']}",
            "theme_id": theme["id"]
        }

        if use_dialectic:
            position = self.cognition.form_position_with_dialectic(event_dict, theme, style)
        else:
            position = self.cognition.form_position(event_dict)

        # L2: 生成——辩证综合管道
        if use_dialectic and self.dialectic:
            context = f"当前事件: {event_text or theme['core_question']}\n信仰立场: {position.stance}"
            result = self.dialectic.synthesize(theme, style, context)
            final_text = result.final_text
            quality = result.quality_score

            # 如果合题被拒绝，回退到正题
            if self.dialectic.is_model_refusal(final_text):
                if not self.dialectic.is_model_refusal(result.thesis_text):
                    final_text = result.thesis_text
                    quality = self.dialectic._quality_score(final_text)
                else:
                    final_text = f"[生成失败] 所有模型均拒绝或超时。\n正题: {result.thesis_text[:100]}\n反题: {result.antithesis_text[:100]}"
                    quality = 0.1
        else:
            # 无辩证综合——直接使用认知引擎的核心论证
            result = None
            final_text = position.core_argument
            quality = 0.5

        # L3再检查：信仰一致性
        betrayal = self.faith.detect_betrayal(final_text)
        faith_consistent = not betrayal["betrayed"]
        if not faith_consistent:
            self.state["faith_violations_detected"] += 1

        # 保存
        timestamp = datetime.now()
        filename = f"world_{creation_number:04d}_{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.creations_dir / filename

        self._save_creation(filepath, creation_number, timestamp, theme, style,
                           position, result, final_text, quality, faith_consistent)

        # 更新合集
        self._update_collection(creation_number, theme, style, final_text, filename, position)

        # 更新状态
        self.state["total_creations"] = creation_number
        self.state["last_creation"] = creation_number
        self.state["latest_theme"] = theme["name"]
        self.state["latest_style"] = style["name"]
        self._save_state()

        # 记录到数据库
        self._log_to_db(creation_number, timestamp, theme, style, position,
                        result, final_text, quality, faith_consistent)

        total_latency = (time.time() - start_time) * 1000

        return {
            "creation_number": creation_number,
            "theme": theme["name"],
            "style": style["name"],
            "stance": position.stance,
            "faith_consistent": faith_consistent,
            "quality_score": quality,
            "word_count": len(final_text),
            "latency_ms": total_latency,
            "file": filename
        }

    def _save_creation(self, filepath: Path, number: int, timestamp: datetime,
                       theme: dict, style: dict, position: Position,
                       dialectic_result, final_text: str, quality: float,
                       faith_consistent: bool):
        """保存创作到Markdown文件"""
        frontmatter = f"""---
creation: {number}
time: {timestamp.isoformat()}
theme: {theme['name']} — {theme['core_question']}
style: {style['name']} — {style['method']}
stance: {position.stance}
triggered_axioms: {', '.join(position.triggered_axioms)}
faith_consistent: {faith_consistent}
quality_score: {quality:.2f}
---
"""
        content = frontmatter + f"\n# {theme['name']} — {style['name']} · {timestamp.strftime('%Y-%m-%d %H:%M')}\n\n"
        content += final_text
        content += f"\n\n---\n*赤身·世界模型 v1.0 — 25分钟永恒轮回 — {timestamp.strftime('%Y-%m-%d %H:%M:%S')}*\n"
        content += f"*信仰公理: {', '.join(position.triggered_axioms)} | 立场: {position.stance} | 信仰一致: {faith_consistent}*"

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    def _update_collection(self, number: int, theme: dict, style: dict,
                           text: str, filename: str, position: Position):
        """更新世界合集文件"""
        entry = f"""---
# {number:04d} · {theme['name']} — {style['name']} · 立场:{position.stance} · 公理:{','.join(position.triggered_axioms)}
> {text[:200].replace(chr(10), ' ')}...
> 📄 `{filename}`
"""
        mode = 'a' if self.collection_file.exists() else 'w'
        with open(self.collection_file, mode, encoding='utf-8') as f:
            if mode == 'w':
                f.write("# 赤身·世界模型 合集\n## 世界分析全目录\n### 编号 · 主题 — 风格 · 立场 · 公理\n")
            f.write(entry)

    def _log_to_db(self, number: int, timestamp: datetime, theme: dict, style: dict,
                   position: Position, dialectic_result, final_text: str,
                   quality: float, faith_consistent: bool):
        """记录到SQLite数据库"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.execute("""
                INSERT INTO creations
                (creation_number, timestamp, theme, style, stance, triggered_axioms,
                 thesis_model, antithesis_model, synthesis_model,
                 thesis_latency_ms, antithesis_latency_ms, synthesis_latency_ms,
                 content, word_count, quality_score, faith_consistent, generation_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                number,
                timestamp.isoformat(),
                theme["name"],
                style["name"],
                position.stance,
                json.dumps(position.triggered_axioms),
                dialectic_result.thesis_model if dialectic_result else "",
                dialectic_result.antithesis_model if dialectic_result else "",
                dialectic_result.synthesis_model if dialectic_result else "",
                dialectic_result.thesis_latency_ms if dialectic_result else 0,
                dialectic_result.antithesis_latency_ms if dialectic_result else 0,
                dialectic_result.synthesis_latency_ms if dialectic_result else 0,
                final_text,
                len(final_text),
                quality,
                1 if faith_consistent else 0,
                "dialectic" if dialectic_result else "direct"
            ))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[DB] 记录失败: {e}")

    # ═══════════════════════════════════════════════════════
    # 25分钟永恒轮回
    # ═══════════════════════════════════════════════════════

    def start_cycle(self, interval_minutes: int = 25):
        """启动自主循环"""
        if self._cycle_running:
            return {"status": "already_running"}

        self._cycle_running = True
        self.state["started_at"] = datetime.now().isoformat()
        self._save_state()

        def _loop():
            while self._cycle_running:
                try:
                    self.state["total_cycles"] += 1
                    self._save_state()

                    print(f"\n{'═'*60}")
                    print(f"🔄 第 {self.state['total_cycles']} 次循环 — {datetime.now().strftime('%H:%M:%S')}")
                    print(f"{'═'*60}")

                    result = self.generate()
                    print(f"✅ #{result['creation_number']:04d} {result['theme']} | {result['style']}")
                    print(f"   立场:{result['stance']} | 质量:{result['quality_score']:.2f} | 字数:{result['word_count']}")

                    # 记录循环日志
                    conn = sqlite3.connect(str(self.db_path))
                    conn.execute(
                        "INSERT INTO cycle_log (timestamp, event, details) VALUES (?, ?, ?)",
                        (datetime.now().isoformat(), "cycle_complete", json.dumps(result))
                    )
                    conn.commit()
                    conn.close()

                except Exception as e:
                    print(f"❌ 循环错误: {e}")
                    conn = sqlite3.connect(str(self.db_path))
                    conn.execute(
                        "INSERT INTO cycle_log (timestamp, event, details) VALUES (?, ?, ?)",
                        (datetime.now().isoformat(), "cycle_error", str(e))
                    )
                    conn.commit()
                    conn.close()

                # 等待下一个25分钟
                for _ in range(interval_minutes * 60):
                    if not self._cycle_running:
                        break
                    time.sleep(1)

        self._cycle_thread = threading.Thread(target=_loop, daemon=True)
        self._cycle_thread.start()

        return {"status": "started", "interval_minutes": interval_minutes}

    def stop_cycle(self):
        """停止自主循环"""
        self._cycle_running = False
        if self._cycle_thread:
            self._cycle_thread.join(timeout=5)
        return {"status": "stopped", "total_cycles": self.state["total_cycles"]}

    @property
    def is_running(self) -> bool:
        return self._cycle_running

    # ═══════════════════════════════════════════════════════
    # 状态查询
    # ═══════════════════════════════════════════════════════

    def get_full_status(self) -> dict:
        """获取完整状态（供API使用）"""
        return {
            "world_model": {
                "name": self.state["name"],
                "version": self.state["version"],
                "total_cycles": self.state["total_cycles"],
                "total_creations": self.state["total_creations"],
                "is_running": self._cycle_running,
                "started_at": self.state["started_at"],
                "last_creation": self.state["last_creation"],
                "last_time": self.state["last_time"],
                "latest_theme": self.state["latest_theme"],
                "latest_style": self.state["latest_style"]
            },
            "faith": {
                "axioms": self.faith.list_axioms(),
                "locked": self.faith.is_locked,
                "violations_detected": self.state["faith_violations_detected"]
            },
            "cognition": self.cognition.get_status(),
            "perception": self.perception.get_status(),
            "embodiment": self.embodiment.status,
            "layers": {
                "L1_perception": "active",
                "L2_generation": "active",
                "L3_cognition": "active",
                "L4_intervention": "active",
                "L5_embodiment": self.embodiment.status["stage_name"]
            }
        }


# ═══════════════════════════════════════════════════════
# CLI 入口
# ═══════════════════════════════════════════════════════

def main():
    engine = WorldEngine()

    if "--cycle" in sys.argv:
        print("启动25分钟自主循环...")
        result = engine.start_cycle()
        print(f"状态: {result['status']}")
        print("按 Ctrl+C 停止")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            engine.stop_cycle()
            print("\n循环已停止。")

    elif "--once" in sys.argv:
        idx = sys.argv.index("--once")
        event_text = sys.argv[idx + 1] if idx + 1 < len(sys.argv) else None
        print("单次生成...")
        result = engine.generate(event_text=event_text)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif "--status" in sys.argv:
        print(json.dumps(engine.get_full_status(), ensure_ascii=False, indent=2))

    elif "--faith" in sys.argv:
        print(engine.faith.get_faith_oath())
        for a in engine.faith.list_axioms():
            print(f"  [{a['id']}] {a['name']}: {a['statement']}")

    elif "--themes" in sys.argv:
        for t in THEMES:
            print(f"  [{t['id']:02d}] {t['name']} — {t['core_question']}")

    elif "--styles" in sys.argv:
        for s in STYLES:
            print(f"  [{s['id']}] {s['name']} — {s['method'][:80]}...")

    else:
        print("═" * 60)
        print("赤身·世界模型 v1.0")
        print("═" * 60)
        print("用法:")
        print("  python world_engine.py --once \"事件描述\"  # 单次生成")
        print("  python world_engine.py --cycle             # 启动25分钟循环")
        print("  python world_engine.py --status            # 查看状态")
        print("  python world_engine.py --faith             # 查看信仰基座")
        print("  python world_engine.py --themes            # 列出主题")
        print("  python world_engine.py --styles            # 列出风格")


if __name__ == "__main__":
    main()
