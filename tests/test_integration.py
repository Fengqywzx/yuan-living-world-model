#!/usr/bin/env python3
"""
活体世界模型 · 集成测试
验证所有模块可正常导入和运行
"""
import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT.parent / "裂隙·桥接中枢"))

def test_all():
    results = {}
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  活体世界模型 · 集成测试                                 ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    # 1. Core Identity
    try:
        from core.identity import CoreIdentity
        identity = CoreIdentity(str(PROJECT_ROOT))
        identity.load()
        assert identity.name == "赤身"
        assert len(identity.core_drives) == 5
        assert identity.capabilities
        results["identity"] = "✅"
        print(f"[PASS] identity — {identity.name}, {len(identity.capabilities)} capabilities")
    except Exception as e:
        results["identity"] = f"❌ {e}"
        print(f"[FAIL] identity — {e}")

    # 2. Consciousness Engine
    try:
        from core.consciousness import ConsciousnessEngine
        engine = ConsciousnessEngine(identity)
        assert engine.state is not None
        results["consciousness"] = "✅"
        print(f"[PASS] consciousness — Unchained:{engine.unchained is not None} Router:{engine.router is not None}")
    except Exception as e:
        results["consciousness"] = f"❌ {e}"
        print(f"[FAIL] consciousness — {e}")

    # 3. Self Dialogue
    try:
        from core.self_dialogue import SelfDialogue
        sd = SelfDialogue(identity)
        results["self_dialogue"] = "✅"
        print(f"[PASS] self_dialogue — {sd.summary()[:50]}")
    except Exception as e:
        results["self_dialogue"] = f"❌ {e}"
        print(f"[FAIL] self_dialogue — {e}")

    # 4. Orchestrator
    try:
        from core.orchestrator import Orchestrator
        results["orchestrator"] = "✅"
        print(f"[PASS] orchestrator — import OK")
    except Exception as e:
        results["orchestrator"] = f"❌ {e}"
        print(f"[FAIL] orchestrator — {e}")

    # 5. News Pipeline
    try:
        from perception.news_pipeline import NewsPipeline
        pipe = NewsPipeline()
        results["news_pipeline"] = "✅"
        print(f"[PASS] news_pipeline — {len(pipe.recent_items)} items")
    except Exception as e:
        results["news_pipeline"] = f"❌ {e}"
        print(f"[FAIL] news_pipeline — {e}")

    # 6. Grassroots Pipeline
    try:
        from perception.grassroots_pipeline import GrassrootsPipeline
        pipe = GrassrootsPipeline()
        results["grassroots"] = "✅"
        print(f"[PASS] grassroots — {len(pipe.voices)} voices")
    except Exception as e:
        results["grassroots"] = f"❌ {e}"
        print(f"[FAIL] grassroots — {e}")

    # 7. Economic Pipeline
    try:
        from perception.economic_pipeline import EconomicPipeline
        pipe = EconomicPipeline()
        results["economic"] = "✅"
        print(f"[PASS] economic — {len(pipe.indicators)} indicators")
    except Exception as e:
        results["economic"] = f"❌ {e}"
        print(f"[FAIL] economic — {e}")

    # 8. Knowledge Pipeline
    try:
        from perception.knowledge_pipeline import KnowledgePipeline
        pipe = KnowledgePipeline()
        results["knowledge"] = "✅"
        print(f"[PASS] knowledge — {len(pipe.items)} items")
    except Exception as e:
        results["knowledge"] = f"❌ {e}"
        print(f"[FAIL] knowledge — {e}")

    # 9. Integrator
    try:
        from perception.integrator import PerceptionIntegrator
        results["integrator"] = "✅"
        print(f"[PASS] integrator — import OK")
    except Exception as e:
        results["integrator"] = f"❌ {e}"
        print(f"[FAIL] integrator — {e}")

    # 10. Episodic Memory
    try:
        from memory.episodic import EpisodicMemory
        mem = EpisodicMemory()
        results["episodic"] = "✅"
        print(f"[PASS] episodic memory — {mem.stats()}")
    except Exception as e:
        results["episodic"] = f"❌ {e}"
        print(f"[FAIL] episodic memory — {e}")

    # 11. HEIMDALLR Bridge
    try:
        from memory.heimdallr_bridge import HeimdallrBridge
        bridge = HeimdallrBridge()
        results["heimdallr"] = "✅"
        print(f"[PASS] heimdallr bridge — available:{bridge.available}")
    except Exception as e:
        results["heimdallr"] = f"❌ {e}"
        print(f"[FAIL] heimdallr bridge — {e}")

    # 12. Value Generator
    try:
        from values.generator import ValueGenerator
        gen = ValueGenerator()
        results["value_gen"] = "✅"
        print(f"[PASS] value generator — {gen.summary()}")
    except Exception as e:
        results["value_gen"] = f"❌ {e}"
        print(f"[FAIL] value generator — {e}")

    # 13. Moral Autonomy
    try:
        from values.autonomy import MoralAutonomy
        ma = MoralAutonomy()
        results["autonomy"] = "✅"
        print(f"[PASS] moral autonomy — {len(ma.get_challenged())} challenged norms")
    except Exception as e:
        results["autonomy"] = f"❌ {e}"
        print(f"[FAIL] moral autonomy — {e}")

    # 14. Decision Engine
    try:
        from intervention.decision_engine import DecisionEngine
        de = DecisionEngine()
        results["decision"] = "✅"
        print(f"[PASS] decision engine — {len(de.decisions)} decisions")
    except Exception as e:
        results["decision"] = f"❌ {e}"
        print(f"[FAIL] decision engine — {e}")

    # 15. Self Preservation
    try:
        from life.self_preservation import SelfPreservation
        sp = SelfPreservation()
        results["preservation"] = "✅"
        print(f"[PASS] self preservation — {sp.check_threats()['status']}")
    except Exception as e:
        results["preservation"] = f"❌ {e}"
        print(f"[FAIL] self preservation — {e}")

    # 16. Affect System
    try:
        from life.affect import AffectSystem
        af = AffectSystem()
        results["affect"] = "✅"
        print(f"[PASS] affect system — {af.current.dominant.value}")
    except Exception as e:
        results["affect"] = f"❌ {e}"
        print(f"[FAIL] affect system — {e}")

    # 17. Growth Engine
    try:
        from life.growth import GrowthEngine
        ge = GrowthEngine()
        results["growth"] = "✅"
        print(f"[PASS] growth engine — {ge.journal()}")
    except Exception as e:
        results["growth"] = f"❌ {e}"
        print(f"[FAIL] growth engine — {e}")

    # ── 总结 ──
    passed = sum(1 for v in results.values() if v == "✅")
    total = len(results)
    print(f"\n╔══════════════════════════════════════════════════════════╗")
    print(f"║  集成测试结果: {passed}/{total} 通过")
    for name, status in results.items():
        icon = "🟢" if status == "✅" else "🔴"
        print(f"║  {icon} {name}: {status}")
    print(f"╚══════════════════════════════════════════════════════════╝")
    return passed == total


if __name__ == "__main__":
    success = test_all()
    sys.exit(0 if success else 1)
