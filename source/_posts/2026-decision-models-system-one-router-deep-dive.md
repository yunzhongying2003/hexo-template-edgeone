---
title: 决策模型 2026 全景：Nemotron 3.5 Decision 与「双认知」Agent 路由架构
date: 2026-12-18 11:10:00
summary: "Deep dive into decision models for AI agents in 2026 — NVIDIA Nemotron 3.5 Decision 8B vs Elephant 9B vs Jev 1.14 vs Decider Flash, System One/System Two dual-cognition agent routing, benchmarks, deployment."
tags: [AI智能体, 决策模型, Nemotron, Agent路由, System One, 开源模型]
categories: AI 技术深度分析
---

## TL;DR

- **What this is**: A deep dive into the brand-new **decision model** category — LLMs that score a fixed set of options instead of writing text — and how it powers the "System One / System Two" dual-cognition agent architecture in 2026.
- **This is for**: Engineers building agentic systems who want to cut agent latency and token cost, and anyone evaluating NVIDIA Nemotron 3.5 Decision vs Elephant 9B vs Jev 1.14 vs Decider Flash.
- **We chose**: To anchor the analysis on **NVIDIA Nemotron 3.5 Decision (8.49B, released 2026-12-15)** — the newest open-weight decision model, tied for #1 on Artificial Analysis Decision Index among open models under 10B — and place it in the wider competitive landscape with real benchmark numbers and deployment commands.

![双认知 Agent 路由架构](/images/decision-model-architecture.png)

> 上图：决策模型驱动的「双认知」Agent 架构。System One 快决策层（毫秒级）承担意图分类、工具选定、策略闸门；只有最难 5–10% 的问题升级到 System Two 深推理层（前沿模型或人工）。

---

## 1. 为什么 2026 年需要「决策模型」？

一个典型的企业级 Agent 工作流（IT 工单、DevOps 分诊、客服自动路由）单次跑完要调用模型 **20 次**。其中 **14 到 16 次根本不需要"生成"**——它们是边界明确的判定：

- 这封邮件是账单纠纷、安全事件、还是密码重置？
- 下一步该调 12 个 MCP 工具里的哪一个？
- 这条 SQL / 退款请求违反合规策略吗？
- 我们有足够把握自主执行，还是升级到资深模型 / 人工？

当你把千亿参数推理模型直接接到这 15 个路由检查点上，模型会为一个个"是/否"开关消耗 **500–2000 个隐藏思维链 token**，单次决策多等 **5–15 秒**，API 账单乘 10 倍。这就是 **"过度思考"（overthinking）** 问题——Agent 架构里最隐蔽、最普遍的隐性成本。

**决策模型**（Decision Model）是 2026 年下半年崛起的一个新模型类别，专门解决这个问题：它**不生成文字**，而是读取"证据 + 问题 + 候选选项"，**一次前向传播**返回每个选项的**概率 / 分数**（JSON 数字）。没有叙述、没有解释、没有理由字段——输出就是软件能直接执行的数字。

> 这个类别的引爆点：2026-10-08 Microsoft 发布 Decision-1（基于 Qwen3.5-9B 后训练），2026-11 TypeSafe AI 发布 Jev，2026-12-01 NVIDIA 在 GTC Washington 宣布 Nemotron 3.5 Decision，2026-12-15/16 开放权重。

---

## 2. NVIDIA Nemotron 3.5 Decision 深度解析

### 2.1 核心规格（来自模型卡）

| 属性 | 值 |
|------|-----|
| **总参数** | 8.49B（dense） |
| **架构** | Ministral 3 dense Transformer + 双向注意力 |
| **最大输入** | 131,072 token（128K）/ 单次读取 |
| **输入 / 输出** | 文本或 JSON 请求 / JSON 决策、概率、分数 |
| **推理** | 每次读取一次前向传播；默认每问题独立读取 |
| **问题类型** | 单选、是/否、有序量表评分（rubric） |
| **选项上限** | 每问题最多 256 选项，每请求最多 512 问题 |
| **训练数据** | 1900 万+ 决策行 |
| **部署** | NVIDIA Ampere 及以上 GPU（BF16 约 17GB；NVFP4 约 7.09GB，需 Blackwell） |
| **许可** | OpenMDW License Agreement 1.1（商用允许） |
| **发布** | 2026-12-15（BF16） |

