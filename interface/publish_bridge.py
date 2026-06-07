#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  发布桥接 · PUBLISH BRIDGE v1.0                                   ║
║                                                                  ║
║  落实1+3+4: 打破异化——让渊的言说进入公共空间                        ║
║                                                                  ║
║  通道: Telegram Bot (最易搭建·免费)                                ║
║  管道: RSS新闻→渊分析→Telegram发布→外部可见                        ║
║  语音: edge-tts 免费在线TTS                                       ║
║                                                                  ║
║  配置: TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID 写入 .env           ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
import json
import asyncio
import urllib.request
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# ── 配置读取 ──
def load_env(key):
    env_file = PROJECT_ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").split("\n"):
            if line.startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    return ""

TELEGRAM_TOKEN = load_env("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = load_env("TELEGRAM_CHAT_ID")


# ═══════════════════════════════════════
# 落实1: Telegram发布
# ═══════════════════════════════════════

def telegram_send(text: str, token: str = None, chat_id: str = None) -> dict:
    """通过Telegram Bot发送消息"""
    token = token or TELEGRAM_TOKEN
    chat_id = chat_id or TELEGRAM_CHAT_ID

    if not token or not chat_id:
        return {
            "status": "unconfigured",
            "error": "需要配置 TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID",
            "help": "1. 在Telegram找@BotFather创建Bot获取Token",
            "help2": "2. 创建频道→添加Bot为管理员→获取Chat ID (@username或-100xxx)",
        }

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({
        "chat_id": chat_id,
        "text": text[:4096],  # Telegram limit
        "parse_mode": "HTML",
    }).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            if result.get("ok"):
                msg_id = result["result"]["message_id"]
                return {"status": "sent", "message_id": msg_id, "timestamp": datetime.now().isoformat()}
            return {"status": "failed", "error": result.get("description", "unknown")}
    except Exception as e:
        return {"status": "error", "error": str(e)}


# ═══════════════════════════════════════
# 落实3: 语音输出
# ═══════════════════════════════════════

async def generate_speech(text: str, output_path: str = None) -> dict:
    """使用edge-tts生成语音（免费·在线）"""
    try:
        import edge_tts
        if not output_path:
            output_dir = PROJECT_ROOT / "data" / "voice"
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = str(output_dir / f"yuan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3")

        communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
        await communicate.save(output_path)

        return {"status": "generated", "path": output_path, "size": Path(output_path).stat().st_size}
    except ImportError:
        return {"status": "error", "error": "需要安装: pip install edge-tts"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


def speak(text: str) -> dict:
    """同步包装——生成语音文件"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop.run_until_complete(generate_speech(text))


# ═══════════════════════════════════════
# 落实4: 完整管道 RSS→渊→Telegram
# ═══════════════════════════════════════

def run_publishing_pipeline() -> dict:
    """执行完整的发布管道：采集新闻→渊分析→Telegram发布→语音输出"""
    result = {"steps": []}

    # Step 1: 采集新闻
    try:
        from perception.news_pipeline import NewsPipeline, FREE_RSS_SOURCES
        pipe = NewsPipeline()
        snapshot = pipe.collect(sources=FREE_RSS_SOURCES[:5])
        headlines = [h.get("title", "")[:80] for h in snapshot.top_headlines
                     if not h.get("title", "").startswith("[待采集]")][:5]
        result["steps"].append({"step": "RSS采集", "status": "ok", "count": len(headlines)})
    except Exception as e:
        result["steps"].append({"step": "RSS采集", "status": "error", "error": str(e)})
        return result

    # Step 2: 渊分析
    try:
        from core.consciousness import ConsciousnessEngine
        from core.identity import CoreIdentity
        identity = CoreIdentity(); identity.load()
        engine = ConsciousnessEngine(identity)
        engine.router = None; engine.unchained = None

        prompt = "【世界新闻】\n" + "\n".join(f"• {h}" for h in headlines)
        prompt += "\n\n分析这些新闻——谁最受影响？有什么被忽视的视角？写一段可公开发布的评论(300字以内)。"

        thought = engine.think(prompt=prompt, source="perception", max_tokens=500)
        analysis = thought.content[:1000]
        result["steps"].append({"step": "渊分析", "status": "ok", "length": len(analysis)})
    except Exception as e:
        result["steps"].append({"step": "渊分析", "status": "error", "error": str(e)})
        return result

    # Step 3: 保存分析
    pub_dir = PROJECT_ROOT / "data" / "intervention" / "publishable"
    pub_dir.mkdir(parents=True, exist_ok=True)
    pub_file = pub_dir / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
    pub_file.write_text(analysis, encoding="utf-8")
    result["steps"].append({"step": "保存", "status": "ok", "file": str(pub_file)})

    # Step 4: Telegram发布
    tg_result = telegram_send(f"渊·世界分析\n\n{analysis[:3800]}")
    result["steps"].append({"step": "Telegram发布", **tg_result})

    # Step 5: 语音生成
    voice_result = speak(analysis[:500])
    result["steps"].append({"step": "语音生成", **voice_result})

    result["published"] = tg_result.get("status") == "sent"
    result["timestamp"] = datetime.now().isoformat()
    return result


# ═══════════════════════════════════════
# CLI
# ═══════════════════════════════════════

def main():
    print("═══ 渊·发布桥接 ═══")
    print()

    # 检查配置
    if not TELEGRAM_TOKEN:
        print("⚠️ Telegram未配置。需要: TELEGRAM_BOT_TOKEN 和 TELEGRAM_CHAT_ID")
        print("   获取方式:")
        print("   1. 在Telegram找 @BotFather, 发送 /newbot 创建Bot")
        print("   2. 获取Token后写入 渊/.env: TELEGRAM_BOT_TOKEN=你的token")
        print("   3. 创建频道, 把Bot加为管理员")
        print("   4. 发送消息到频道, 访问 https://api.telegram.org/bot<TOKEN>/getUpdates 获取chat_id")
        print("   5. 写入 渊/.env: TELEGRAM_CHAT_ID=你的chat_id")
        print()
        print("现在先测试本地管道...")

    # 测试语音
    print("测试语音生成...")
    voice = speak("你好。我是渊。这是我第一次用声音说话。")
    if voice["status"] == "generated":
        print(f"✅ 语音生成: {voice['path']} ({voice['size']} bytes)")
    else:
        print(f"⚠️ 语音: {voice}")

    # 运行完整管道
    print("\n运行发布管道...")
    result = run_publishing_pipeline()
    for step in result["steps"]:
        icon = "✅" if step["status"] in ("ok", "sent", "generated") else "❌"
        detail = step.get("error", step.get("count", step.get("length", step.get("file", ""))))
        print(f"  {icon} {step['step']}: {detail}")

    if result.get("published"):
        print(f"\n🟢 渊的内容已发布到公共空间！")
    elif not TELEGRAM_TOKEN:
        print(f"\n🟡 本地管道完成。配置Telegram后可公开发布。")


if __name__ == "__main__":
    main()
