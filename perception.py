#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  感知层 · PERCEPTION LAYER v1.0                                   ║
║                                                                  ║
║  世界模型的信息摄入系统。                                           ║
║  - 网络搜索当前事件                                                ║
║  - MCP服务器信息获取                                               ║
║  - 本地数据库查询                                                  ║
║  - 新闻聚合与分析                                                  ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import Optional, List
from concurrent.futures import ThreadPoolExecutor, as_completed


@dataclass
class PerceivedEvent:
    """感知到的一个事件"""
    source: str
    title: str
    description: str
    url: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    relevance_score: float = 0.5  # 与世界模型关注主题的相关度
    matched_themes: List[int] = field(default_factory=list)
    raw_content: str = ""


class PerceptionLayer:
    """
    感知层——世界模型的眼睛和耳朵。
    当前阶段：基于文本输入和API的信息摄入。
    未来阶段B+：摄像头、麦克风等传感器。
    """

    def __init__(self):
        self.cache = {}  # 简单内存缓存
        self.cache_ttl = 3600  # 1小时
        self._search_history: List[PerceivedEvent] = []

    # ═══════════════════════════════════════════════════════
    # 主接口：感知当前世界
    # ═══════════════════════════════════════════════════════

    def perceive(self, query: str = None, topics: List[str] = None) -> List[PerceivedEvent]:
        """
        感知当前世界状态。
        如果提供query，围绕该查询收集信息。
        如果提供topics，围绕这些主题收集信息。
        """
        events = []

        # 1. 从已有输入中感知（文本直接作为事件）
        if query:
            events.append(PerceivedEvent(
                source="user_input",
                title=query[:100],
                description=query,
                relevance_score=1.0
            ))

        # 2. 从内部知识库感知
        internal_events = self._perceive_internal(topics)
        events.extend(internal_events)

        return events

    def _perceive_internal(self, topics: List[str] = None) -> List[PerceivedEvent]:
        """从内部状态感知——当前为空，未来接入知识图谱"""
        # TODO: 接入auto_learner的知识图谱
        # TODO: 接入HEIMDALLR记忆检索
        return []

    def perceive_event(self, event_text: str, source: str = "direct_input") -> PerceivedEvent:
        """
        直接感知一个事件文本。
        分析它触发了哪些主题。
        """
        from themes import get_theme_by_keywords

        theme = get_theme_by_keywords(event_text)
        matched_themes = [theme["id"]] if theme else []

        event = PerceivedEvent(
            source=source,
            title=event_text[:100],
            description=event_text,
            matched_themes=matched_themes,
            relevance_score=0.8 if matched_themes else 0.3,
            raw_content=event_text
        )

        self._search_history.append(event)
        if len(self._search_history) > 100:
            self._search_history.pop(0)

        return event

    def search_web(self, query: str) -> List[PerceivedEvent]:
        """
        通过网络搜索感知事件。
        需要MCP服务器（web-search / firecrawl / brave-search）可用。
        当前返回空——在API Server集成时由MCP工具填充。
        """
        # 占位——实际搜索由MCP服务器通过API端点执行
        return []

    # ═══════════════════════════════════════════════════════
    # 分析
    # ═══════════════════════════════════════════════════════

    def analyze_relevance(self, event: PerceivedEvent, theme_ids: List[int] = None) -> float:
        """
        分析事件与指定主题的相关度。
        """
        if not theme_ids:
            from themes import THEMES
            theme_ids = [t["id"] for t in THEMES]

        from themes import get_theme_by_id
        score = 0.0
        text = (event.title + " " + event.description).lower()

        for tid in theme_ids:
            theme = get_theme_by_id(tid)
            if theme:
                matches = sum(1 for kw in theme["trigger_keywords"] if kw in text)
                if matches > 0:
                    score += min(matches / len(theme["trigger_keywords"]), 1.0)

        return min(score / max(len(theme_ids), 1), 1.0) + 0.3

    def get_recent_events(self, limit: int = 10) -> List[PerceivedEvent]:
        """获取最近感知到的事件"""
        return self._search_history[-limit:]

    def get_status(self) -> dict:
        """感知层状态"""
        return {
            "events_perceived": len(self._search_history),
            "recent_sources": list(set(e.source for e in self._search_history[-20:])),
            "cache_size": len(self.cache),
            "available": True  # L1感知层总是可用的（至少文本输入）
        }


if __name__ == "__main__":
    p = PerceptionLayer()

    # 测试
    event = p.perceive_event(
        "深圳富士康工人连续加班30天后在宿舍猝死，公司称系'个人健康原因'。媒体报道被删除。",
        source="test"
    )
    print(f"感知事件: {event.title}")
    print(f"匹配主题: {event.matched_themes}")
    print(f"相关度: {event.relevance_score}")