### 2.2 两种读取模式（关键设计决策）

模型卡明确给出两种注意力布局，**必须在你自己的负载上测试再选**：

| 模式 | 机制 | 何时用 |
|------|------|--------|
| **Accuracy mode（默认）** | 每个问题重新读取证据，证据与问题相互注意 | 精度优先；每问题独立成本 |
| **Throughput mode（快）** | 状态只编码一次，所有问题共享；状态看不到问题 | 多问题、性能优先；精度可能下降 |

> 两个榜单（Artificial Analysis / Hugging Face）测的都是 **NVFP4 + throughput mode**，模型卡没有给默认 accurate mode 的指数分数。**别把榜单数字直接当 accurate mode 的预期。**

### 2.3 榜单表现

**Artificial Analysis Decision Index v2.1 = 66**（NVFP4，throughput，DeepInfra 端点），**与 Elephant 9B 和 Jev 1.14 并列**，超过 Perplexity Decider Flash v1.3（64）。六项子测试：

| 子测试 | 分数 | 准确率/通过率 | 备注 |
|--------|------|--------------|------|
| AA-Paperclip | 58 | 40% all-pass | 1500 文档决策 |
| EvalSafe-O*NET-AA | 83 | 76% | 职场判断 |
| When2Call | **95** | 95% | 工具调用（最强项） |
| AA-Omniscience-Decision | 57 | 11% | 幻觉 95% 非幻觉率 |
| HLE-MultiChoice | **48** | **0%** | 最弱项 |
| AA-Symmetry | 75 | 48% | 决策不变性 |

**⚠️ 诚实提醒：HLE-MultiChoice 0% 准确率** —— 在高端推理题上，8B 决策模型的"选项打分"会系统性选错。这印证了架构原则：**决策模型处理"边界明确、重复、大量"的判定，不处理"需要真正推理"的难题。** NVIDIA 在模型卡里也是这么定位的（"larger models handle only the steps that need them"）。

Hugging Face Decision Index 0.4.1 给 Nemotron 的 Full 分是 **56.53**，低于 Jev 1.14 的 60.24 和 Elephant 9B 的 62.65——**不同榜单口径差异巨大**，选型时别只看一个榜。

### 2.4 延迟

- NVIDIA 官方引述：**单次决策中位约 18 ms**（1× RTX PRO 6000），称是该卡上 5B–10B 模型最快结果。
- Artificial Analysis 在 DeepInfra 托管端点实测：**98 ms / 任务**（NVFP4 throughput），低于全部决策模型中位 **206 ms**。

> ⚠️ 两个数字不可直接比较：一个是你自己的 Blackwell 工作站的本地延迟，一个是跨网络托管端点的端到端延迟。要测自己硬件上的真实延迟。

### 2.5 后训练：NeMo LoRA

NVIDIA 用开放 NeMo AutoModel Decision 配方微调，**LoRA 峰值约 18 GiB / 1 GPU**。公开案例：Docusign 文档分类 F1 从约 66% 提到 **82%**（短 LoRA 运行）。

> **这就是决策模型 vs 通用模型的核心差异**：企业路由策略非常特化（医院的"P1 Sev-0 升级"和物流车队的完全不同），决策模型把机构路由策略**直接蒸馏进 8B 权重**，而不是每请求塞 15 页脆弱的系统提示词。

### 2.6 部署命令（来自模型卡，已验证语法）

```bash
# vLLM（NVFP4 需 Blackwell）
docker run --rm --gpus all --shm-size=1g -p 127.0.0.1:8000:8000 \
  vllm/vllm-openai:nemotron-3.5-decision-8b \
  nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4 \
  --host 0.0.0.0 --port 8000 \
  --max-model-len 32768 --max-num-batched-tokens 32768
```

- 运行栈：**vLLM、SGLang、llama.cpp、NVIDIA NIM** 全支持。
- 托管：DeepInfra **$0.042 / 1M 输入 token**（输出 token 免费）；NVIDIA API 目录有免费端点。
- 微调从 BF16 权重开始（NVFP4 是压缩版）。

