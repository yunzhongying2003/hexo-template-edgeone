---
title: MCP 2026-07-28 无状态协议大改全解析：握手、会话、SSE 全删了，AI Agent 生态的地基正在重塑
date: 2026-11-20 11:00:00
summary: "Complete breakdown of the MCP 2026-07-28 specification overhaul — the shift to a stateless request/response core, removal of the initialize handshake and Mcp-Session-Id, Multi Round-Trip Requests, OAuth 2.1 authorization hardening, and the new extensions framework, with migration guidance and verified ecosystem data."
tags: [MCP, Model Context Protocol, 无状态, stateless, MRTR, OAuth 2.1, A2A, AI Agent, 协议, 2026]
categories: AI 技术深度
---

## TL;DR

- **What this is**: A complete technical breakdown of the MCP `2026-07-28` specification, published as final on July 28, 2026 — the largest revision of the Model Context Protocol since launch.
- **This is for**: Engineers and architects running MCP servers in production who need to know what breaks, what to migrate before the twelve-month deprecation windows close, and how the new spec fits next to A2A in a multi-agent stack.
- **We chose**: We focus on the five changes that actually change your infrastructure (stateless core, MRTR, header routing, cacheable lists, OAuth 2.1 auth) plus the formal deprecation list, and we verify ecosystem numbers against the official SDK blog and the GitHub API on 2026-11-19 rather than repeating headline claims.

---

![MCP 2026-07-28 无状态改造全景](/images/mcp-stateless-2026-overview.png)

---

如果你过去一年在生产环境里跑过 MCP server，你一定被这几件事折磨过：客户端粘滞路由配置到半夜、`Mcp-Session-Id` 在负载均衡后面莫名丢失、水平扩容必须挂一个共享会话存储、每次扩容都怕某个请求落到没有上下文的实例上。

**这些烦恼，从 2026 年 7 月 28 日起，在协议层面被整体删掉了。**

本文完整拆解 MCP `2026-07-28` 规范——主维护者 David Soria Parra 和 Den Delimarsky 称其为"自协议发布以来最大的一次修订"。这不是营销话术：它删掉了会话、废除了初始化握手、弃用了三项核心功能、重写了授权模型，并正式确立了扩展框架。

内容全部来自 MCP 官方博客、Cloudflare / Microsoft / WorkOS 的一手技术文章，以及我对 GitHub API 的实测数据。

---

## 一、先交代一个反直觉的事实：这个协议有多大

在谈技术细节前，先建立量级感——因为这决定了"要不要迁移"这个问题的答案。

MCP 官方博客给出的数据（本文逐一标注来源）：

