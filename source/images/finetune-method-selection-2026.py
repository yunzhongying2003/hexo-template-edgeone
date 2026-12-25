#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2026 LLM 微调方法全景 — 按训练信号选型矩阵
铁律: 含中文必须 Matplotlib; Noto Sans CJK Bold; 色块内三层文字; 白字; 无箭头避免重叠
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyBboxPatch

FONT_BOLD = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
FONT_REG  = FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')

BG = '#0d1117'
fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.axis('off')

# ---- 标题区 ----
ax.text(8, 8.45, '2026 LLM 微调方法全景：按训练信号选型',
        fontproperties=FONT_BOLD, fontsize=27, color='white',
        ha='center', va='center')
ax.text(8, 7.95, 'LoRA · QLoRA · DPO · GRPO · Distillation  |  2026-12',
        fontproperties=FONT_REG, fontsize=13, color='#8b949e',
        ha='center', va='center')

# ---- 2x2 色块矩阵 ----
# (x0, y_top, w, h, 标题, 副标题, 描述, 颜色)
blocks = [
    (0.8,  7.35, 6.95, 2.55, 'LoRA / QLoRA SFT', '训练信号：输入输出示例',
     '风格/格式/领域适配 · 1x24~80GB 单卡', '#1f6feb'),
    (8.25, 7.35, 6.95, 2.55, 'DPO / IPO / KTO', '训练信号：偏好对 chosen/rejected',
     '对齐人类偏好 · 无需奖励模型 · 替代 RLHF', '#8957e5'),
    (0.8,  4.15, 6.95, 2.55, 'GRPO / RLVR', '训练信号：可验证奖励',
     '数学/代码/工具调用 · DeepSeek-R1 路线', '#d29922'),
    (8.25, 4.15, 6.95, 2.55, 'Distillation', '训练信号：教师模型输出',
     '小模型复刻大模型 · R1 蒸馏 1.5B~70B 六档', '#238636'),
]

for x0, y_top, w, h, title, sub, desc, color in blocks:
    # 色块
    box = FancyBboxPatch((x0, y_top - h), w, h,
                         boxstyle="round,pad=0.02,rounding_size=0.15",
                         linewidth=0, facecolor=color, alpha=0.92)
    ax.add_patch(box)
    # 三层文字: 标题 y_bot+h*0.72 / 副标 y_bot+h*0.55 / 描述 y_bot+h*0.25
    y_bot = y_top - h
    ax.text(x0 + w/2, y_bot + h*0.72, title,
            fontproperties=FONT_BOLD, fontsize=19, color='white',
            ha='center', va='center')
    ax.text(x0 + w/2, y_bot + h*0.55, sub,
            fontproperties=FONT_BOLD, fontsize=12.5, color='white',
            ha='center', va='center', alpha=0.95)
    ax.text(x0 + w/2, y_bot + h*0.25, desc,
            fontproperties=FONT_REG, fontsize=11.5, color='white',
            ha='center', va='center', alpha=0.92)

# ---- 底部脚注 ----
ax.text(8, 0.55, '默认起点：QLoRA + unsloth 单卡 H100 ｜ 评估优先：loss 下降 ≠ 模型变好',
        fontproperties=FONT_REG, fontsize=12.5, color='#8b949e',
        ha='center', va='center')

plt.tight_layout()
out = '/root/hexo-template-edgeone/source/images/finetune-method-selection-2026.png'
plt.savefig(out, dpi=100, facecolor=BG, bbox_inches='tight', pad_inches=0.15)
print('saved:', out)