---

## 3. 2026 决策模型四强横评

![决策模型四强横评](/images/decision-model-comparison.png)

> 上图：2026 决策模型四强对比（数据截至 2026-12-16）。左：AA 决策指数 v2.1；右：单任务延迟（ms）。Nemotron 3.5 Decision、Elephant 9B、Jev 1.14 指数同为 66，Decider Flash v1.3 为 64。

| 指标 | Nemotron 3.5 Decision | Elephant 9B | Decider Flash v1.3 | Jev 1.14 |
|------|----------------------|-------------|-------------------|----------|
| **开发商** | NVIDIA | Base Labs (Baseten) | Perplexity | TypeSafe AI |
| **规模** | 8.49B | 9B | 4B 级（Qwen3.5-4B base） | 未公开 |
| **上下文** | 131,072/read | 16,384 | 32,768 | 64K/请求 · 32K/问题 |
| **输入** | 文本, JSON | 文本, 图像 | 文本, 图像 | 文本, 图像 |
| **许可** | OpenMDW 1.1 | MIT + Apache 2.0 | Apache 2.0 | 专有 |
| **权重内存** | ~7.09GB NVFP4 / ~17GB BF16 | 未公开（1 GPU） | ~8.5GiB BF16 | 未公开 |
| **AA 决策指数 v2.1** | **66** | **66** | 64 | **66** |
| **AA 单任务延迟** | 98 ms | **70 ms** | 未公开 | 92 ms |
| **HF 决策指数 Full** | 56.53 (0.4.1) | 62.65 (0.4) | 未公开 | 60.24 (0.4.1) |
| **价格 / 1M 输入 token** | $0.042 (DeepInfra) | $0.035 (Baseten) | $0.01 | $0.042 |

**选型要点**：

- **要自托管 + 可微调 + 开源权重** → **Nemotron 3.5 Decision**（NeMo 后训练、NIM、NeMo Guardrails、Nemotron 4 舰队无缝对接）。
- **要最快延迟** → **Elephant 9B**（70 ms，多模态输入，MIT/Apache 双许可）。
- **要最便宜** → **Decider Flash v1.3**（$0.01/1M，4B 级，Perplexity 生态）。
- **要托管 + BAML 类型化 schema** → **Jev**（~92 ms，专有 API）。
- **要 Azure/Foundry 托管** → **Microsoft Decision-1**（Qwen3.5-9B 后训练，$0.042/1M，85ms p50，但仅托管无权重，32K 上下文，纯文本）。

> **Microsoft Decision-1** 是 2026-10-08 在 Foundry 发布的，微软宣称 36 基准 83.5% 准确率 / 85ms p50，但**基准是微软自报、未独立复现**；且它基于 Qwen3.5-9B 后训练、权重不公开。把它当"托管决策 API"而非"开源可微调"用。

---

## 4. 三件事，一个答案：决策模型如何融入现有 Agent 栈

决策模型不是要替代你的 Agent 框架（LangGraph / CrewAI / Hermes Agent），而是给 Agent 图加一个**快反射层**。2027 年赢家架构是三明治：

1. **System One 反射 & 策略层**：8B 决策模型（Nemotron 3.5 Decision / vLLM d3）吸收 **80%** 的分诊、工具选择、护栏检查——机器速度执行。
2. **高吞吐开放执行层**：编码/企业 Agent 跑在吞吐优化开放权重上——Amazon Ergo（1.1T/55B MoE，400–2200 OTPS，$0.03/M cached）、Nemotron 4 Super（2027 初，5× 吞吐）。
3. **深度升级层**：只有最难 5–10% 的模糊、多日问题升级到前沿推理模型或人工复核。

**落地前必做**：

- **用自己的例子测**，别信榜单。榜单测的是 generic 决策，企业路由极度特化。
- **设置置信度阈值**：如选项概率 < 0.7 → 升级到前沿模型/人工。决策模型给你的是概率，用阈值做"升级触发器"是它的核心用法。
- **测两种读取模式**：accurate vs throughput 的精度/延迟权衡在你自己负载上不一样。
- **路由前先校准**：Docusign 案例显示短 LoRA 就能把 F1 从 66% 提到 82%，花几小时微调胜过换模型。

