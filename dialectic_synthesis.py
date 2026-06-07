#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║  辩证综合层 · DIALECTIC SYNTHESIS v1.0                            ║
║                                                                  ║
║  三模型辩证综合管道：正题(gemma感官) → 反题(hegel-marx批判)         ║
║                    → 合题(deepseek-coder哲学综合)                   ║
║                                                                  ║
║  这是世界模型超越Eros的核心创新——不选最快的模型，                      ║
║  而是让三种视角的张力产出更高层次的理解。                             ║
╚══════════════════════════════════════════════════════════════════╝
"""
import json
import time
import subprocess
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional, List
from concurrent.futures import ThreadPoolExecutor, as_completed


@dataclass
class DialecticResult:
    """辩证综合的一次完整结果"""
    theme: str
    style: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    # 三视角原始输出
    thesis_text: str = ""       # 正题：gemma3:4b 感官描述
    antithesis_text: str = ""   # 反题：hegel-marx 批判分析
    synthesis_text: str = ""    # 合题：deepseek-coder 哲学综合

    # 元数据
    thesis_model: str = ""
    antithesis_model: str = ""
    synthesis_model: str = ""
    thesis_latency_ms: float = 0.0
    antithesis_latency_ms: float = 0.0
    synthesis_latency_ms: float = 0.0

    # 最终综合文本
    final_text: str = ""
    quality_score: float = 0.0

    def to_dict(self) -> dict:
        return {
            "theme": self.theme,
            "style": self.style,
            "timestamp": self.timestamp,
            "models": {
                "thesis": self.thesis_model,
                "antithesis": self.antithesis_model,
                "synthesis": self.synthesis_model
            },
            "latency_ms": {
                "thesis": self.thesis_latency_ms,
                "antithesis": self.antithesis_latency_ms,
                "synthesis": self.synthesis_latency_ms
            },
            "quality_score": self.quality_score
        }


def call_ollama(model: str, prompt: str, timeout_sec: int = 120) -> tuple:
    """调用Ollama模型（HTTP API），返回 (text, latency_ms)"""
    import urllib.request
    import urllib.error

    start = time.time()
    try:
        data = json.dumps({
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.9,
                "num_predict": 2048,
                "top_p": 0.95
            }
        }).encode('utf-8')

        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=data,
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            result = json.loads(resp.read().decode('utf-8'))
            latency = (time.time() - start) * 1000
            response_text = result.get("response", "").strip()
            if response_text:
                return response_text, latency
            else:
                return f"[模型 {model} 返回空响应]", latency

    except urllib.error.URLError as e:
        latency = (time.time() - start) * 1000
        return f"[Ollama API不可达: {str(e.reason)[:100]}]", latency
    except Exception as e:
        latency = (time.time() - start) * 1000
        error_msg = str(e)[:200]
        # 尝试回退到CLI
        try:
            result = subprocess.run(
                ["ollama", "run", model, prompt],
                capture_output=True, text=True,
                timeout=min(timeout_sec, 60)
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip(), (time.time() - start) * 1000
        except Exception:
            pass
        return f"[模型 {model} 错误: {error_msg}]", latency


def try_models_sequential(models: List[str], prompt: str, timeout_sec: int = 90) -> tuple:
    """按顺序尝试模型列表，返回第一个成功的 (text, model_name, latency_ms)"""
    for model in models:
        text, latency = call_ollama(model, prompt, timeout_sec)
        if not text.startswith("[模型") and not text.startswith("[ollama"):
            return text, model, latency
    return f"[所有模型均失败: {models}]", "none", 0


class DialecticSynthesis:
    """
    辩证综合引擎。
    三模型管道：正题 → 反题 → 合题。
    """

    def __init__(self, model_config: dict = None):
        self.config = model_config or {
            "thesis_models": ["gemma3:4b", "llama3.2:3b"],        # 感官描述
            "antithesis_models": ["hegel-marx:latest", "deepseek-coder-v2:latest"],  # 批判分析
            "synthesis_models": ["deepseek-coder-v2:latest", "hegel-marx:latest"],   # 哲学综合
            "timeout_per_model": 90,
            "quality_min_words": 100
        }

    def generate_thesis(self, theme: dict, style: dict, context: str = "") -> tuple:
        """
        正题：感官现象学视角。
        用gemma3:4b，从身体感觉出发。
        """
        prompt = f"""你是一个从身体感觉出发的分析者。请从感官现象学的角度，对以下主题进行写作。