| 指标 | 数值 | 来源 |
|------|------|------|
| Tier 1 SDK 月下载量 | 接近 **5 亿** | [MCP Blog, 2026-07-28](https://blog.modelcontextprotocol.io/posts/2026-07-28) |
| TypeScript SDK 累计下载 | **突破 10 亿** | 同上 |
| Python SDK 累计下载 | **突破 10 亿** | 同上 |
| A2A 协议仓库 GitHub Stars | **26,597** | GitHub API，2026-11-19 实测 |

一个容易误传的点是 **MCP 规范仓库本身的星标数**。我用 GitHub API 实测（2026-11-19）：

```
modelcontextprotocol/modelcontextprotocol  →  9,726 ⭐   (last push 2026-11-19)
modelcontextprotocol/python-sdk            → 24,908 ⭐   (last push 2026-11-17)
a2aproject/A2A                             → 26,597 ⭐   (last push 2026-11-18)
```

规范仓库只有 9.7k star——因为开发者 star 的是 SDK，不是 spec 仓库。**用 star 数衡量协议影响力会得出完全错误的结论，用下载量才准确。** 这是本文想纠正的第一个常见误传。

---

## 二、发布时间线：10 周验证窗口意味着什么

| 日期 | 事件 |
|------|------|
| **2025-11-25** | MCP 一周年规范发布（旧版本） |
| **2026-05-21** | `2026-07-28` 发布候选版（RC）锁定 |
| **2026-07-28** | **正式版正式发布**，同日更新 TypeScript / Python / Go / C# 四套 Tier 1 SDK |

MCP 的版本号采用**日期戳**格式，标记的是"最后一次做向后不兼容改动的日期"。

**关键的 10 周间隔**（05/21 → 07/28）不是拖延，而是刻意留出的**验证窗口**：让 SDK 维护者和 server 实现方拿真实工作负载测试这些改动。官方明确说明：**RC 发布不等于旧版本关停**。仍在 `2025-11-25` 上运行的 server 和 client 继续可用，任何被弃用的功能都会在规范里保留至少 **12 个月**。

对跑生产环境的人，这句话翻译过来就是：**你有 12 个月来规划迁移，但要现在开始。**

---

## 三、五个真正改变基础设施的改动

### 改动 1：没有握手，也没有会话了

这是本次发布的头条改动，由 **SEP-2575** 和 **SEP-2567** 两个提案协同完成：

- **`initialize` / `initialized` 双向握手被彻底移除**（SEP-2575）。过去每次 MCP 连接都要先交换协议版本、能力声明和身份信息的两步握手，现在不存在了。
- **`Mcp-Session-Id` 请求头被移除**（SEP-2567）。这个头过去把一个客户端钉死在特定 server 实例上——正是它迫使你需要粘滞路由和共享会话存储。

现在每个请求都**自描述**：协议版本、客户端身份、客户端能力全部放在 `_meta` 里随请求携带。

官方给出的实际请求长这样（注意 `Mcp-Method` / `Mcp-Name` 头，见改动 3）：

```http
POST /mcp HTTP/1.1
MCP-Protocol-Version: 2026-07-28
Mcp-Method: tools/call
Mcp-Name: search
Content-Type: application/json

{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/call",
  "params": {
    "name": "search",
    "arguments": { "q": "otters" },
    "_meta": {
      "io.modelcontextprotocol/clientInfo": { "name": "my-app", "version": "1.0" }
    }
  }
}
```

**运维层面的直接后果**：任何请求现在可以落到**普通轮询负载均衡器**后面的任意 server 实例，不需要粘滞路由、不需要共享会话存储。Cloudflare 官方博客的表述更直接——MCP server 现在可以直接跑在一个 Worker 里，不需要任何有状态基础设施。

**如果客户端真的想预先了解 server 能力**，有一个新的 `server/discover` RPC，但它是**可选的**。

#### 无状态协议 ≠ 无状态应用

这是最容易被误解的一点。协议层去掉会话，**不代表你的应用必须无状态**。

官方推荐的做法是：如果你的 server 需要在多次调用之间保持状态，就让某个工具**铸造一个显式句柄**（比如 `basket_id`、`browser_id`），再让模型把这个句柄作为**普通参数**在后续调用里传回来。

WorkOS 指出这个模式反而**比隐藏的会话状态更强大**：模型能看到句柄、能推理它、能跨工具组合它、能在步骤之间交接它。状态从"传输层里的隐形包袱"变成了"模型能看见的一等公民"。

### 改动 2：MRTR 多轮请求，替代常开双向流

过去，server 想在调用中途向用户要东西（一次确认、一个缺失的参数），得依赖一直挂着的 SSE 双向流。这在不支持长连接的部署里是噩梦。

**Multi Round-Trip Requests（MRTR，SEP-2322）** 在无状态协议上实现了同一件事：

- Server 返回 `resultType: "input_required"`，并附上它需要用户回答的请求
- 客户端带着 `inputResponses` **重试原来的调用**

MRTR 取代了旧规范里 `elicitation/create`、`sampling/createMessage` 和 `roots/list` 这三个需要保持长连接才能发出的 server 端请求。

**真实落地案例**：Supabase MCP 一直有状态、跑在无状态架构上，所以过去很难支持 elicitation。CPO Tal Peretz 的说法是，MRTR 让他们的工具能在**动之前先和用户确认**——比如"创建新项目要花这么多钱，确认吗？"或"这个查询会删数据"。

### 改动 3：头路由，让网关直接干活

Streamable HTTP 请求**现在必须**携带 `Mcp-Method` 和 `Mcp-Name` 两个头（**SEP-2243**）。

好处很实际：你的网关、限流器、WAF 可以**直接按头路由和计量，不需要解析 JSON body**。配合改动 1，不同工具调用可以在流量到达 server 代码之前，就在网关层被不同授权策略拦截——这对"每个 agent 一套凭据"的零信任架构是刚需。

### 改动 4：列表结果可缓存，顺带稳住上游 prompt cache

`tools/list`、`prompts/list`、`resources/list`、`resources/read` 的响应现在都带 **`ttlMs`** 和 **`cacheScope`**（**SEP-2549**），并且有**确定性排序**。

两重收益：客户端可以缓存工具目录减少无谓的重取；更重要的是，**稳定的工具列表让上游 LLM 的 prompt cache 在重连时保持稳定**——工具清单不再每次重排导致缓存全失效。

### 改动 5：Tasks 从核心实验功能毕业成扩展

Tasks 在 `2025-11-25` 里是**实验性的核心功能**。生产使用暴露出足够多的设计问题，于是它被挪进 **`io.modelcontextprotocol/tasks` 扩展**（**SEP-2663**），并重新设计：

- 基于轮询的 `tasks/get` 和新增的 `tasks/update`
- 变更通知从旧的 HTTP GET 端点，迁移到单一的 `subscriptions/listen` 流，客户端按通知类型订阅
- **`tasks/list` 端点被移除**——因为在没有会话的前提下，它无法被安全地限定范围

**⚠️ 如果你在 `2025-11-25` 上构建过实验性 Tasks API，你必须迁移到新的生命周期。**

---

## 四、授权终于"成真"了：OAuth 2.1 全面对齐

MCP 主维护者承认，**授权是过去一年来实现者花集成时间最多的地方**。旧规范的授权姿态，用 WorkOS 的话说是"自带你的 token（bring your own token）"。

`2026-07-28` 做了这些硬化：

| 改动 | 提案 | 解决什么问题 |
|------|------|-------------|
| 授权服务器必须返回 `iss` 参数，客户端必须验证 | **SEP-2468**（RFC 9207） | 堵住"授权服务器混淆"（mix-up）漏洞 |
| 客户端在 DCR 时声明 `application_type` | **SEP-837** | 修好 CLI/桌面客户端 `localhost` 重定向被拒的问题 |
| 客户端凭据绑定到铸造它的发行方 | **SEP-2352** | 禁止跨授权服务器复用；资源迁移后必须重新注册 |
| **DCR 正式弃用，转向 CIMD** | — | 动态客户端注册让位于 Client ID Metadata Documents |
| 刷新令牌处理被正式化 | **SEP-2207** | 旧规范里刷新令牌行为未定义，各家实现各写各的 |
| 范围累积语义明确 | **SEP-2350** | step-up 授权期间的 scope 累积有章可循 |

还有两条更根本的对齐（来自 WorkOS 对规范的逐条核对）：

- **MCP server 现在正式是 OAuth 2.1 资源服务器**，**必须**实现 OAuth 2.0 Protected Resource Metadata（**RFC 9728**），让客户端能自动发现正确的授权服务器。
- **MCP 客户端必须实现 Resource Indicators（RFC 8707）**，显式指定某个 token 是给哪个 MCP server 的。这一条直接打在"**混淆代理人（confused deputy）**"问题上——给 Server A 铸造的 token 无法重放攻击 Server B，而且在协议层强制，而不是靠应用层检查。

**对"一个客户端访问很多个 MCP server"这个 MCP 鼓励的部署模式，这些改动堵住了一整类混淆攻击。**

WorkOS 把前后差异总结得很精辟：授权从"如果你把所有东西自己接对就能工作"，变成了"照这些 RFC 来就能工作"。

---

## 五、扩展框架：协议怎么演进的正式答案

`2026-07-28` 引入了**正式的扩展框架**：每个扩展拿到反向 DNS 标识符、独立仓库、委托维护者，以及**独立于主规范演进自己的版本**。客户端和 server 通过 capabilities 里的 `extensions` 映射来协商扩展支持。

两个扩展随本次发布上线：

1. **MCP Apps** — 让 server 直接在客户端里渲染交互式 HTML UI。渲染出的 UI 通过和其他地方一样的 JSON-RPC 协议回传，意味着**每个 UI 触发的动作都走和直接工具调用相同的审计与同意路径**。FastMCP 创始人 Paul D'Ambra 把这称作"可能把 MCP 从开发者集成层变成面向用户生态"的原语。
2. **Tasks** — 见上文改动 5。

---

## 六、弃用清单：三项核心功能 + 旧传输

**SEP-2577** 弃用了三项核心功能（SEP-2577）：

- **Roots** — 被 Resource URIs（普通 URL）取代
- **Sampling** — 从核心规范移除，可能以后作为扩展回归
- **Logging** — 从核心规范移除

**旧的 HTTP+SSE 传输也被正式弃用。**

它们都还能用，并且会**继续工作至少 12 个月**——但**新实现不应该再采用它们**。

---

## 七、与 A2A 的关系：一个管工具，一个管智能体

MCP 常被人拿来和 Google 主导、已捐给 Linux 基金会的 **A2A（Agent2Agent）** 对比。实测数据（GitHub API，2026-11-19）：

| 项目 | Stars | 最近推送 | 定位 |
|------|-------|----------|------|
| `a2aproject/A2A` | **26,597** | 2026-11-18 | 智能体 ↔ 智能体 |
| `modelcontextprotocol/modelcontextprotocol` | 9,726 | 2026-11-19 | 应用 ↔ 工具/数据 |
| `modelcontextprotocol/python-sdk` | 24,908 | 2026-11-17 | MCP Python 实现 |

**分工很清楚，不冲突**：

- **MCP**：把你的应用连到**工具和数据**。这次改动的无状态核心，正是为了让 MCP server 能扛住大规模并发。
- **A2A**：让**不透明的智能体应用之间互相通信**。它的发现机制是 Agent Card（当前规范路径为 `/.well-known/agent-card.json`，v0.2.x 旧文档的 `agent.json` 已改名，抄旧教程会导致客户端 404）。

一个务实的提醒：**A2A 目前没有协议层的注册中心或自动发现**——A2A 项目自己的 GitHub 上，Agent Registry 提案（issue #741）和 Agent Card 身份验证（issue #1672）**都是开放状态**。也就是说，发现与身份这件事在 A2A 侧还没解决。MCP 这次在授权和发现上的硬化（RFC 9728 自动发现授权服务器、`server/discover`），反而是**更成熟的那一边**。

---

## 八、迁移实操清单

如果你在生产环境跑 MCP server，WorkOS 和官方给出的建议动作：

1. **在 CI 里测试多实例部署**。一旦移除会话依赖，把多个 server 实例挂在轮询负载均衡器后面跑测试套件。**任何失败的测试，都意味着你漏了一个隐藏的会话依赖。**
2. **检查 elicitation / sampling / logging 的依赖**。这三条要么走 MRTR，要么被弃用，代码路径要改。
3. **重构授权代码到 OAuth 2.1 语义**：实现 RFC 9728 的 Protected Resource Metadata、RFC 8707 的 Resource Indicators、RFC 9207 的 `iss` 验证；把 DCR 客户端注册迁移到 CIMD。
4. **客户端加上 `ttlMs` / `cacheScope` 缓存逻辑**，同时观察上游 prompt cache 命中率的变化。
5. **如果用过 `2025-11-25` 的实验性 Tasks API，迁移到 `tasks/get` / `tasks/update` 生命周期**，注意 `tasks/list` 已被移除。

升级顺序建议：先看 SDK——**TypeScript、Python、Go、C# 四套 Tier 1 SDK 已全部支持 `2026-07-28`**，各自带详细的破坏性变更迁移说明。

---

### ❓ 常见问题（FAQ）

**Q: MCP 2026-07-28 规范正式发布了吗？旧版本还能用吗？**
已经正式发布。发布候选版（RC）在 2026 年 5 月 21 日锁定，经过约 10 周的验证窗口后，正式版于 2026 年 7 月 28 日发布，取代 `2025-11-25` 成为当前版本。但**发布不等于关停**：仍在 `2025-11-25` 上运行的 server 和 client 继续工作，任何被弃用的功能都会在规范里保留至少 12 个月。

**Q: "MCP 现在无状态了"是什么意思？我的应用也得改成无状态吗？**
不是。无状态指的是**协议层**——握手和 `Mcp-Session-Id` 会话都删了，任意请求都能落到任意实例。应用层**依然可以有状态**：推荐做法是让工具铸造一个显式句柄（如 `basket_id`、`browser_id`），再让模型把它作为普通参数传回来。官方认为这比藏在传输层里的隐式会话状态更强大，因为模型能看见并推理这个句柄。

**Q: SSE 传输被弃用会影响我什么？**
旧的 HTTP+SSE 传输被正式弃用，但保留一年过渡期。真正受影响的是依赖 server 端常开双向流的场景——elicitation、sampling、roots/list 这三类请求现在改走 MRTR（多轮请求），不再需要保持长连接。如果你之前是靠 SSE 在调用中途向用户要确认，现在应该改成 `resultType: "input_required"` 的模式。

**Q: Roots、Sampling、Logging 这三个被弃用的功能怎么办？**
根据 SEP-2577，它们仍然工作且会至少保留 12 个月，但**新实现不应该再采用**。其中 Roots 被 Resource URIs（普通 URL）取代；Sampling 从核心规范移除，可能以后作为扩展回归；Logging 也移出核心。

**Q: MCP 规范仓库的 GitHub star 数是多少？为什么网上数字对不上？**
我用 GitHub API 实测（2026-11-19）：`modelcontextprotocol/modelcontextprotocol` 是 **9,726** star，而 `python-sdk` 是 **24,908**，`a2aproject/A2A` 是 **26,597**。用 star 数衡量协议影响力会严重失真——开发者 star 的是 SDK 而不是 spec 仓库。衡量协议规模的准确指标是**下载量**：Tier 1 SDK 月下载近 5 亿，TypeScript 和 Python SDK 累计都突破了 10 亿。

---

### 🔗 相关文章

- [MCP 协议完全指南 2026](/2026/6/30/mcp-protocol-guide-2026/) — 从协议定位到 Server 类型、传输机制与工具注册的全景基础
- [MCP Servers Essentials 2026](/2026/8/28/mcp-servers-essentials-2026/) — 精选 MCP Server 清单与场景选型
- [2026 AI Agent 编排框架深度对比](/2026/9/25/2026-ai-agent-frameworks-deep-comparison/) — LangGraph、CrewAI、OpenAI Agents SDK 等框架选型
- [Web 搜索护栏与 AI Agent 2026](/2026/8/9/web-search-guardrails-agent-2026/) — Agent 外部工具调用的安全边界设计

---

**数据来源**：MCP 官方博客《The 2026-07-28 Specification》、Cloudflare Blog《The next generation of MCP》、Microsoft Community Hub、WorkOS《The biggest MCP spec update ships July 28》、GitHub API（2026-11-19 实测）。所有 SEP 提案编号均引自官方博客原文。