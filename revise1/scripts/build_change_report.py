#!/usr/bin/env python3
"""Create exact old/new editorial records and a portable visual revision report."""
import base64
import csv
import difflib
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import zipfile
from PIL import Image
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT/'reference/GOTTA_Prototype__Known_Asteroid_Extraction_and_Statistical_Performance_Evaluation.zip'
BUILD = ROOT/'build/report_assets'
BUILD.mkdir(parents=True, exist_ok=True)


def picture(path):
    im = Image.open(path).convert('RGB')
    im.thumbnail((1100, 1100))
    buf = BytesIO()
    im.save(buf, format='PNG', optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()


def word_diff(old, new):
    a, b = re.findall(r'\s+|\S+', old), re.findall(r'\s+|\S+', new)
    out = []
    for op, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': out.append(escape(''.join(a[i:j])))
        if op in ('replace', 'delete'): out.append('<del>'+escape(''.join(a[i:j]))+'</del>')
        if op in ('replace', 'insert'): out.append('<ins>'+escape(''.join(b[k:l]))+'</ins>')
    return ''.join(out)


def table_html(rows, headers):
    return '<table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+escape(str(x))+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table>'


def table_md(rows, headers):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+''.join('| '+' | '.join(str(v) for v in row)+' |\n' for row in rows)


def main():
    stats = json.loads((ROOT/'analysis/statistics.json').read_text())
    validations = json.loads((ROOT/'analysis/validation.json').read_text())
    changes = json.loads((ROOT/'analysis/editorial_changes.json').read_text())
    current = (ROOT/'main.tex').read_text()
    with zipfile.ZipFile(ZIP) as archive:
        baseline = archive.read('main.tex').decode()
        original = {n: archive.read(n) for n in archive.namelist() if not n.endswith('/')}
    diff = ''.join(difflib.unified_diff(baseline.splitlines(True), current.splitlines(True),
                                      fromfile='submitted/main.tex', tofile='revise1/main.tex'))
    (ROOT/'analysis/manuscript.diff').write_text(diff)
    quantities = [
        ('detections','探测数'),('objects','唯一目标数'),('nights','夜数'),('fields','天区数'),
        ('exposures','至少一次接受关联的曝光数'),('separation_median','残差中位数 / arcsec'),
        ('separation_p16','残差p16 / arcsec'),('separation_p84','残差p84 / arcsec'),
        ('separation_rms','径向RMS / arcsec'),('ra_rms','RA cosDec RMS / arcsec'),
        ('dec_rms','Dec RMS / arcsec'),('solar_elongation','太阳距角中位数 / deg'),
        ('angular_rate','角速度中位数 / arcsec h⁻¹'),('r_AU','日心距离中位数 / AU'),
        ('delta_AU','站心距离中位数 / AU'),('phase_angle','已存相位角中位数 / deg'),
        ('magnitude','孔径星等中位数'),('magerr','孔径误差中位数 / mag'),
        ('snr','孔径S/N中位数'),('repeat_mean','每个目标平均次数'),
        ('repeat_median','每个目标次数中位数'),('repeat_p84','每个目标次数p84'),
        ('repeat_max','单目标最多次数')]
    def fmt(v): return f'{v:,}' if isinstance(v,int) else f'{v:.9f}'
    rows = [(label,fmt(stats['old'][key]),fmt(stats['new'][key])) for key,label in quantities]
    for kind in ['neo','pha']:
        for key,label in [('detections','探测数'),('objects','目标数'),('magnitude','孔径星等中位数'),('angular_rate','角速度中位数'),('separation','残差中位数')]:
            rows.append((kind.upper()+' '+label,fmt(stats['old'][kind][key]),fmt(stats['new'][kind][key])))
    summary = '''本轮完成可执行的非光变返修：英文与术语、引言、讨论、1 arcsec一致选择、8张非光变图和3张统计表。正式送审ZIP与系统proof同版，修改基线为Git d6c9ca4。全部改动限定在revise1；原始数据与旧工作区保留。

关键修复：剔除463条超过1 arcsec的关联；样本变为55,767次探测/15,957个目标。太阳距角原点错误已修正，90.16°改为141.81°。径向RMS由旧数据精确0.354827变为0.341771 arcsec，修订稿显示0.34；送审正文原显示0.36，不能把它当作旧精确计算值。

交付状态：当前稿是“非光变部分已修改，光变科学内容待合作者回传”的工作稿。周期选择、误差、质量分类、Fig.10/A.1/A.2及Table A.1未重新判定或重画；不能称审稿意见3–4已完成。外部周期数据库原句保持。

作者已确认继续使用当前星表，方法表述以论文为准；来源标签不作为待办。本轮太阳距角重新本地计算，其余已存几何列按同一mask重统计。24个LC候选仅6个出现在此统计表，共23条且均通过1 arcsec；其余18个需完整联合光变输入，不能据本表判定。'''
    figure_info = [
        (1,'sitian_pilot_asteroid_statistics','31→27个关联，移除4个越界十字，保留原4个放大目标和显示方式。原主统计表已经不含这4条，未重复扣除。'),
        (3,'gotta_ecliptic_healpix_nside64','按55,767条接受探测重算黄道HEALPix计数，保留NSIDE=64、赤道曲线和原展示。'),
        (4,'asteroid_orbits','按筛选后的目标重新提取轨道元素和分类，保留MBA青色及q=1.3 AU边界。'),
        (5,'motion_geometry','太阳距角按正确观测者原点全部重算，其他几何量按新样本重统计；四个中位线同步。'),
        (6,'photometric_statistics','按新母样本重算四面板、密度颜色、测光差及统计线；仍使用Mag_Aper4。'),
        (7,'astrometric_residuals','四面板使用相同1 arcsec选择；median=0.218、q84=0.474；全部直方图、密度、分箱线与16–84区间重算。'),
        (8,'separation_vs_rate','共享1 arcsec选择，额外有限正速度；重新生成密度、对数分箱和区间；显示外48+92条仍进入总体统计。'),
        (9,'temporal_sampling','保持唯一目标a-e散点图；按新每目标次数修改点大小/颜色，最大次数317→315；正文不再称次数直方图。')]
    table_info = [
        ('overall_statistics','Table 1','更新总数、NEO/PHA、S/N、残差、太阳距角；q84名称纠正，增加径向RMS定义。'),
        ('orbit_class_statistics','Table 2','重算每类检测/对象数、百分比、中位星等与残差。'),
        ('most_observed_objects','Table 3','重算排序、次数和测光中位数；前五目标身份不变，214386为315次，33629为39次。76719旧表18.60改为18.59：原数据及新数据中位数均18.59465，此处是原显示值校正，并非样本变化。')]
    css = '''body{font:16px/1.65 system-ui,sans-serif;color:#233143;background:#f6f8fb;margin:0}
main{max-width:1240px;margin:auto;padding:38px 28px}h1,h2,h3{line-height:1.25;color:#142a43}
.lead{background:#eaf1fb;border-left:5px solid #315ca4;padding:18px 24px;white-space:pre-wrap}
nav{display:flex;gap:20px;flex-wrap:wrap;background:white;padding:16px;border-radius:10px}
a{color:#2455a0}table{border-collapse:collapse;width:100%;background:white;font-size:14px;margin:18px 0}
th,td{padding:8px 12px;border:1px solid #d6dfe9;text-align:left}th{background:#e9eef5}
details,article{background:white;padding:18px 22px;margin:18px 0;border:1px solid #d6dfe9;border-radius:10px}
summary{cursor:pointer;font-weight:600}pre,.diff{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.65 ui-monospace,monospace}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px}.pair img{width:100%;height:auto}
del{background:#ffe2e1;color:#a12226}ins{background:#dff4e9;color:#175636;text-decoration:none}
input{padding:12px;width:95%;font-size:16px;border:1px solid #bbc8d8;border-radius:6px}
.muted{color:#53677d;font-size:14px}.tag{display:inline-block;padding:3px 10px;border-radius:20px;background:#dff4e9}
@media(max-width:750px){.pair{grid-template-columns:1fr}main{padding:20px 12px}}'''
    html = ['<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            '<title>GOTTA revise1 · 逐项修改对照</title><style>'+css+'</style><main><h1>GOTTA revise1 · 逐项修改对照</h1>',
            '<p class="muted">2026-10-04 · RAA-2026-0492 · 对照正式送审ZIP · 可离线打开，图片已嵌入</p>',
            '<div class="lead">'+escape(summary)+'</div>',
            '<nav><a href="#numbers">新旧统计</a><a href="#words">语句与段落</a><a href="#figures">图件对照</a><a href="#tables">表格对照</a><a href="#checks">验证与待办</a></nav>',
            '<h2 id="numbers">新旧统计</h2>', table_html(rows,['指标','原始表精确统计','1 arcsec筛选后']),
            '<p>全部精确数值及分箱数据见analysis/目录；显示值四舍五入后不变的项仍已重新核对。太阳距角同时修复了公式，不能只归因于筛选。</p>',
            '<h2 id="words">语句与段落修改 · '+str(len(changes))+'项编辑操作</h2>',
            '<p>绿色为新增、红色删除线为删除。展开每项可查看修改原因、词级标记及完整原文/新文。少量操作先后作用于同一段，最终源码以main.tex和analysis/manuscript.diff为准。</p>',
            '<input placeholder="筛选修改原因或英文内容…" oninput="document.querySelectorAll(\'.edit\').forEach(x=>x.hidden=!x.textContent.toLowerCase().includes(this.value.toLowerCase()))">']
    md = ['# GOTTA revise1 详细修改对照\n\n2026-10-04；底稿commit d6c9ca4。\n\n'+summary,
          '\n## 新旧统计\n\n'+table_md(rows,['指标','原始表精确统计','筛选后']),
          '\n## 语句与段落\n\n以下为编辑操作日志；完整最终差异见analysis/manuscript.diff。\n']
    for i, change in enumerate(changes,1):
        old,new,why = change['old'],change['new'],change['reason']
        pos = current.find(new)
        line = current[:pos].count('\n')+1 if pos>=0 else None
        location = f'main.tex:{line}' if line else 'main.tex（片段随后参与合并或排序，见最终diff）'
        title = f'{i:02d} · {why}'
        html.extend(['<details class="edit"><summary>'+escape(title)+'</summary><p class="muted">'+escape(location)+'</p>',
                     '<div class="diff">'+word_diff(old,new)+'</div>',
                     '<details><summary>原文 / 新文完整文本</summary><div class="pair"><div><h3>原文</h3><pre>'+escape(old)+'</pre></div><div><h3>新文</h3><pre>'+escape(new)+'</pre></div></div></details></details>'])
        md.append(f'\n### {title}\n\n位置：{location}\n\n**原文**\n\n'+old+'\n\n**新文**\n\n'+new+'\n')
    html.append('<h2 id="figures">图件 · 原图 / 修订图</h2>')
    md.append('\n## 图件\n\n')
    for number,name,why in figure_info:
        pdf = BUILD/(name+'_old.pdf'); pdf.write_bytes(original['figures/'+name+'.pdf'])
        prefix = BUILD/(name+'_old')
        subprocess.run(['pdftoppm','-f','1','-singlefile','-scale-to','1100','-png',str(pdf),str(prefix)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        oldpic,newpic = picture(prefix.with_suffix('.png')),picture(ROOT/f'figures/{name}.png')
        html.append(f'<article><h3>Fig. {number} · {escape(why)}</h3><div class="pair"><div><p>正式送审原图</p><img alt="Fig {number} before" src="{oldpic}"></div><div><p>本轮修订图</p><img alt="Fig {number} revised" src="{newpic}"></div></div></article>')
        md.append(f'### Fig. {number}\n\n{why}\n\n文件：figures/{name}.pdf；原图与新图并排预览见REVISION_DETAILS.html。\n\n')
    html.append('<p>Fig.2流程图、Fig.10两个光变面板、Fig.A.1/A.2图像保持逐字节一致。Fig.A.1图注仅删除开发历史措辞。</p>')
    md.append('Fig.2、Fig.10、Fig.A.1/A.2图片保持逐字节一致。Fig.A.1只润色图注。\n')
    html.append('<h2 id="tables">统计表 · 完整原文/修订内容</h2>')
    md.append('\n## 表格\n')
    for name,label,why in table_info:
        old=original['tables/'+name+'.tex'].decode(); new=(ROOT/f'tables/{name}.tex').read_text()
        html.append('<details><summary>'+escape(label+' · '+why)+'</summary><div class="diff">'+word_diff(old,new)+'</div><div class="pair"><pre>'+escape(old)+'</pre><pre>'+escape(new)+'</pre></div></details>')
        md.append(f'\n### {label}\n\n{why}\n\n**原表源码**\n\n'+chr(96)*3+'latex\n'+old+chr(96)*3+'\n\n**新表源码**\n\n'+chr(96)*3+'latex\n'+new+chr(96)*3+'\n')
    refs = [
        ('DeMeo & Carry 2014','https://www.nature.com/articles/nature12908','经典综述；小行星带成分多样性与混合'),
        ('Raymond & Nesvorný 2022','https://doi.org/10.1017/9781108856324.019','正式出版章节，227–249页；多种起源与动力学演化情景'),
        ('McCoy et al. 2025','https://www.nature.com/articles/s41586-024-08495-6','Bennu蒸发盐矿物与古老含水处理；没有生命或全部地球水来源主张')]
    html.append('<h2>新增文献</h2><ul>'+''.join('<li><a href="'+u+'">'+escape(n)+'</a>：'+escape(why)+'</li>' for n,u,why in refs)+'</ul>')
    md.append('\n## 新增文献\n\n'+''.join(f'- [{n}]({u})：{why}。\n' for n,u,why in refs))
    pdf=PdfReader(ROOT/'build/compile_local.pdf')
    log=(ROOT/'build/compile_local.log').read_text(errors='replace')
    assert 'undefined references' not in log.lower()
    assert 'undefined citations' not in log.lower()
    assert 'Overfull' not in log
    labels=re.findall(r'\\label\{([^}]+)\}', current+'\n'+''.join(p.read_text() for p in (ROOT/'tables').glob('*.tex')))
    assert len(labels)==len(set(labels))
    checks = f'''已实际运行：Python语法检查、重绘两条脚本、数据/不可改区域审计、Tectonic多遍编译、Poppler渲染和人工视觉检查。最终PDF {len(pdf.pages)}页，无未定义引用/文献、重复label、缺失图件或overfull；保留模板的underfull和lineno编码警告。作者、单位、致谢、模板、四个光变图片及Table A.1均逐字节一致。原始FITS SHA不变。

待合作者：物理P_rot、P/2P选择、拟合误差及判据、最终分类和光变图表；本轮不将全部P乘2，不查询LCDB/ALCDEF，不宣称正式审稿意见3–4完成。

作者已确认使用当前星表及送审方法描述。未提供LIGHTCURVE_COLLABORATOR_BRIEF.md及最终光变结果；其余非光变修改已完成。

详细计算方法、列、mask、图外范围和来源限制见analysis/DATA_AUDIT.md；精确分箱见CSV；校验结果见analysis/validation.json。'''
    html.append('<h2 id="checks">验证与待办</h2><div class="lead">'+escape(checks)+'</div></main></html>')
    md.append('\n## 验证与待办\n\n'+checks+'\n')
    (ROOT/'REVISION_DETAILS.html').write_text('\n'.join(html))
    (ROOT/'CHANGES_DETAILED.md').write_text('\n'.join(md))
    print(f'Created {len(changes)}-operation report, {len(figure_info)} figure pairs, {len(table_info)} table comparisons.')


if __name__ == '__main__':
    main()
