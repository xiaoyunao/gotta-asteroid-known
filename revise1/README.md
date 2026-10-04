# RAA-2026-0492 revise1

当前状态（2026-10-04）：非光变返修已完成，光变科学内容等待合作者最终结果。已按用户确认使用当前星表与论文方法描述。

主要交付：

- [修改后论文](build/revise1.pdf)
- [逐句、逐段、逐图表对照](REVISION_DETAILS.html)：离线HTML，包含47项编辑操作及8组图片并排对照。
- [简要修改日志](REVISION_LOG.md)、[完整Markdown对照](CHANGES_DETAILED.md)。
- [LaTeX入口](main.tex)、[源码包](build/revise1_source.zip)。
- [数据和计算审计](analysis/DATA_AUDIT.md)：列、mask、几何修复、分箱、来源及光变边界。

## 复现

在项目根目录执行（使用已有Anaconda Python，含astropy/numpy/pandas/scipy/matplotlib/healpy）：

    python3 revise1/scripts/rebuild_example_image.py
    python3 revise1/scripts/rebuild_revision_products.py
    python3 revise1/scripts/validate_revision.py

只复算数值可添加 --stats-only。主输入为根目录gotta_asteroids.fits；Fig.1还依赖reviewer_figures_20260701/source_data内的原曝光和匹配表。输入不随轻量源码ZIP重复打包。

太阳几何复现使用reference/finals2000A.all固定IERS表，SHA见analysis/statistics.json；本地副本保留。代码不重新查询远程小行星星历。scripts/vendor保存原绘图辅助函数快照；其中历史太阳距角函数只用于复现旧值，新值由rebuild_revision_products.py覆盖计算。

在revise1目录编译：

    tectonic -X compile compile_local.tex --outdir build --keep-logs --keep-intermediates

compile_local.tex显式选择OT1字体，以复现RAA旧Times模板；不修改raa.cls。编译产物compile_local.pdf复制为交付名revise1.pdf。普通XeLaTeX环境也可沿用期刊原main.tex入口。

详细对照生成使用带pypdf和Pillow的bundled Python（以及PATH中的pdftoppm）：

    /Users/yunaoxiao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 scripts/build_change_report.py

scripts/apply_manuscript_revision.py记录本轮文字修改的可追溯操作，可从reference内原ZIP重放；它会重写main.tex，后续手工修改后不要无条件重放。日常后续返修直接编辑main.tex。

## 文件结构与基线

- main.tex、figures、tables、raa.cls/bst：当前稿件源文件及资产。
- scripts：本轮实际执行的重绘、验证、编辑记录和报告生成程序。
- analysis：逐行mask、剔除清单、分箱/分类/逐目标新旧CSV、statistics.json、validation.json及最终源码diff。
- reference：原ZIP、系统proof、修改说明和固定IERS表；本地保留，git忽略。
- build：当前PDF、源码ZIP、编译日志和报告临时资产；本地保留，git忽略。
- audit：2026-10-02同版核对证据，及本轮视觉检查图片（图片忽略git）。
- WORKLOG/PLAN：历史与当前执行状态。

原始系统PDF含2页封面和23页论文；基线ZIP重编后23/23页归一化文字及22/22个嵌入栅格图像一致，初始20个ZIP成员SHA一致。原版commit d6c9ca4，build/baseline.pdf保留。说明第0.1节关于本次ZIP不一致的判断已被实际核对纠正。完成实质修改后，当前main.tex及图表当然不再等于原ZIP。

版本核对可重跑audit/compare_baseline.py，但应输入原baseline PDF及原样解包目录，不能拿修订稿要求与旧稿一致。完整初始方法见WORKLOG的2026-10-02记录。
