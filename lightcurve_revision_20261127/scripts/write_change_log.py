#!/usr/bin/env python3
"""Render the exact recorded old/new manuscript edits for author review."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
changes=json.loads((ROOT/'analysis/manuscript_changes.json').read_text())
text='# 2026-11-27 本轮逐段修改\n\n起点为交接包内11月26日清稿；累计对照正式送审稿见analysis/from_submission.diff。\n'
for i,c in enumerate(changes,1):
    text+=f'\n## {i}. {c["reason"]}\n\n原文：\n\n'+c['old']+'\n\n新文：\n\n'+c['new']+'\n'
text+='''
## 图表

- Fig.10：替换旧25745/51965裁图，改为7531/7558，从CSV重绘真实误差棒、日期颜色、最终排除点及黑色模型。
- Fig.A.1：18个不同目标，3列×6行，均显式Tentative；与正文不重复；旧Fig.A.2删除。
- Table A.1：原24行、P/2P及旧分类列替换为97行续页表，统一P_adopt、新局部区间、N_fit、夜数、基线、幅度、RMS与状态。
- 表1–3、非光变图1–9、1arcsec主统计保持已有版本，不重新提取。
- 新参考文献VanderPlas2018和全部新改正文、图注、表格内容累计蓝色粗体；科学图颜色维持日期含义。
'''
(ROOT/'CHANGES_DETAILED.md').write_text(text)
