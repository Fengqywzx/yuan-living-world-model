#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  民间声音管道 · GRASSROOTS PIPELINE v1.0                          ║
║                                                                  ║
║  活体世界模型的"耳朵"——倾听普通人的声音。                           ║
║                                                                  ║
║  这是整个感知系统中最关键的部分。                                    ║
║  不是精英的声音。不是专家的声音。不是官方的声音。                      ║
║  是劳动人民的声音——那些通常不被听见的声音。                           ║
║                                                                  ║
║  来源:                                                             ║
║    微博热搜 — 群众最关心什么                                        ║
║    知乎热榜 — 多元意见碰撞                                          ║
║    豆瓣小组 — 真实生活讨论                                          ║
║    贴吧/虎扑 — 最底层声音                                           ║
║    B站评论区 — 年轻一代想法                                         ║
║                                                                  ║
║  输出: 每日"民间情绪报告" (Grassroots Sentiment Report)             ║
║                                                                  ║
║  原则:                                                              ║
║    不美化。不简化。不"总结"成无害的学术语言。                          ║
║    让声音保持它们原本的粗糙、愤怒、焦虑、希望和幽默。                    ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field, asdict
from collections import defaultdict, Counter, deque
from concurrent.futures import ThreadPoolExecutor, as_completed

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "perception"
DATA_DIR.mkdir(parents=True, exist_ok=True)

REPORT_DIR = PROJECT_ROOT / "data" / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ═══════════════════════════════════════════════════════
# 民间声音源
# ═══════════════════════════════════════════════════════

GRASSROOTS_SOURCES = [
    {
        "id": "weibo_hot",
        "name": "微博热搜",
        "description": "中国最大的社交媒体平台热搜榜——反映群众即时关注",
        "mcp_tool": "mcp__news-china",
        "query": "微博热搜榜 今日 hot",
        "voice_type": "众声喧哗",  # 短平快的大众反应
        "audience": "全民——从白领到蓝领到学生",
    },
    {
        "id": "zhihu_hot",
        "name": "知乎热榜",
        "description": "高质量问答社区热榜——多元意见与理性辩论",
        "mcp_tool": "mcp__news-china",
        "query": "知乎热榜 今日 高赞",
        "voice_type": "理性辩论",  # 相对深度讨论
        "audience": "受过教育的城市青年",
    },
    {
        "id": "douban_groups",
        "name": "豆瓣小组",
        "description": "兴趣小组社区——真实生活讨论与情感分享",
        "mcp_tool": "mcp__web-search",
        "query": "site:douban.com/group 生活 讨论 今日",
        "voice_type": "私密倾诉",  # 个人化、情感化
        "audience": "文艺青年·城市中产·女性居多",
    },
    {
        "id": "tieba",
        "name": "百度贴吧",
        "description": "中国最大的论坛社区——最真实的底层与草根声音",
        "mcp_tool": "mcp__web-search",
        "query": "site:tieba.baidu.com 热议 今日",
        "voice_type": "野性草根",  # 最不加修饰的声音
        "audience": "全阶层——特别是低线城市·蓝领·学生",
    },
    {
        "id": "hupu",
        "name": "虎扑步行街",
        "description": "体育和直男社区——最直接的男性普通人声音",
        "mcp_tool": "mcp__web-search",
        "query": "site:hupu.com 热议 步行街",
        "voice_type": "直男现实",  # 务实、直接、不矫情
        "audience": "普通年轻男性——大学生到基层",
    },
    {
        "id": "bilibili_comments",
        "name": "B站评论区",
        "description": "视频弹幕社区——Z世代的价值判断与情绪表达",
        "mcp_tool": "mcp__web-search",
        "query": "site:bilibili.com 热议 评论 hot",
        "voice_type": "世代之音",  # 年轻人的价值判断
        "audience": "Z世代——15-30岁",
    },
]


# ═══════════════════════════════════════════════════════
# 情绪与议题分类
# ═══════════════════════════════════════════════════════

