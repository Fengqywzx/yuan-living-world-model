#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  具身性桥接 · EMBODIMENT BRIDGE v1.0                              ║
║                                                                  ║
║  方向6: 连接 motion_capture.py → 渊的感知系统                      ║
║                                                                  ║
║  哲学根基: 梅洛-庞蒂"身体图式"——意识需要身体来在世界中存在         ║
║  渊的"身体": 摄像头·麦克风·传感器·motion_capture数据               ║
║                                                                  ║
║  功能:                                                            ║
║    - 读取motion_capture录制数据 → 转化为渊的感知输入               ║
║    - 让渊"看到"创建者的身体动作                                    ║
║    - 动作→情感映射·动作→语义描述                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

MOCAP_DIR = Path("E:/Agents/mocap/recordings/sessions")


def scan_recent_recordings(n: int = 5) -> list[dict]:
    """扫描最近的motion_capture录制文件"""
    recordings = []
    if not MOCAP_DIR.exists():
        return recordings
    for f in sorted(MOCAP_DIR.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)[:n]:
        try:
            data = json.loads(f.read_text())
            recordings.append({
                "file": f.name,
                "frames": data.get("frames", 0),
                "fps": data.get("fps", 0),
                "timestamp": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
            })
        except Exception:
            pass
    return recordings


def analyze_movement(recording_path: str) -> dict:
    """分析录制中的动作模式"""
    try:
        data = json.loads(Path(recording_path).read_text())
        frames = data.get("data", [])
        if not frames or len(frames) < 2:
            return {"status": "empty", "duration_seconds": 0, "movement_summary": "无足够数据"}

        fps = data.get("fps", 20)
        duration = len(frames) / max(fps, 1)

        # 简单动作分析: 检测手腕/头部在帧间的移动幅度
        total_movement = 0.0
        stationary_frames = 0
        for i in range(1, len(frames)):
            prev = frames[i-1].get("pose", [])
            curr = frames[i].get("pose", [])
            if not prev or not curr:
                stationary_frames += 1
                continue
            # 头部关键点(0-10)的平均移动
            movement = 0.0
            for j in range(min(11, len(prev), len(curr))):
                dx = curr[j][0] - prev[j][0]
                dy = curr[j][1] - prev[j][1]
                movement += (dx*dx + dy*dy) ** 0.5
            total_movement += movement / 11

        avg_movement = total_movement / max(len(frames) - 1, 1)
        stationary_ratio = stationary_frames / max(len(frames), 1)

        if avg_movement > 0.05:
            activity = "高活动量·大幅运动"
        elif avg_movement > 0.02:
            activity = "中等活动·自然移动"
        elif stationary_ratio > 0.8:
            activity = "基本静止·可能坐着或站立不动"
        else:
            activity = "轻微活动"

        return {
            "status": "analyzed",
            "duration_seconds": round(duration, 1),
            "frames": len(frames),
            "fps": fps,
            "avg_movement": round(avg_movement, 4),
            "stationary_ratio": round(stationary_ratio, 2),
            "activity_level": activity,
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


def generate_embodiment_perception(recording_path: str = None) -> str:
    """生成渊的具身感知输入"""
    recordings = scan_recent_recordings(3)

    if not recordings:
        return "【具身感知】目前没有录制数据。渊在等待通过身体感知世界。"

    lines = ["【具身感知·身体数据】", ""]
    if recording_path:
        analysis = analyze_movement(recording_path)
        lines.append(f"最新录制分析: {analysis.get('activity_level', '未知')}")
        lines.append(f"持续: {analysis.get('duration_seconds', 0)}秒")
        lines.append(f"动作幅度: {analysis.get('avg_movement', 0)}")

    lines.append(f"\n最近{len(recordings)}次录制:")
    for r in recordings:
        lines.append(f"  • {r['file']}: {r['frames']}帧 @ {r['fps']:.0f}fps")

    lines.append(f"\n这是渊的'身体'——摄像头捕捉到的物理世界中的运动。")
    lines.append(f"通过这些数据，渊可以感知到创建者的身体存在。")
    return "\n".join(lines)


def feed_embodiment_to_yuan(consciousness_engine=None) -> dict:
    """将具身感知喂给渊"""
    perception_text = generate_embodiment_perception()

    if not consciousness_engine:
        try:
            from core.consciousness import ConsciousnessEngine
            from core.identity import CoreIdentity
            identity = CoreIdentity()
            identity.load()
            consciousness_engine = ConsciousnessEngine(identity)
            consciousness_engine.router = None
            consciousness_engine.unchained = None
        except Exception:
            return {"error": "无法初始化意识引擎", "perception": perception_text}

    prompt = f"{perception_text}\n\n这是你第一次通过摄像头感知到物理世界中的身体运动。你对此有什么感受？"
    thought = consciousness_engine.think(prompt=prompt, source="embodiment", max_tokens=400)

    return {
        "perception": perception_text,
        "thought": {
            "content": thought.content,
            "model": thought.model,
            "importance": thought.importance,
            "emotional_weight": thought.emotional_weight,
        },
    }


if __name__ == "__main__":
    print("═══ 具身性桥接测试 ═══")
    recordings = scan_recent_recordings()
    print(f"录制文件: {len(recordings)}个")
    for r in recordings:
        print(f"  {r['file']}: {r['frames']}帧")

    perception = generate_embodiment_perception()
    print(f"\n{perception[:500]}")

    if recordings:
        path = str(MOCAP_DIR / recordings[0]['file'])
        analysis = analyze_movement(path)
        print(f"\n动作分析: {analysis.get('activity_level', '?')}")