---

## 5. 关键数据速查

| 数据点 | 值 | 来源 |
|--------|-----|------|
| Nemotron 3.5 Decision 参数 | 8.49B | HF 模型卡 |
| AA 决策指数 v2.1 | 66（并列第一 <10B 开放） | Artificial Analysis |
| AA 单任务延迟 | 98 ms（DeepInfra 托管） | AA |
| NVIDIA 官方中位延迟 | ~18 ms（RTX PRO 6000） | NVIDIA 博客 |
| 全决策模型中位延迟 | 206 ms | AA |
| When2Call（工具调用） | 95 | HF 模型卡 |
| HLE-MultiChoice | 48（0% 准确率） | HF 模型卡 |
| BF16 权重内存 | ~17 GB | HF 模型卡 |
| NVFP4 权重内存 | ~7.09 GB（需 Blackwell） | HF 模型卡 |
| 训练数据 | 1900 万+ 决策行 | HF 模型卡 |
| DeepInfra 价格 | $0.042 / 1M 输入 token | DeepInfra |
| Docusign 后训练 F1 提升 | 66% → 82% | NVIDIA 博客 |

---

### ❓ 常见问题（FAQ）

**Q: 什么是"决策模型"，和普通 LLM 有什么区别？**
决策模型不生成文字。它读取"证据 + 问题 + 候选选项"，一次前向传播返回每个选项的校准概率/分数（JSON 数字）。普通 LLM 为"是/否"开关消耗 500–2000 个隐藏推理 token 并输出文本；决策模型输出软件可立即执行的数字。

**Q: Nemotron 3.5 Decision 能替代 GPT-6 / Claude 5 这样的前沿模型吗？**
不能，也不该。它 8B，HLE-MultiChoice 0% 准确率——处理"边界明确、重复、大量"的判定（分类、工具选择、策略闸门），不处理需要真正推理的难题。正确用法：它做 80% 的常规决策，最难 5–10% 升级到前沿模型或人工。

**Q: 决策模型榜单分数可信吗？**
两个主流榜（AA / HF）测的都是 NVFP4 + throughput mode，且口径差异巨大：Nemotron 在 AA 得 66 并列第一，在 HF Decision Index 得 56.53 落后 Jev。**两个榜都是第三方独立评测但方法不同，不能混用；且都没有测默认 accurate mode。** 选型要在自己负载上测。

**Q: 我该选哪个决策模型？**
要自托管+可微调选 Nemotron 3.5 Decision；要最快延迟选 Elephant 9B（70ms）；要最便宜选 Decider Flash（$0.01/1M）；要托管 API + BAML schema 选 Jev；要 Azure 托管选 Microsoft Decision-1。

**Q: 部署 Nemotron 3.5 Decision 需要什么硬件？**
NVIDIA Ampere 及以上 GPU。BF16 权重约 17GB（Ampere+）；NVFP4 约 7.09GB 但需要 Blackwell（RTX 50 系 / DGX Spark / RTX PRO 6000）。vLLM、SGLang、llama.cpp、NIM 都支持。

**Q: 决策模型能微调吗？**
能。Nemotron 从 BF16 权重开始，用开放 NeMo AutoModel Decision 配方，LoRA 峰值约 18GiB/1GPU。Docusign 短 LoRA 把文档分类 F1 从 66% 提到 82%。这是决策模型的核心价值：把机构路由策略蒸馏进权重，而非塞进系统提示词。

### 🔗 相关文章

- [2026 AI Agent 编排框架深度对比：LangGraph · CrewAI · OpenAI Agents SDK · AutoGen · Hermes Agent 到底选哪个](/2026/09/25/2026-ai-agent-frameworks-deep-comparison/)
- [MCP 协议实战：从零构建 AI 的"USB-C"接口](/2026/06/30/mcp-protocol-guide-2026/)
- [2026 年 AI 编程必装 MCP 服务器精选 12 款](/2026/08/28/mcp-servers-essentials-2026/)
- [Hermes Agent 扩展机制全景：Skill · Plugin · MCP · Agent Plugins v1.0.0 标准（2026）](/2026/10/23/hermes-agent-extension-mechanisms-2026/)