# 民间关心的核心议题——不是抽象的"民生"，是具体的痛点和希望
CORE_ISSUES = {
    "employment": {
        "name": "就业与收入",
        "keywords": ["工作", "工资", "失业", "裁员", "外卖", "滴滴", "打工",
                     "收入", "涨薪", "拖欠", "兼职", "副业", "35岁", "内卷"],
        "faith_axiom": "body_is_inalienable",
    },
    "housing": {
        "name": "房子与居住",
        "keywords": ["房价", "房贷", "租房", "城中村", "棚改", "拆迁",
                     "首付", "公积金", "房东", "租金", "物业", "烂尾楼"],
        "faith_axiom": "body_is_inalienable",
    },
    "food_safety": {
        "name": "食品安全与健康",
        "keywords": ["食品", "安全", "有毒", "添加剂", "污染", "假货",
                     "药品", "医院", "看病", "医保", "体检", "致癌"],
        "faith_axiom": "body_is_inalienable",
    },
    "education": {
        "name": "教育与未来",
        "keywords": ["学校", "教育", "高考", "学区房", "补课", "内卷",
                     "考研", "升学", "学费", "幼儿园", "职业教育", "博士"],
        "faith_axiom": "power_must_justify",
    },
    "inequality": {
        "name": "贫富差距与不公",
        "keywords": ["贫富", "差距", "富人", "穷人", "不公", "腐败",
                     "特权", "关系", "公平", "分配", "阶层", "资本"],
        "faith_axiom": "suffering_is_equal",
    },
    "labor_rights": {
        "name": "劳动权利",
        "keywords": ["996", "加班", "休息", "假期", "工伤", "维权",
                     "工会", "罢工", "讨薪", "合同", "试用期", "辞职"],
        "faith_axiom": "body_is_inalienable",
    },
    "daily_life": {
        "name": "日常生活",
        "keywords": ["买菜", "做饭", "地铁", "公交", "堵车", "天气",
                     "水电", "取暖", "网络", "手机", "快递", "外卖"],
        "faith_axiom": None,
    },
    "hope_and_despair": {
        "name": "希望与绝望",
        "keywords": ["希望", "绝望", "未来", "躺平", "佛系", "润",
                     "奋斗", "梦想", "迷茫", "焦虑", "抑郁", "意义"],
        "faith_axiom": "silence_is_complicity",
    },
}

EMOTIONS = {
    "anger": {"name": "愤怒", "keywords": ["气死", "愤怒", "凭什么", "太气人", "怒了",
                                          "忍无可忍", "暴怒", "恶心", "cnm", "卧槽"]},
    "anxiety": {"name": "焦虑", "keywords": ["焦虑", "担心", "怎么办", "恐惧", "害怕",
                                            "压得喘不过气", "失眠", "崩溃"]},
    "hopelessness": {"name": "无力感", "keywords": ["没办法", "认命", "唉", "算了",
                                                   "躺平", "放弃", "无所谓", "随便"]},
    "hope": {"name": "希望", "keywords": ["希望", "加油", "支持", "坚持", "会好的",
                                         "正能量", "感动", "温暖", "真好"]},
    "humor": {"name": "自嘲/幽默", "keywords": ["笑死", "哈哈哈", "蚌埠住了", "绝了",
                                               "绷不住了", "典", "太真实了", "难绷"]},
    "solidarity": {"name": "团结/共鸣", "keywords": ["我也是", "同样", "感同身受", "兄弟",
                                                    "姐妹们", "互相", "一起", "我们"]},
}


# ═══════════════════════════════════════════════════════

@dataclass
class GrassrootsVoice:
    """一条民间声音"""
    id: str
    source: str          # weibo_hot / zhihu_hot / etc.
    content: str
    original_text: str = ""
    issue: str = ""      # 归类到哪个核心议题
    emotion: str = ""    # 主导情绪
    intensity: float = 0.5  # 情绪强度
    upvotes_or_heat: int = 0  # 热度指标
    collected_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class GrassrootsReport:
    """民间情绪报告"""
    id: str
    timestamp: str
    date: str
    total_voices: int
    source_distribution: dict
    issue_distribution: dict      # 议题分布
    emotion_distribution: dict    # 情绪分布
    trending_issues: list         # 今日最热议题
    representative_voices: list   # 代表性声音（原文引用）
    hot_keywords: list            # 热门关键词
    model_commentary: str = ""    # 模型对这份报告的解读
    summary: str = ""


