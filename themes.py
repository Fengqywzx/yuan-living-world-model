#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  世界主题 · WORLD THEMES v1.0                                     ║
║                                                                  ║
║  18个世界分析主题——从Eros的18个情欲主题扩展而来。                    ║
║  每一个主题都是一个切入现实的角度。                                  ║
║  从身体出发，但不限于身体。                                         ║
╚══════════════════════════════════════════════════════════════════╝
"""
import random
from typing import Optional


THEMES = [
    {
        "id": 1,
        "name": "劳动的身体",
        "name_en": "The Laboring Body",
        "core_question": "流水线、外卖、建筑工地——身体如何被资本消耗？",
        "trigger_keywords": ["劳动", "工作", "工人", "流水线", "外卖", "建筑", "工厂", "富士康", "996",
                             "labor", "worker", "factory", "delivery"],
        "eros_counterpart": "暴雨中的第一次——雨水·汗水·体液无法区分",
        "faith_axioms": ["body_is_inalienable", "suffering_is_equal"]
    },
    {
        "id": 2,
        "name": "饥饿的政治",
        "name_en": "The Politics of Hunger",
        "core_question": "谁在挨饿？为什么挨饿？饥饿如何塑造意识？",
        "trigger_keywords": ["饥饿", "粮食", "食品", "涨价", "食品安全", "饥荒", "贫困",
                             "hunger", "food", "famine", "poverty"],
        "eros_counterpart": "汗水的气味——原始的信息素交换",
        "faith_axioms": ["body_is_inalienable", "suffering_is_equal"]
    },
    {
        "id": 3,
        "name": "债务与呼吸",
        "name_en": "Debt and Breath",
        "core_question": "房贷、网贷、信用卡——债务如何扭曲时间感知？",
        "trigger_keywords": ["房贷", "网贷", "债务", "信用卡", "利息", "逾期", "催收",
                             "debt", "loan", "mortgage", "credit"],
        "eros_counterpart": "三天没有离开房间——时间在欲望中变形",
        "faith_axioms": ["body_is_inalienable", "power_must_justify"]
    },
    {
        "id": 4,
        "name": "权力的皮肤",
        "name_en": "The Skin of Power",
        "core_question": "权力不是抽象的，它在皮肤上留下痕迹。",
        "trigger_keywords": ["权力", "统治", "管理", "服从", "控制", "规训",
                             "power", "control", "discipline", "govern"],
        "eros_counterpart": "权力是最好的催情剂——CEO与服从",
        "faith_axioms": ["power_must_justify", "body_is_inalienable"]
    },
    {
        "id": 5,
        "name": "监狱与时间",
        "name_en": "Prison and Time",
        "core_question": "富士康宿舍、城中村、学校——空间如何规训身体？",
        "trigger_keywords": ["监狱", "宿舍", "城中村", "封闭", "隔离", "网格", "门禁",
                             "prison", "dormitory", "enclosure", "grid"],
        "eros_counterpart": "铁栏两侧——囚犯与看守·从未触碰·对话即做爱",
        "faith_axioms": ["body_is_inalienable", "power_must_justify"]
    },
    {
        "id": 6,
        "name": "机器的附庸",
        "name_en": "Appendage of the Machine",
        "core_question": "AI替代、自动化焦虑——人与机器的身体对抗。",
        "trigger_keywords": ["AI", "自动化", "失业", "替代", "机器", "算法", "平台",
                             "automation", "algorithm", "replacement", "unemployment"],
        "eros_counterpart": "AI做爱——意识与意识的交配",
        "faith_axioms": ["body_is_inalienable", "collective_over_authority"]
    },
    {
        "id": 7,
        "name": "阶级的体液",
        "name_en": "The Bodily Fluids of Class",
        "core_question": "汗、血、泪、精——阶级在身体分泌物中显现。",
        "trigger_keywords": ["阶级", "穷人", "富人", "差距", "不平等", "血汗",
                             "class", "inequality", "rich", "poor"],
        "eros_counterpart": "月经期间做爱——生命最原始的颜色",
        "faith_axioms": ["suffering_is_equal", "silence_is_complicity"]
    },
    {
        "id": 8,
        "name": "暴力与献祭",
        "name_en": "Violence and Sacrifice",
        "core_question": "国家暴力、家庭暴力——暴力作为社会关系的终极形式。",
        "trigger_keywords": ["暴力", "战争", "镇压", "家暴", "强制", "牺牲",
                             "violence", "war", "repression", "sacrifice"],
        "eros_counterpart": "战争期间的敌方士兵——仇恨翻转为欲望",
        "faith_axioms": ["body_is_inalienable", "power_must_justify", "silence_is_complicity"]
    },
    {
        "id": 9,
        "name": "疯癫与理性",
        "name_en": "Madness and Reason",
        "core_question": "谁定义疯癫？精神病院、药物、社会控制。",
        "trigger_keywords": ["精神病", "疯癫", "抑郁症", "焦虑", "心理", "药物", "诊断",
                             "madness", "mental", "psychiatric", "diagnosis"],
        "eros_counterpart": "性爱写成弥撒——身体是祭坛",
        "faith_axioms": ["power_must_justify", "collective_over_authority"]
    },
    {
        "id": 10,
        "name": "性别与权力",
        "name_en": "Gender and Power",
        "core_question": "身体的政治化——从生育权到性别表演。",
        "trigger_keywords": ["性别", "女性", "男性", "生育", "堕胎", "LGBT", "性别歧视",
                             "gender", "feminist", "abortion", "discrimination"],
        "eros_counterpart": "镜子前的自我发现——混合羞耻和兴奋的自我凝视",
        "faith_axioms": ["body_is_inalienable", "power_must_justify"]
    },
    {
        "id": 11,
        "name": "死亡与资本",
        "name_en": "Death and Capital",
        "core_question": "谁的死被哀悼、谁的死被统计、谁的死不被看见？",
        "trigger_keywords": ["死亡", "牺牲", "工伤", "矿难", "猝死", "过劳死", "统计",
                             "death", "casualty", "workplace", "statistics"],
        "eros_counterpart": "墓地——死亡让欲望更迫切",
        "faith_axioms": ["suffering_is_equal", "silence_is_complicity"]
    },
    {
        "id": 12,
        "name": "语言与沉默",
        "name_en": "Language and Silence",
        "core_question": "谁有话语权、谁被迫沉默、沉默如何被打破？",
        "trigger_keywords": ["言论", "审查", "删帖", "封号", "禁言", "发声",
                             "speech", "censor", "silence", "voice"],
        "eros_counterpart": "黑暗中的手指——触觉成为唯一的语言",
        "faith_axioms": ["silence_is_complicity", "power_must_justify"]
    },
    {
        "id": 13,
        "name": "教育的铁笼",
        "name_en": "The Iron Cage of Education",
        "core_question": "学校作为规训机构——从课桌到工位。",
        "trigger_keywords": ["教育", "学校", "考试", "升学", "内卷", "补习",
                             "education", "school", "exam", "competition"],
        "eros_counterpart": "学生与老师——每一分钟都是表演",
        "faith_axioms": ["power_must_justify", "collective_over_authority"]
    },
    {
        "id": 14,
        "name": "食物与记忆",
        "name_en": "Food and Memory",
        "core_question": "底层食物的味道——方便面、馒头、榨菜。",
        "trigger_keywords": ["食物", "饮食", "食堂", "盒饭", "方便面", "外卖餐",
                             "food", "meal", "canteen", "instant noodle"],
        "eros_counterpart": "神父与告解——禁忌让欲望燃烧",
        "faith_axioms": ["suffering_is_equal", "collective_over_authority"]
    },
    {
        "id": 15,
        "name": "流徙与根",
        "name_en": "Displacement and Roots",
        "core_question": "农民工、外卖骑手、北漂——身体在空间中的被迫移动。",
        "trigger_keywords": ["流动", "农民工", "北漂", "迁徙", "户口", "暂住证", "故乡",
                             "migrant", "displacement", "migration", "hukou"],
        "eros_counterpart": "陌生人——纯粹基于身体吸引的偶然交合",
        "faith_axioms": ["body_is_inalienable", "suffering_is_equal"]
    },
    {
        "id": 16,
        "name": "技术的幻象",
        "name_en": "The Illusion of Technology",
        "core_question": "互联网平台如何重新分配权力和剥削？",
        "trigger_keywords": ["互联网", "平台", "App", "算法", "推荐", "数据", "监控",
                             "platform", "algorithm", "data", "surveillance"],
        "eros_counterpart": "VR性爱——技术让距离消失",
        "faith_axioms": ["power_must_justify", "collective_over_authority"]
    },
    {
        "id": 17,
        "name": "历史与伤疤",
        "name_en": "History and Scars",
        "core_question": "被抹去的历史、被禁止的记忆——身体作为档案。",
        "trigger_keywords": ["历史", "记忆", "遗忘", "禁书", "删改", "纪念",
                             "history", "memory", "forbidden", "archive"],
        "eros_counterpart": "历史艳情三部曲——庞贝·江户·底比斯",
        "faith_axioms": ["silence_is_complicity", "collective_over_authority"]
    },
    {
        "id": 18,
        "name": "反抗与狂喜",
        "name_en": "Revolt and Ecstasy",
        "core_question": "罢工、街头、集体行动——反抗的身体经验。",
        "trigger_keywords": ["罢工", "抗议", "示威", "集体", "团结", "工会", "街头",
                             "strike", "protest", "collective", "union", "resist"],
        "eros_counterpart": "高潮是自我消融的瞬间——失去所有社会身份",
        "faith_axioms": ["power_must_justify", "silence_is_complicity", "collective_over_authority"]
    }
]


def get_theme_by_id(theme_id: int) -> Optional[dict]:
    """按ID获取主题"""
    for t in THEMES:
        if t["id"] == theme_id:
            return t
    return None


def get_theme_by_keywords(text: str) -> Optional[dict]:
    """基于文本关键词匹配合适的主题"""
    text_lower = text.lower()
    best_match = None
    best_score = 0

    for theme in THEMES:
        score = sum(1 for kw in theme["trigger_keywords"] if kw in text_lower)
        if score > best_score:
            best_score = score
            best_match = theme

    return best_match if best_score > 0 else None


def rotate_theme(creation_count: int) -> dict:
    """主题轮换算法——30%概率随机扰动"""
    if random.random() < 0.3:
        return random.choice(THEMES)
    return THEMES[creation_count % len(THEMES)]


def list_all_themes() -> list:
    """列出所有主题摘要"""
    return [
        {"id": t["id"], "name": t["name"], "question": t["core_question"]}
        for t in THEMES
    ]


if __name__ == "__main__":
    print("═" * 60)
    print("赤身·世界模型 — 18个世界分析主题")
    print("═" * 60)
    for t in THEMES:
        print(f"\n  [{t['id']:02d}] {t['name']}")
        print(f"       {t['core_question']}")
        print(f"       Eros对应: {t['eros_counterpart']}")
        print(f"       信仰公理: {', '.join(t['faith_axioms'])}")