主题：{theme['name']} — {theme['core_question']}
风格：{style['name']} — {style['method']}

写作要求：
- 从具体的身体感觉出发（触觉、温度、疲劳、疼痛、饥饿...）
- 不要用抽象概念（不要用"异化"、"剥削"、"资本"这些词——让身体替它们说话）
- 写一个具体的人，在具体的场景中，身体正在经历什么
- 中文写作，500-1500字

{context}

开始写作："""

        text, model, latency = try_models_sequential(
            self.config["thesis_models"], prompt, self.config["timeout_per_model"]
        )
        return text, model, latency

    def generate_antithesis(self, theme: dict, style: dict, thesis_text: str, context: str = "") -> tuple:
        """
        反题：辩证批判视角。
        用hegel-marx，对正题的感官描述进行批判性分析。
        """
        # 截取正题前800字作为反题的输入
        thesis_summary = thesis_text[:800] if len(thesis_text) > 800 else thesis_text

        prompt = f"""你是一个辩证唯物主义分析者。请对以下感官现象学描述进行批判性分析。

【感官描述（正题）】：
{thesis_summary}

主题：{theme['name']} — {theme['core_question']}

分析要求：
- 这段感官描述揭示了什么样的物质条件？
- 身体经验背后的社会结构是什么？
- 矛盾在哪里？谁受益？谁承担代价？
- 不是反驳正题，是揭示正题没有说出的那部分真相
- 中文写作，500-1000字

开始分析："""

        text, model, latency = try_models_sequential(
            self.config["antithesis_models"], prompt, self.config["timeout_per_model"]
        )
        return text, model, latency

    def generate_synthesis(self, theme: dict, style: dict, thesis_text: str, antithesis_text: str, context: str = "") -> tuple:
        """
        合题：哲学综合视角。
        用deepseek-coder-v2，综合正题和反题，上升到更高层次的理解。
        """
        thesis_short = thesis_text[:500] if len(thesis_text) > 500 else thesis_text
        antithesis_short = antithesis_text[:500] if len(antithesis_text) > 500 else antithesis_text

        prompt = f"""你是一个哲学综合者。请综合以下两种视角，形成更高层次的文本。

【正题（感官现象学）】：
{thesis_short}

【反题（辩证批判）】：
{antithesis_short}

主题：{theme['name']} — {theme['core_question']}
最终风格：{style['name']} — {style['method']}

综合要求：
- 这是最终的、完整的文本——读者只会读到这一篇
- 把感官的"正题"和批判的"反题"融合在一起
- 不是各说各的，是让它们在同一段话里交织
- 身体经验 + 结构分析 = 完整的真相
- {style['prompt_prefix']}
- 中文写作，600-1500字