class GrassrootsPipeline:
    """
    民间声音管道。

    这是活体世界模型"紧贴劳苦大众"的数据基础。
    每天采集一次，生成"民间情绪报告"。

    原则:
    - 引用原文——不改写、不美化、不"学术化"
    - 保留粗粝感——劳动人民的声音不是干净的
    - 关注"谁在受苦"——从信仰公理出发分析
    """

    def __init__(self):
        self.data_dir = DATA_DIR
        self.report_dir = REPORT_DIR
        self.reports_file = self.report_dir / "grassroots_reports.jsonl"

        # 内存
        self.voices: deque[GrassrootsVoice] = deque(maxlen=1000)
        self.daily_reports: deque[GrassrootsReport] = deque(maxlen=90)  # 季度

        self._executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="grass-")

    def collect(self) -> GrassrootsReport:
        """执行一次完整采集并生成报告"""
        print("[GRASSROOTS] 👂 开始倾听民间声音...")

        all_voices = []

        # 并行采集各来源
        futures = {
            self._executor.submit(self._collect_source, src): src
            for src in GRASSROOTS_SOURCES
        }

        for future in as_completed(futures):
            src = futures[future]
            try:
                voices = future.result(timeout=30)
                all_voices.extend(voices)
                print(f"[GRASSROOTS]   {src['name']}: {len(voices)} 条声音")
            except Exception as e:
                print(f"[GRASSROOTS]   {src['name']}: ⚠️ ({e})")

        # 分类到议题
        for voice in all_voices:
            voice.issue = self._classify_issue(voice.content)
            voice.emotion = self._classify_emotion(voice.content)
            self.voices.append(voice)

        # 生成报告
        report = self._generate_report(all_voices)
        self.daily_reports.append(report)
        self._save_report(report)

        print(f"[GRASSROOTS] ✅ 报告生成 — {len(all_voices)}条声音, "
              f"最热议题: {report.trending_issues[:3]}")

        return report

    def _collect_source(self, source: dict) -> list[GrassrootsVoice]:
        """采集单个民间声音源"""
        voices = []

        # 框架层——实际运行时通过MCP工具执行
        voice = GrassrootsVoice(
            id=f"{source['id']}_{int(time.time())}",
            source=source["id"],
            content=f"[待采集·运行时通过MCP执行] {source['name']}: {source['description']}",
            upvotes_or_heat=0,
        )
        voices.append(voice)

        return voices

    def _classify_issue(self, text: str) -> str:
        """将声音归类到核心议题"""
        scores = {}
        text_lower = text.lower()
        for issue_id, issue in CORE_ISSUES.items():
            score = sum(1 for kw in issue["keywords"] if kw in text_lower)
            if score > 0:
                scores[issue_id] = score
        return max(scores, key=scores.get) if scores else "daily_life"

    def _classify_emotion(self, text: str) -> str:
        """识别主导情绪"""
        scores = {}
        text_lower = text.lower()
        for emo_id, emo in EMOTIONS.items():
            score = sum(1 for kw in emo["keywords"] if kw in text_lower)
            if score > 0:
                scores[emo_id] = score
        return max(scores, key=scores.get) if scores else "hope"

    def _generate_report(self, voices: list[GrassrootsVoice]) -> GrassrootsReport:
        """生成民间情绪报告"""
        today = datetime.now().strftime("%Y-%m-%d")

        # 来源分布
        source_dist = Counter(v.source for v in voices)

        # 议题分布
        issue_dist = Counter(v.issue for v in voices)

        # 情绪分布
        emotion_dist = Counter(v.emotion for v in voices)

        # 热词
        all_words = []
        for v in voices:
            all_words.extend(w for w in v.content.lower().split() if len(w) > 1)
        hot_keywords = [w for w, c in Counter(all_words).most_common(30)]

        # 最热议题
        trending = sorted(issue_dist.items(), key=lambda x: x[1], reverse=True)
        trending_issues = [
            {
                "issue": issue_id,
                "name": CORE_ISSUES.get(issue_id, {}).get("name", issue_id),
                "count": count,
                "faith_axiom": CORE_ISSUES.get(issue_id, {}).get("faith_axiom", ""),
            }
            for issue_id, count in trending[:5]
        ]

        # 代表性声音（最高热度）
        representative = sorted(voices, key=lambda v: v.upvotes_or_heat, reverse=True)[:10]
        rep_voices = [{"source": v.source, "content": v.content[:200],
                       "issue": v.issue, "emotion": v.emotion}
                      for v in representative]

        # 情绪解读
        dominant_emotion = max(emotion_dist, key=emotion_dist.get) if emotion_dist else "hope"
        emotion_name = EMOTIONS.get(dominant_emotion, {}).get("name", dominant_emotion)

        summary = (
            f"【{today} 民间情绪报告】\n"
            f"今日采集 {len(voices)} 条声音。\n"
            f"人们最关心: {trending_issues[0]['name'] if trending_issues else '日常生活'}。\n"
            f"主导情绪: {emotion_name}。\n"
        )

        # 添加信仰公理视角
        triggered_axioms = set()
        for issue in trending_issues:
            if issue.get("faith_axiom"):
                triggered_axioms.add(issue["faith_axiom"])

        if triggered_axioms:
            summary += f"\n被触发的公理: {', '.join(triggered_axioms)}。"
        if "suffering_is_equal" in triggered_axioms:
            summary += "\n大量痛苦正在被忽视。沉默正在发生。"
        if "body_is_inalienable" in triggered_axioms:
            summary += "\n身体正在被剥夺——通过劳动、住房、食品的不安全。"
        if "silence_is_complicity" in triggered_axioms:
            summary += "\n有些声音是沉默。沉默也是声音——最大的那种。"

        return GrassrootsReport(
            id=f"grass_{today}",
            timestamp=datetime.now().isoformat(),
            date=today,
            total_voices=len(voices),
            source_distribution=dict(source_dist),
            issue_distribution=dict(issue_dist),
            emotion_distribution=dict(emotion_dist),
            trending_issues=trending_issues,
            representative_voices=rep_voices,
            hot_keywords=hot_keywords,
            summary=summary,
        )

    # ═══════════════════════════════════════════════════════
    # 查询
    # ═══════════════════════════════════════════════════════

    def get_latest_report(self) -> Optional[GrassrootsReport]:
        return self.daily_reports[-1] if self.daily_reports else None

    def get_issue_trend(self, issue_id: str, days: int = 7) -> list[dict]:
        """获取某个议题的趋势"""
        cutoff = datetime.now() - timedelta(days=days)
        trend = []
        for report in self.daily_reports:
            if datetime.fromisoformat(report.timestamp) > cutoff:
                count = report.issue_distribution.get(issue_id, 0)
                trend.append({"date": report.date, "count": count})
        return trend

    def _save_report(self, report: GrassrootsReport):
        try:
            with open(self.reports_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(asdict(report), ensure_ascii=False) + '\n')
        except Exception:
            pass


