#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Embedding 模型 2026 全景对比 - 选型决策架构图"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

font_bold = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
font_reg = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')

fig, ax = plt.subplots(figsize=(16, 9))
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.axis('off')
fig.patch.set_facecolor('#0d1117')
ax.set_facecolor('#0d1117')

# 配色
C_BG = '#0d1117'
C_TITLE = '#e6edf3'
C_SUB = '#8b949e'
C_CARD = '#161b22'
C_BORDER = '#30363d'
C_BLUE = '#58a6ff'
C_PURPLE = '#bc8cff'
C_GREEN = '#3fb950'
C_ORANGE = '#d29922'
C_RED = '#f85149'
C_TEAL = '#39c5cf'
C_WHITE = '#ffffff'

# 标题
ax.text(0.4, 8.55, '2026 Embedding 模型全景与选型决策', fontproperties=font_bold,
        fontsize=26, color=C_TITLE, va='top')
ax.text(0.4, 8.05, '从 MTEB/RTEB 榜单到 RAG 生产选型的完整路径 · 数据截至 2026-10-27',
        fontproperties=font_reg, fontsize=12, color=C_SUB, va='top')

# 辅助函数：画卡片
def card(x, y, w, h, title, lines, facecolor=C_CARD, edgecolor=C_BORDER,
         title_color=C_BLUE, title_size=15, body_size=11, line_gap=0.34):
    box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08,rounding_size=0.12",
                         facecolor=facecolor, edgecolor=edgecolor, linewidth=1.4)
    ax.add_patch(box)
    ty = y + h - 0.32
    ax.text(x + 0.25, ty, title, fontproperties=font_bold, fontsize=title_size,
            color=title_color, va='top')
    ty -= 0.52
    for ln in lines:
        ax.text(x + 0.25, ty, ln, fontproperties=font_reg, fontsize=body_size,
                color=C_WHITE if not ln.startswith('~') else C_SUB, va='top')
        ty -= line_gap

# 第一层：开源 vs API
card(0.4, 5.6, 7.2, 2.15, '方案 A · 开源权重（自托管）',
     ['Qwen3-Embedding-8B · Apache 2.0 · MTEB En #5 / Multi #4',
      'harrier-oss-v1-27b · MIT · MTEB Multi #1',
      'Nemotron-3-Embed-8B · OpenMDW-1.1 · RTEB #2',
      'BGE-M3 · MIT · 密集+稀疏+多向量 三合一',
      'voyage-4-nano · Apache 2.0 · 与 Voyage 4 同空间'],
     title_color=C_GREEN, title_size=15)
card(8.4, 5.6, 7.2, 2.15, '方案 B · 托管 API',
     ['voyage-4-large · $0.12/M · RTEB #6（1024维）/#1（2048维）',
      'gemini-embedding-2 · $0.20/M · 全模态 5 合一',
      'Cohere Embed 5 Pro/Fast · 128K 输入 · 图文融合',
      'OpenAI text-embedding-3-large · $0.13/M · 最成熟',
      'text-embedding-3-small · $0.02/M · 最便宜基线'],
     title_color=C_PURPLE, title_size=15)

# 第二层：选型决策轴
card(0.4, 3.35, 7.2, 1.9, '按约束先过滤（硬约束）',
     ['① 许可证：能否商用？（Apache/MIT > 自定义）',
      '② 数据能否出内网？（决定自托管 vs API）',
      '③ 语言覆盖：跨语种检索需 Multi 榜',
      '④ 模态：图片/PDF/音频 → 需多模态模型'],
     title_color=C_ORANGE, title_size=15)
card(8.4, 3.35, 7.2, 1.9, '再按场景选型（推荐组合）',
     ['通用 RAG：Qwen3-Embedding-4B + voyage-4',
      '领域检索（合同/病历）：Nemotron-3 + Octen',
      '长文档/扫描件：Cohere Embed 5 或 Nemotron 3.5',
      '多语言/代码：harrier-oss 或 Qwen3 + 重排器'],
     title_color=C_TEAL, title_size=15)

# 底部：关键决策提示
card(0.4, 0.55, 15.2, 2.4, '关键决策点（2026 年最新共识）',
     ['• 领榜单 ≠ 正确选择：训练集重叠 48%、无完整 MTEB 分、任务加权混合 → 用 retrieval 列或 RTEB 而非总分',
      '• 维度压缩省钱：3072→256 维 = 12 倍存储减少，Voyage MM-3.5/Jina v4 损失 <1%，Gemini 只损失 0.6%',
      '• 长上下文 ≠ 不分块：32K 窗口整篇向量在 needle 任务 recall 仅 30%，512-token 分块达 56%',
      '• 混合检索是生产默认：向量找意图 + 关键词找 ID/型号，BGE-M3 单模型双输出',
      '• 换模型 = 全量重嵌入：仅 Voyage 4 族 / Cohere 5 / Nemotron 3.5 同族可混用，其余必须重索引'],
     title_color=C_BLUE, title_size=15, body_size=11.5, line_gap=0.38)

plt.tight_layout()
plt.savefig('/root/hexo-template-edgeone/source/images/embedding-models-overview-2026.png',
            dpi=110, bbox_inches='tight', facecolor=C_BG)
print('saved')