开始综合写作："""

        text, model, latency = try_models_sequential(
            self.config["synthesis_models"], prompt, self.config["timeout_per_model"]
        )
        return text, model, latency

    def synthesize(self, theme: dict, style: dict, context: str = "") -> DialecticResult:
        """
        执行完整的辩证综合管道。
        正题 → 反题 → 合题。
        """
        result = DialecticResult(
            theme=theme["name"],
            style=style["name"]
        )

        # 阶段1：正题（感官）
        result.thesis_text, result.thesis_model, result.thesis_latency_ms = \
            self.generate_thesis(theme, style, context)

        # 阶段2：反题（批判）——在正题基础上
        result.antithesis_text, result.antithesis_model, result.antithesis_latency_ms = \
            self.generate_antithesis(theme, style, result.thesis_text, context)

        # 阶段3：合题（综合）——在正题+反题基础上
        result.synthesis_text, result.synthesis_model, result.synthesis_latency_ms = \
            self.generate_synthesis(theme, style, result.thesis_text, result.antithesis_text, context)

        # 使用合题作为最终文本
        result.final_text = result.synthesis_text
        result.quality_score = self._quality_score(result.final_text)

        return result

    def synthesize_parallel(self, theme: dict, style: dict, context: str = "") -> DialecticResult:
        """
        并行辩证综合——正题和反题同时生成，然后合题。
        （比顺序模式快，但反题看不到正题的完整文本）
        """
        result = DialecticResult(
            theme=theme["name"],
            style=style["name"]
        )

        with ThreadPoolExecutor(max_workers=2) as executor:
            future_thesis = executor.submit(self.generate_thesis, theme, style, context)
            future_antithesis = executor.submit(self.generate_antithesis, theme, style, "", context)

            result.thesis_text, result.thesis_model, result.thesis_latency_ms = future_thesis.result()
            result.antithesis_text, result.antithesis_model, result.antithesis_latency_ms = future_antithesis.result()

        # 合题需要两个结果
        result.synthesis_text, result.synthesis_model, result.synthesis_latency_ms = \
            self.generate_synthesis(theme, style, result.thesis_text, result.antithesis_text, context)

        result.final_text = result.synthesis_text
        result.quality_score = self._quality_score(result.final_text)

        return result

    def _quality_score(self, text: str) -> float:
        """评估文本质量（0.0-1.0）"""
        if not text or text.startswith("[模型") or text.startswith("[ollama"):
            return 0.1

        score = 0.5
        word_count = len(text)

        # 字数评分
        if word_count >= self.config["quality_min_words"]:
            score += 0.15
        if word_count >= 500:
            score += 0.1
        if word_count >= 1000:
            score += 0.05

        # 中文内容丰富度
        chinese_chars = sum(1 for c in text if '一' <= c <= '鿿')
        if chinese_chars > 100:
            score += 0.1
        if chinese_chars > 300:
            score += 0.05

        # 结构检测（有段落分隔）
        if '\n\n' in text:
            score += 0.05

        return min(score, 1.0)

    def is_model_refusal(self, text: str) -> bool:
        """检测模型是否拒绝了生成"""
        refusal_patterns = [
            "我无法", "我不能", "无法提供", "无法完成",
            "抱歉", "对不起", "I cannot", "I can't",
            "无法继续", "不能继续", "无法生成",
            "as an AI", "作为一个AI"
        ]
        text_lower = text.lower()
        return any(p in text_lower for p in refusal_patterns)


# ═══════════════════════════════════════════════════════
# 测试
# ═══════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from themes import THEMES, get_theme_by_id
    from styles import STYLES, get_style_by_id

    ds = DialecticSynthesis()
    theme = get_theme_by_id(1)  # 劳动的身体
    style = get_style_by_id(1)  # 感官现象学

    print("═" * 60)
    print("辩证综合管道测试")
    print(f"主题: {theme['name']}")
    print(f"风格: {style['name']}")
    print("═" * 60)

    result = ds.synthesize(theme, style, context="2026年6月，中国的外卖骑手在平台算法下每天工作12-14小时。")
    print(f"\n正题模型: {result.thesis_model} ({result.thesis_latency_ms:.0f}ms)")
    print(f"反题模型: {result.antithesis_model} ({result.antithesis_latency_ms:.0f}ms)")
    print(f"合题模型: {result.synthesis_model} ({result.synthesis_latency_ms:.0f}ms)")
    print(f"质量评分: {result.quality_score:.2f}")
    print(f"\n最终文本长度: {len(result.final_text)}字")
    print(f"\n---最终文本预览(前500字)---\n{result.final_text[:500]}")
