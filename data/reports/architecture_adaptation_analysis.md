# 外部架构适配分析 · GBase + KernelBot
# 2026-06-07

## GBase (garyqlin/gbase v0.3.1) — 可借鉴设计

### 1. Mirror Memory 模式 → 适配 episodic.py
**设计**: 长期记忆+主动回忆机制。不是被动存储——是"主动检索相关记忆注入当前上下文"。
**适配**: episodic.py 已有 `retrieve()` — 需要在每次 consciousness.think() 前自动调用 `retrieve(internal_prompt)` 并将结果注入 system_prompt。
**改动**: consciousness._build_system_prompt() 中增加"相关记忆"段。

### 2. RSI 全进化周期 → 适配 life/growth.py
**设计**: 稳定性审计→性能评估→回滚决策→自动恢复。`full_evolution_cycle()` 可被调度触发。
**适配**: growth.py 目前只记录事件。可增加 `evolution_cycle()` 方法：检查能力变化→与7天前对比→生成进化报告→决定是否"蜕皮"。
**改动**: growth.py +30行

### 3. Quality Gates 多Agent审查 → 适配 consciousness 辩证思维
**设计**: 一个Agent构建→另一个审计→第三个判定。多视角审查输出质量。
**适配**: consciousness.dialectical_think() 已实现正反合——但缺少"质量门"。可增加第四步：合题→自我批判→修订合题。
**改动**: consciousness.py dialectical_think() +15行

## KernelBot (KernelCode/KernelBot) — 可借鉴设计

### 4. Causal Memory 因果链 → 适配 episodic.py
**设计**: trigger→goal→approach→outcome→lesson 五段因果链。不只记录"发生什么"——记录"为什么"。
**适配**: episodic.py 的 Episode 类型增加 "causal_chain" 类型。存储决策的完整因果链。
**改动**: episodic.py Episode 增加 causal_chain 字段 +15行

### 5. Behavioral DNA 13特征 → 适配 identity.py
**设计**: 13个可测量的人格特征，基于真实交互演化。每个用户有独立的沟通档案。
**适配**: identity.py 的 capabilities 目前是静态的。可增加 "traits" 维度：curiosity, empathy_workers, risk_tolerance, expression_style 等，基于思维输出自动更新。
**改动**: identity.py +20行

### 6. Memory Consolidation 6h周期 → 适配 episodic.py
**设计**: 每6小时自动合成近期记忆、提取新知识、合并冗余、识别缺口。
**适配**: episodic.py 的 forget_cycle() 目前只清理。增加 consolidate_cycle()：合并相似记忆→提取知识→更新世界模型。
**改动**: episodic.py +40行 + orchestrator.py 定时调用

## 优先采纳（按投入产出比排序）

| # | 模式 | 来源 | 改动量 | 影响 |
|---|------|------|--------|------|
| 1 | Mirror Memory主动注入 | GBase | consciousness.py +15行 | 每次思考自动关联记忆 |
| 2 | Causal Memory因果链 | KernelBot | episodic.py +15行 | 记录"为什么"而不只是"什么" |
| 3 | Behavioral DNA | KernelBot | identity.py +20行 | 可量化的人格维度 |
| 4 | Quality Gate第4步 | GBase | consciousness.py +15行 | 合题→自我批判→修订 |
| 5 | Consolidation周期 | KernelBot | episodic.py +40行 | 6h记忆合成 |
| 6 | RSI进化周期 | GBase | growth.py +30行 | 自主进化决策 |

总计: ~135行改动
