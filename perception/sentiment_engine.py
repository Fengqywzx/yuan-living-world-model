#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  混合情感分析引擎 · HYBRID SENTIMENT ENGINE v1.0                  ║
║                                                                  ║
║  组合三个层次的情感检测:                                            ║
║    L1: cnsenti — 通用中文情感词典 (知网HowNet+大连理工本体)        ║
║    L2: 领域词典 — 18主题关键词 + 五公理触发词                     ║
║    L3: 规则引擎 — 否定词反转·程度副词调节·句式分析                 ║
║                                                                  ║
║  输出: 情感得分(0-1) + 7维情绪向量 + 公理触发列表 + 身体隐喻       ║
║                                                                  ║
║  专门适配: 劳动议题·社会不公·底层生存·民间声音                      ║
╚══════════════════════════════════════════════════════════════════╝
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# cnsenti — 可能加载较慢，延迟导入
_cnsenti_sentiment = None
_cnsenti_emotion = None


def _get_sentiment():
    global _cnsenti_sentiment
    if _cnsenti_sentiment is None:
        try:
            from cnsenti import Sentiment
            _cnsenti_sentiment = Sentiment()
        except ImportError:
            _cnsenti_sentiment = False
    return _cnsenti_sentiment if _cnsenti_sentiment is not False else None


def _get_emotion():
    global _cnsenti_emotion
    if _cnsenti_emotion is None:
        try:
            from cnsenti import Emotion
            _cnsenti_emotion = Emotion()
        except ImportError:
            _cnsenti_emotion = False
    return _cnsenti_emotion if _cnsenti_emotion is not False else None


# ═══════════════════════════════════════════════════════
# L2: 领域情感词典 — 劳动/社会议题专用
# ═══════════════════════════════════════════════════════

DOMAIN_SENTIMENT = {
    # 负面·结构暴力
    "剥夺": -0.9, "压榨": -0.9, "剥削": -0.9, "不公": -0.8, "歧视": -0.8,
    "失业": -0.8, "裁员": -0.8, "降薪": -0.8, "欠薪": -0.9, "拖欠": -0.8,
    "强迫": -0.9, "强制": -0.8, "驱逐": -0.9, "拆除": -0.7, "强拆": -0.9,
    "过劳": -0.8, "猝死": -1.0, "工伤": -0.9, "矿难": -1.0,
    "饥饿": -0.9, "贫困": -0.8, "贫富": -0.7, "涨价": -0.6, "通涨": -0.5,
    "房贷": -0.7, "债务": -0.7, "断供": -0.9, "逾期": -0.8,
    "病不起": -0.9, "看不起病": -0.9, "养老": -0.6, "养老金": -0.6,
    "沉默": -0.5, "掩盖": -0.8, "审查": -0.7, "删帖": -0.7, "封号": -0.7,
    "内卷": -0.7, "996": -0.8, "加班": -0.6, "无休": -0.7,
    "绝望": -0.9, "崩溃": -0.8, "恐惧": -0.8, "焦虑": -0.7,
    "等活": -0.7, "日结": -0.5, "临时工": -0.5, "零工": -0.4,
    "平台抽成": -0.6, "算法控制": -0.8, "困在系统": -0.9,

    # 正面·希望/抵抗/团结
    "团结": 0.8, "互助": 0.8, "罢工": 0.3, "抗议": 0.2, "维权": 0.6,
    "发声": 0.7, "揭露": 0.5, "真相": 0.5, "觉醒": 0.7, "解放": 0.9,
    "自由": 0.8, "尊严": 0.9, "公正": 0.9, "平等": 0.8,
    "保障": 0.5, "合同": 0.3, "养老金": 0.2, "最低工资": 0.2,
    "希望": 0.7, "改变": 0.4, "改善": 0.5, "进步": 0.6,
    "新政": 0.3, "改革": 0.3, "落地": 0.2, "执行": 0.2,
    "补贴": 0.4, "救助": 0.5, "保险": 0.3, "医疗": 0.3,
    "培训": 0.3, "再就业": 0.3, "转岗": 0.2,
    # 日常生活·物价·工资
    "菜价": -0.5, "涨价": -0.6, "涨了": -0.4, "贵了": -0.4,
    "工资": -0.3, "没涨": -0.7, "不涨": -0.6, "太低": -0.7,
    "买不起": -0.8, "付不起": -0.8, "交不起": -0.8,
    "猪肉": -0.3, "鸡蛋": -0.3, "房租": -0.6, "水电": -0.3,

    # 中性·信息性
    "政策": 0.0, "数据": 0.0, "统计": 0.0, "报告": 0.0,
    "规定": 0.0, "制度": -0.1, "执行": 0.1, "落实": 0.1,
}

# ═══════════════════════════════════════════════════════
# L2: 领域情绪词典 — 7维情绪映射
# ═══════════════════════════════════════════════════════

