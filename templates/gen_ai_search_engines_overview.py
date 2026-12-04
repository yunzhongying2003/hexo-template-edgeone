"""
生成文章配图：2026 五大 AI 搜索引擎对比总览（含中文标签）
方案 A：Python + Matplotlib（含中文标签必须用 Matplotlib，禁止 image_gen）
铁律：Noto Sans CJK 字体 / 色块内三层文字 / 白字标签 / 箭头间距≥0.15 / 文字框避让图形
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
import matplotlib.patches as mpatches

FONT_BOLD_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
FONT_REG_PATH = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font_bold = FontProperties(fname=FONT_BOLD_PATH, size=14)
font_reg = FontProperties(fname=FONT_REG_PATH, size=11)
font_small = FontProperties(fname=FONT_REG_PATH, size=9)
font_tiny = FontProperties(fname=FONT_REG_PATH, size=8)

fig, ax = plt.subplots(figsize=(16, 9))
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.axis('off')
ax.set_facecolor('#0d1117')
fig.patch.set_facecolor('#0d1117')

# 标题
ax.text(8, 8.62, '2026 五大 AI 搜索引擎全景对比', fontproperties=font_bold,
        fontsize=19, color='#ffffff', ha='center', va='center')
ax.text(8, 8.12, 'Perplexity · Claude · Gemini · ChatGPT · Grok  ——  五个引擎，五个专长，不再有全能王',
        fontproperties=font_reg, fontsize=11, color='#8b949e', ha='center', va='center')

# 分隔线
ax.axhline(y=7.85, xmin=0.03, xmax=0.97, color='#30363d', linewidth=1)

# 五个引擎卡片（每张卡：专长 + 价格 + 一句话）
engines = [
    {
        'x': 0.25, 'w': 3.0,
        'name': 'Perplexity', 'cn': '引用诚实度之王',
        'price': '~$20/月',
        'niche': '来源审计·研究',
        'desc': '每条结论可一键溯源\n引用诚实度 ★ 最高',
        'color': '#58a6ff',
    },
    {
        'x': 3.45, 'w': 3.0,
        'name': 'Claude Search', 'cn': '长文综合最佳',
        'price': '~$20/月',
        'niche': '深度研究·长文',
        'desc': '500-1500 字成文\n200K 上下文·读透来源',
        'color': '#d2a8ff',
    },
    {
        'x': 6.65, 'w': 3.0,
        'name': 'Gemini', 'cn': '实时信息最鲜',
        'price': '~$20/月',
        'niche': '实时·Google 生态',
        'desc': 'Google 索引最新最广\nAI Overviews 覆盖 48%',
        'color': '#3fb950',
    },
    {
        'x': 9.85, 'w': 3.0,
        'name': 'ChatGPT Search', 'cn': '多源推理最强',
        'price': '~$20/月',
        'niche': '多源整合·代码集成',
        'desc': '900M 周活·市占最大\n推理矛盾来源最擅长',
        'color': '#f97583',
    },
    {
        'x': 13.05, 'w': 2.75,
        'name': 'Grok', 'cn': '速度最快·X 数据',
        'price': '~$16/月',
        'niche': 'X 实时·破壳新闻',
        'desc': '首个回答最快\nX 独有实时数据',
        'color': '#d29922',
    },
]

y_top = 7.5
y_bot = 2.6
card_h = y_top - y_bot

for eng in engines:
    x, w = eng['x'], eng['w']
    # 卡片背景
    rect = mpatches.FancyBboxPatch(
        (x, y_bot), w, card_h,
        boxstyle='round,pad=0.08',
        linewidth=2, edgecolor=eng['color'],
        facecolor=eng['color'] + '18'
    )
    ax.add_patch(rect)

    # 顶部色带
    band_h = 0.5
    band = mpatches.FancyBboxPatch(
        (x + 0.04, y_top - band_h - 0.04), w - 0.08, band_h,
        boxstyle='round,pad=0.04',
        linewidth=0, facecolor=eng['color']
    )
    ax.add_patch(band)

    # 名称（色带上，白字）
    ax.text(x + w/2, y_top - 0.28, eng['name'],
            fontproperties=font_bold, fontsize=13, color='white', ha='center', va='center')

    # 专长标签（色块内上层：y_bot + h*0.72）
    ax.text(x + w/2, y_bot + card_h * 0.78, eng['cn'],
            fontproperties=font_bold, fontsize=12, color='white', ha='center', va='center')

    # 价格（中层 y_bot + h*0.55）
    ax.text(x + w/2, y_bot + card_h * 0.58, eng['price'],
            fontproperties=font_reg, fontsize=11, color='#f2cc60', ha='center', va='center')

    # niche（中层下方）
    ax.text(x + w/2, y_bot + card_h * 0.44, eng['niche'],
            fontproperties=font_reg, fontsize=10, color=eng['color'], ha='center', va='center')

    # 描述（下层 y_bot + h*0.25）
    ax.text(x + w/2, y_bot + card_h * 0.22, eng['desc'],
            fontproperties=font_small, fontsize=8.5, color='#c9d1d9', ha='center', va='center',
            linespacing=1.5)

# 底部市场格局区
ax.axhline(y=2.0, xmin=0.03, xmax=0.97, color='#30363d', linewidth=1)
ax.text(8, 1.72, '市场格局（2026-09 多源数据，口径不同所以不是唯一答案）',
        fontproperties=font_bold, fontsize=12, color='#58a6ff', ha='center', va='center')

# 市场份额条形（右侧文字框避开图形 → 文字放图形右端之后）
shares = [
    ('ChatGPT', 64, '#f97583'),
    ('Gemini', 26, '#3fb950'),
    ('Claude', 9, '#d2a8ff'),
    ('Grok', 2.3, '#d29922'),
    ('Perplexity', 0.9, '#58a6ff'),
]
bar_x0 = 0.6
max_w = 5.0  # 最长条形（64%）= 5.0 单位
label_x = bar_x0 + max_w + 1.3  # 文字框 x 起点 > 最长图形右端 + 数值标签（避开重叠）

for i, (name, val, color) in enumerate(shares):
    by = 1.35 - i * 0.26
    w = val / 64 * max_w
    bar = mpatches.FancyBboxPatch(
        (bar_x0, by), w, 0.18,
        boxstyle='round,pad=0.02',
        linewidth=0, facecolor=color
    )
    ax.add_patch(bar)
    # 数值标签（白字，在条形内或右侧）
    ax.text(bar_x0 + w + 0.15, by + 0.09, f'{val}%',
            fontproperties=font_bold, fontsize=10, color='white', ha='left', va='center')
    # 引擎名（左侧）
    ax.text(bar_x0 - 0.2, by + 0.09, name,
            fontproperties=font_reg, fontsize=9, color='#c9d1d9', ha='right', va='center')

# 右侧说明文字框
ax.text(label_x, 1.35, '读市场格局的三个铁律', fontproperties=font_bold,
        fontsize=11, color='#f2cc60', ha='left', va='center')
notes = [
    '① 必须先看口径：StatCounter 80% vs',
    '    Sensor Tower 46% 差 34 点，是分母不同',
    '② ChatGPT 仍最大但份额快速下滑',
    '③ Perplexity 已掉出消费级竞争(0.9%)',
]
for i, note in enumerate(notes):
    ax.text(label_x, 1.05 - i * 0.22, note,
            fontproperties=font_small, fontsize=8, color='#8b949e', ha='left', va='center')

# 底部结论
ax.axhline(y=0.35, xmin=0.03, xmax=0.97, color='#30363d', linewidth=1)
ax.text(8, 0.15, '推荐组合：Perplexity Pro + ChatGPT Plus/Claude Pro ≈ $40/月 覆盖 95% 知识工作 · 数据源：GeoAura / AI Business Weekly / Yext / AthenaHQ / Machine Relations Index  2026-11',
        fontproperties=font_tiny, fontsize=7, color='#8b949e', ha='center', va='center')

plt.tight_layout(pad=0.5)
out = '/root/hexo-template-edgeone/source/images/ai-search-engines-overview-2026.png'
fig.savefig(out, dpi=150, facecolor='#0d1117', bbox_inches='tight')
plt.close()
print(f'Saved: {out}')
