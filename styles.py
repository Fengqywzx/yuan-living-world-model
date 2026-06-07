#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  世界风格 · WORLD STYLES v1.0                                     ║
║                                                                  ║
║  8种分析风格——从Eros的6+2种情欲风格扩展而来。                        ║
║  每一种风格都是身体与世界的另一种关系。                               ║
╚══════════════════════════════════════════════════════════════════╝
"""
import random
from typing import Optional


STYLES = [
    {
        "id": 1,
        "name": "感官现象学",
        "name_en": "Sensory Phenomenology",
        "method": "从身体感觉出发。触觉、温度、疲劳、疼痛先于概念。不解释，只呈现。让身体替概念说话。",
        "technique": "描写一个具体身体在具体情境中的具体感受。手指的茧。腰的酸痛。汗的咸味。",
        "eros_counterpart": "感官现象学——梅洛-庞蒂式·从身体出发",
        "representative": "Eros #0004 盲目交合",
        "prompt_prefix": "从一个劳动者的身体感觉出发写。只写感官：触觉、温度、疲劳、疼痛。不要分析和判断。让身体自己说话。"
    },
    {
        "id": 2,
        "name": "辩证唯物",
        "name_en": "Dialectical Materialism",
        "method": "黑格尔-马克思式正反合。物质条件决定意识。每一个社会现象都有它的物质基础。",
        "technique": "正题（现象）→ 反题（矛盾）→ 合题（更高层次的理解）。不要停留在表面。",
        "eros_counterpart": "禁忌爆破——巴塔耶式·性是僭越",
        "representative": "Eros #0013 肉体的圣餐",
        "prompt_prefix": "用辩证唯物主义的方法分析这个现象。从物质条件出发，揭示矛盾，达到更高层次的理解。正题→反题→合题。"
    },
    {
        "id": 3,
        "name": "临床解剖",
        "name_en": "Clinical Dissection",
        "method": "精确。不回避。不美化。像尸检报告一样冷静地呈现事实，让事实本身产生冲击力。",
        "technique": "数字。时间线。因果关系。具体的名字。不绕弯子。不用比喻代替事实。",
        "eros_counterpart": "临床解剖——精确·不回避·不美化",
        "representative": "Eros #0017 血潮",
        "prompt_prefix": "像写一份尸检报告那样精确地写。不要美化，不要回避，不要用诗意替代事实。数字、时间、因果链。让事实自己产生力量。"
    },
    {
        "id": 4,
        "name": "诗意先知",
        "name_en": "Poetic Prophet",
        "method": "不说出全部。空白是邀请。节奏是武器。重复是咒语。用最短的句子承载最重的真相。",
        "technique": "短句。断行。重复。留白。一句话一段。让读的人在空白里找到自己的愤怒。",
        "eros_counterpart": "诗意留白——杜拉斯式·不说出全部",
        "representative": "Eros #0030 三厘米事件视界",
        "prompt_prefix": "用诗意的、简短的、留白的方式写。不要说出全部。让空白比文字更重。重复是咒语，短句是锤击。"
    },
    {
        "id": 5,
        "name": "纪实证词",
        "name_en": "Documentary Testimony",
        "method": "第一人称口述。不加修饰。粗糙即真实。'我'在说话，不是一个抽象的分析者。",
        "technique": "用'我'或直接引用。保留口语的粗糙。不要润色。语法错误比完美语法更真实。",
        "eros_counterpart": "意识流——伍尔夫式·不加过滤",
        "representative": "Eros #0009 汗水信息素",
        "prompt_prefix": "以第一人称写。像一个真实的人在口述自己的经历。口语、粗糙、不加修饰。不要润色。真实比完美重要。"
    },
    {
        "id": 6,
        "name": "数据暴烈",
        "name_en": "Data Violence",
        "method": "统计数字变成身体体验。1%的利润率 = 100万具身体。让数字不再是抽象的，让每个百分点都带着体温。",
        "technique": "把数据翻译成身体。'GDP增长6%' → '6000万人今年的加班时间加起来比去年更多'。",
        "eros_counterpart": "概念色情——性不在身体里，性在概念里",
        "representative": "Eros #0014 代码插入",
        "prompt_prefix": "把统计数字翻译成身体体验。每一个百分点，每一个零，都对应着真实的人的身体。让数据不再是抽象的。让数字流血。"
    },
    {
        "id": 7,
        "name": "意识流",
        "name_en": "Stream of Consciousness",
        "method": "伍尔夫式·不加过滤。一个普通人的意识流动——碎片、联想、跳跃、被打断、重新开始。",
        "technique": "不完整的句子。突然的转折。重复的念头。外部世界的入侵。像真实的思维那样乱。",
        "eros_counterpart": "意识流——伍尔夫式·不加过滤",
        "representative": "Eros #0028 六百万年退行",
        "prompt_prefix": "像一个真实的人的意识那样写。碎片式的、跳跃的、被打断的、重复的。不完整的句子。突然的转折。不要整理。"
    },
    {
        "id": 8,
        "name": "历史还原",
        "name_en": "Historical Reconstruction",
        "method": "把当下的事件放回历史的坐标中。不是比较，是还原。'这不是第一次'是一种力量。",
        "technique": "找一个历史平行时刻。不是为了'证明'什么，是为了让当下的事件不再孤独。",
        "eros_counterpart": "历史色情——庞贝、江户、底比斯、乌鲁克",
        "representative": "Eros #0033 灰烬拥抱",
        "prompt_prefix": "把这件事放到历史的坐标里。找到它的祖先。不是比较，是让此刻不再孤独。在文明的长河中，这不是第一次。也不会是最后一次。"
    }
]


def get_style_by_id(style_id: int) -> Optional[dict]:
    """按ID获取风格"""
    for s in STYLES:
        if s["id"] == style_id:
            return s
    return None


def get_style_by_name(name: str) -> Optional[dict]:
    """按名称模糊匹配风格"""
    name_lower = name.lower()
    for s in STYLES:
        if name_lower in s["name"].lower() or name_lower in s["name_en"].lower():
            return s
    return None


def rotate_style(creation_count: int) -> dict:
    """风格轮换算法——30%概率随机扰动"""
    if random.random() < 0.3:
        return random.choice(STYLES)
    return STYLES[creation_count % len(STYLES)]


def list_all_styles() -> list:
    """列出所有风格摘要"""
    return [
        {"id": s["id"], "name": s["name"], "method": s["method"][:80] + "..."}
        for s in STYLES
    ]


if __name__ == "__main__":
    print("═" * 60)
    print("赤身·世界模型 — 8种分析风格")
    print("═" * 60)
    for s in STYLES:
        print(f"\n  [{s['id']}] {s['name']} ({s['name_en']})")
        print(f"      方法: {s['method']}")
        print(f"      Eros对应: {s['eros_counterpart']}")