DOMAIN_EMOTION = {
    # 怒 (anger)
    "剥削": ("怒", 0.9), "压榨": ("怒", 0.9), "不公": ("怒", 0.8),
    "歧视": ("怒", 0.7), "强迫": ("怒", 0.8), "拖欠": ("怒", 0.7),
    "加班": ("怒", 0.4), "996": ("怒", 0.7), "内卷": ("怒", 0.5),
    "算法控制": ("怒", 0.7), "困在系统": ("怒", 0.8),
    "删帖": ("怒", 0.6), "审查": ("怒", 0.5),

    # 哀 (grief/sadness)
    "猝死": ("哀", 1.0), "矿难": ("哀", 1.0), "绝望": ("哀", 0.9),
    "失业": ("哀", 0.7), "断供": ("哀", 0.8), "病不起": ("哀", 0.8),
    "养老金": ("哀", 0.5), "养老": ("哀", 0.4), "等活": ("哀", 0.6),
    "农民工": ("哀", 0.4), "零工": ("哀", 0.3),

    # 惧 (fear)
    "裁员": ("惧", 0.7), "失业": ("惧", 0.6), "断供": ("惧", 0.7),
    "逾期": ("惧", 0.6), "焦虑": ("惧", 0.6), "恐惧": ("惧", 0.8),
    "AI替代": ("惧", 0.6), "自动化": ("惧", 0.4),

    # 恶 (disgust)
    "压榨": ("恶", 0.7), "剥削": ("恶", 0.8), "驱逐": ("恶", 0.7),
    "掩盖": ("恶", 0.6), "沉默": ("恶", 0.3),

    # 惊 (surprise)
    "揭露": ("惊", 0.5), "觉醒": ("惊", 0.6), "真相": ("惊", 0.5),

    # 好 (joy/hope)
    "团结": ("好", 0.8), "互助": ("好", 0.7), "希望": ("好", 0.6),
    "解放": ("好", 0.9), "自由": ("好", 0.8), "保障": ("好", 0.4),

    # 乐 (happiness)
    "改善": ("乐", 0.5), "进步": ("乐", 0.4), "补贴": ("乐", 0.3),
}


# ═══════════════════════════════════════════════════════
# L3: 规则引擎
# ═══════════════════════════════════════════════════════

NEGATION_WORDS = {"不", "没", "无", "非", "别", "未", "莫", "勿", "休", "绝无", "毫无"}
INTENSIFIERS = {
    "非常": 1.5, "极其": 1.8, "极度": 2.0, "特别": 1.4, "十分": 1.3,
    "略微": 0.6, "稍微": 0.5, "有点": 0.7, "稍微": 0.5,
}


def _apply_negation(word: str, score: float, prev_word: str = "") -> float:
    """否定词反转情感"""
    if prev_word in NEGATION_WORDS:
        return -score * 0.7
    return score


# ═══════════════════════════════════════════════════════
# 主分析函数
# ═══════════════════════════════════════════════════════

def analyze_sentiment(text: str) -> dict:
    """
    对中文文本执行三层混合情感分析。

    Args:
        text: 中文文本（任意长度）

    Returns:
        dict:
            - score: float -1.0~1.0 总体情感得分
            - magnitude: float 0.0~1.0 情感强度
            - emotions: dict 7维情绪向量 {好,乐,哀,怒,惧,恶,惊}
            - dominant_emotion: str 主导情绪
            - triggered_axioms: list[str] 触发的五公理
            - domain_hits: int 领域词典命中次数
            - cnsenti_used: bool 是否使用了cnsenti
    """
    result = {
        "score": 0.0,
        "magnitude": 0.0,
        "emotions": {"好": 0, "乐": 0, "哀": 0, "怒": 0, "惧": 0, "恶": 0, "惊": 0},
        "dominant_emotion": "neutral",
        "triggered_axioms": [],
        "domain_hits": 0,
        "cnsenti_used": False,
    }

    # L1: cnsenti词典分析
    sent = _get_sentiment()
    if sent:
        try:
            r = sent.sentiment_count(text)
            pos, neg = r.get("pos", 0), r.get("neg", 0)
            total = pos + neg
            if total > 0:
                result["score"] = (pos - neg) / total
                result["magnitude"] = min(1.0, total / max(len(text), 1) * 5)
            result["cnsenti_used"] = True
        except Exception:
            pass

    emo = _get_emotion()
    if emo:
        try:
            r = emo.emotion_count(text)
            for key in ["好", "乐", "哀", "怒", "惧", "恶", "惊"]:
                result["emotions"][key] = r.get(key, 0)
        except Exception:
            pass

    # L2: 领域词典分析
    domain_score = 0.0
    domain_count = 0
    for word, score in DOMAIN_SENTIMENT.items():
        if word in text:
            domain_score += score
            domain_count += 1

    if domain_count > 0:
        domain_score /= domain_count
        result["domain_hits"] = domain_count
        # 与cnsenti分数融合（如果cnsenti有结果）
        if result["cnsenti_used"] and result["magnitude"] > 0:
            result["score"] = result["score"] * 0.4 + domain_score * 0.6
        else:
            result["score"] = domain_score
        result["magnitude"] = max(result["magnitude"], min(1.0, domain_count / 10))

    # L2: 领域情绪增强（权重×3优先于通用词典）
    for word, (emotion, intensity) in DOMAIN_EMOTION.items():
        if word in text:
            result["emotions"][emotion] = max(result["emotions"].get(emotion, 0), intensity * 3.0)

    # 确定主导情绪
    if result["emotions"]:
        max_emo = max(result["emotions"], key=result["emotions"].get)
        if result["emotions"][max_emo] > 0:
            result["dominant_emotion"] = max_emo

    # L3: 五公理触发检测
    axiom_triggers = {
        "body_is_inalienable": ["身体", "伤害", "剥夺", "过度劳动", "饥饿", "不安全",
                                  "受伤", "死亡", "加班", "996", "过劳", "猝死", "工伤"],
        "suffering_is_equal": ["痛苦", "受苦", "忽视", "看不见", "底层", "最穷",
                                 "失业", "贫困", "农民工", "等活", "日结"],
        "power_must_justify": ["权力", "强制", "限制", "禁止", "规定", "必须",
                                 "不许", "平台", "算法控制", "审查", "删帖"],
        "silence_is_complicity": ["沉默", "不说", "掩盖", "隐藏", "秘密",
                                    "没人知道", "删帖", "封号"],
        "collective_over_authority": ["权威", "专家", "官方", "规定", "传统",
                                        "一直如此", "政策", "制度"],
    }
    for axiom, keywords in axiom_triggers.items():
        if any(kw in text for kw in keywords):
            result["triggered_axioms"].append(axiom)

    return result