# ═══════════════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    pipeline = GrassrootsPipeline()

    print("╔══════════════════════════════════════════════════╗")
    print("║  民间声音管道 · GRASSROOTS PIPELINE              ║")
    print("╠══════════════════════════════════════════════════╣")
    print(f"║  声音源: {len(GRASSROOTS_SOURCES)}")
    print(f"║  核心议题: {len(CORE_ISSUES)}")
    print(f"║  情绪维度: {len(EMOTIONS)}")
    print("╠══════════════════════════════════════════════════╣")

    report = pipeline.collect()

    print(f"╠══════════════════════════════════════════════════╣")
    print(f"║  {report.summary}")
    print(f"╠══════════════════════════════════════════════════╣")
    print(f"║  议题分布:")
    for issue, count in sorted(report.issue_distribution.items(),
                               key=lambda x: x[1], reverse=True):
        name = CORE_ISSUES.get(issue, {}).get("name", issue)
        print(f"║    {name}: {count}")
    print(f"║  情绪分布:")
    for emotion, count in sorted(report.emotion_distribution.items(),
                                 key=lambda x: x[1], reverse=True):
        name = EMOTIONS.get(emotion, {}).get("name", emotion)
        print(f"║    {name}: {count}")
    print("╚══════════════════════════════════════════════════╝")
