# -*- coding: utf-8 -*-
"""MCP 2026-07-28 无状态改造全景图"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FB = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
FR = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')

fig, ax = plt.subplots(figsize=(16, 9))
ax.set_xlim(0, 16); ax.set_ylim(0, 9)
ax.axis('off')
ax.add_patch(plt.Rectangle((0, 0), 16, 9, color='#0d1117', zorder=0))

# Title
ax.text(8, 8.55, 'MCP 2026-07-28 无状态改造全景', fontproperties=FB, fontsize=26,
        color='#ffffff', ha='center', va='center')
ax.text(8, 8.05, '有状态会话协议  →  无状态请求/响应协议', fontproperties=FR, fontsize=14,
        color='#8b949e', ha='center', va='center')

# ---- Left: old protocol ----
LX, LY, LW, LH = 0.7, 3.35, 5.6, 4.2
ax.add_patch(FancyBboxPatch((LX, LY), LW, LH, boxstyle="round,pad=0.06",
             fc='#1f2a37', ec='#f0883e', lw=2, zorder=2))
ax.text(LX + LW/2, LY + LH*0.86, '2025-11-25 旧协议', fontproperties=FB,
        fontsize=17, color='#f0883e', ha='center', va='center', zorder=3)
old_items = [
    'initialize / initialized 握手',
    'Mcp-Session-Id 会话头',
    '双向常开 SSE 流',
    '粘滞路由 + 共享会话存储',
    'Roots / Sampling / Logging 核心功能',
]
y = LY + LH*0.70
for t in old_items:
    ax.text(LX + 0.35, y, '×  ' + t, fontproperties=FR, fontsize=13,
            color='#e6edf3', ha='left', va='center', zorder=3)
    y -= 0.62

# ---- Right: new protocol ----
RX, RY, RW, RH = 9.7, 3.35, 5.6, 4.2
ax.add_patch(FancyBboxPatch((RX, RY), RW, RH, boxstyle="round,pad=0.06",
             fc='#16231c', ec='#3fb950', lw=2, zorder=2))
ax.text(RX + RW/2, RY + RH*0.86, '2026-07-28 新协议', fontproperties=FB,
        fontsize=17, color='#3fb950', ha='center', va='center', zorder=3)
new_items = [
    '每个请求自带 _meta 自描述',
    'Mcp-Method / Mcp-Name 头路由',
    'MRTR 多轮请求替代常开流',
    '普通轮询负载均衡，无需共享存储',
    '扩展框架 + Tasks 异步任务',
]
y = RY + RH*0.70
for t in new_items:
    ax.text(RX + 0.35, y, '✓  ' + t, fontproperties=FR, fontsize=13,
            color='#e6edf3', ha='left', va='center', zorder=3)
    y -= 0.62

# ---- Middle arrow ----
ax.add_patch(FancyArrowPatch((6.5, 5.45), (9.55, 5.45), arrowstyle='-|>',
             mutation_scale=30, color='#58a6ff', lw=3, zorder=2))
ax.text(8.02, 6.05, '10 周验证窗口', fontproperties=FR, fontsize=12,
        color='#58a6ff', ha='center', va='center', zorder=3)
ax.text(8.02, 4.85, 'RC 锁定 05/21 → 正式发布 07/28', fontproperties=FR,
        fontsize=11, color='#8b949e', ha='center', va='center', zorder=3)

# ---- Bottom highlight strip ----
bx, by, bw, bh = 0.7, 1.05, 14.6, 1.95
ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0.06",
             fc='#161b22', ec='#388bfd', lw=1.6, zorder=2))
ax.text(bx + bw/2, by + bh*0.80, '生态体量（官方 SDK 数据）', fontproperties=FB,
        fontsize=15, color='#58a6ff', ha='center', va='center', zorder=3)
stats = [('近 5 亿', 'Tier 1 SDK 月下载量', 1.9),
         ('破 10 亿', 'TS / Python SDK 累计下载', 5.7),
         ('26,597', 'A2A 协议仓库 Stars 数', 9.5),
         ('12 个月', '弃用功能最低保留期', 13.0)]
for val, lab, cx in stats:
    ax.text(cx, by + bh*0.46, val, fontproperties=FB, fontsize=17,
            color='#ffffff', ha='center', va='center', zorder=3)
    ax.text(cx, by + bh*0.18, lab, fontproperties=FR, fontsize=11,
            color='#8b949e', ha='center', va='center', zorder=3)

# separator ticks between stats
for tx in (3.8, 7.6, 11.2):
    ax.plot([tx, tx], [by + 0.28, by + bh - 0.35], color='#30363d', lw=1, zorder=3)

plt.tight_layout(pad=0.4)
plt.savefig('source/images/mcp-stateless-2026-overview.png', dpi=150,
            facecolor='#0d1117', bbox_inches='tight')
print('saved')