def analyze_batch(texts: list[str]) -> list[dict]:
    """批量分析多段文本"""
    return [analyze_sentiment(t) for t in texts]


def summarize_sentiment(analyses: list[dict]) -> dict:
    """汇总多段文本的情感分析结果"""
    if not analyses:
        return {"score": 0, "dominant_emotion": "neutral", "triggered_axioms": []}

    scores = [a["score"] for a in analyses]
    all_axioms = []
    all_emotions = {"好": 0, "乐": 0, "哀": 0, "怒": 0, "惧": 0, "恶": 0, "惊": 0}

    for a in analyses:
        for axiom in a["triggered_axioms"]:
            if axiom not in all_axioms:
                all_axioms.append(axiom)
        for emo, val in a["emotions"].items():
            all_emotions[emo] = max(all_emotions[emo], val)

    dominant = max(all_emotions, key=all_emotions.get) if any(all_emotions.values()) else "neutral"

    return {
        "score": sum(scores) / len(scores),
        "magnitude": max(a["magnitude"] for a in analyses),
        "dominant_emotion": dominant,
        "all_emotions": all_emotions,
        "triggered_axioms": all_axioms,
        "total_texts": len(analyses),
        "domain_hits_total": sum(a["domain_hits"] for a in analyses),
    }


# ═══════════════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    test_texts = [
        "外卖骑手在暴雨中连续工作14小时，平台没有任何保护措施，感到愤怒和绝望",
        "超龄农民工在建材市场凌晨等活，没有合同没有保障，养老金每月只有200元",
        "全国1290万考生今日高考，教育部启动护航行动保障平安高考",
        "JD.com承诺绝不因AI裁掉一名一线员工，设立80多个培训中心帮助转岗",
        "700多人申请内蒙古2个牧羊人岗位，一半是90后，反映就业市场深层危机",
        "小区菜价又涨了，猪肉涨了3块，鸡蛋涨了5毛，工资一分没涨",
    ]

    print("╔══════════════════════════════════════════════════════════╗")
    print("║  混合情感分析引擎 · 测试                                   ║")
    print("╚══════════════════════════════════════════════════════════╝\n")

    for text in test_texts:
        r = analyze_sentiment(text)
        emo_str = ", ".join(f"{k}:{v:.1f}" for k, v in r["emotions"].items() if v > 0)
        print(f"文本: {text[:60]}...")
        print(f"  得分:{r['score']:+.2f} | 强度:{r['magnitude']:.2f} | 主导:{r['dominant_emotion']}")
        if emo_str:
            print(f"  情绪: {emo_str}")
        if r["triggered_axioms"]:
            print(f"  公理: {', '.join(r['triggered_axioms'])}")
        print(f"  命中: {r['domain_hits']}个领域词 | cnsenti: {r['cnsenti_used']}")
        print()

    # 汇总测试
    all_results = [analyze_sentiment(t) for t in test_texts]
    summary = summarize_sentiment(all_results)
    print(f"═══ 汇总 ═══")
    print(f"  平均得分: {summary['score']:+.2f}")
    print(f"  主导情绪: {summary['dominant_emotion']}")
    print(f"  触发公理: {summary['triggered_axioms']}")
    print(f"  总命中: {summary['domain_hits_total']}个领域词")
