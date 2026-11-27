# GOTTA 2026-11-27 光变返修

本轮最新论文目录。起点是交接包内11月26日清稿及其累计标记，保留此前非光变修改。1 arcsec主样本与已核对非光变图表不变。

## 交付

- [累计蓝色粗体PDF](output/manuscript_marked.pdf)、[清稿PDF](output/manuscript_clean.pdf)：各23页。
- [清稿入口](clean_source/main.tex)、[标记稿入口](marked_source/main.tex)。
- [源码与复现数据ZIP](output/GOTTA_lightcurve_revision_20261127_source.zip)。
- [修改日志及科学决定](REVISION_LOG.md)、[逐段原文/新文](CHANGES_DETAILED.md)。
- [97目标统一机器表](paper_period_results.csv)、[图件清单](figure_selection.csv)。
- clean_source/figures/lightcurve_examples.pdf/png：正文两例；lightcurve_appendix.pdf/png：附录18例（3列×6行）。
- clean_source/tables/period_candidates.tex：全97源续页表。

## 当前科学口径

97个条目作为光度候选保留；不将内部ABC或selected状态作为物理定解。30个目标做了定向谐波/混叠和训练细化留夜比较，4个主要冲突仍明确待定。20个实际展示候选新算局部条件区间，其余不复制旧误差。全表统一T不意味着候选错误；每行decision_reason说明实际证据边界。

用户不希望主线展开缺少的仪器/上游校正/参考原文信息，且明确不补充。本轮以中性时序示例和Magnitude纵轴表述，不推断GOTTA实际参与点数，也不将参考一致写成独立恢复。对应记录在REVISION_LOG，未将此作为停止其他工作的条件。

## 复现

Python依赖：numpy、pandas、scipy、matplotlib。版本见analysis/environment.json。使用项目已有Anaconda Python，无需连接服务器或重跑主样本。

在仓库根目录顺序执行：

    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/review_periods.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/build_paper_results.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/check_final_models.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/plot_paper_lightcurves.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/update_manuscript.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/mark_revision.py
    OPENBLAS_NUM_THREADS=1 python3 lightcurve_revision_20261127/scripts/validate_products.py

update_manuscript.py从冻结的11月26日底稿重放本轮文字整合；后续手改正文后不要无条件重放。mark_revision.py保留已有累计标记，剥除后与清稿核对；还需要正式送审基线d6c9ca4（本仓库历史包含）。

两个源目录分别编译，避免输出文件覆盖：

    cd lightcurve_revision_20261127/clean_source
    tectonic -X compile compile_local.tex --outdir ../output --keep-logs --keep-intermediates
    cp ../output/compile_local.pdf ../output/manuscript_clean.pdf
    cd ../marked_source
    tectonic -X compile compile_local.tex --outdir ../output --keep-logs --keep-intermediates
    cp ../output/compile_local.pdf ../output/manuscript_marked.pdf

沿用RAA模板和OT1 Times入口。实际终端编译成功，无undefined/overfull/缺字；保留模板underfull及lineno编码警告。内置编辑器已打开清稿，原生编译请求未返回可确认诊断，因此PDF交付以Tectonic日志和Poppler视觉检查为依据。

## 数据和诊断位置

- handoff/input/：97个原始结果、逐点、曲线和合作者代码，只读保留。
- handoff/audit/、code_review/：已有3232项审核和代码审查，复用而非声称本轮重复运行。
- previous_manuscript/：冻结的11月26日必要源文件；原ZIP本地另存但不重复上传。
- final_data/points、curves：每颗的最终相位/模型/残差，保留原point_id和原周期。
- analysis/candidate_training_refined_lono.csv、candidate_summary.csv：4998逐折记录及汇总；不可评分的折明确保留原因。
- analysis/half_cycle_nested_tests.csv：292行原候选固定周期嵌套比较；final_peak_nested_tests.csv：182行最终局部峰、最终掩码的严格重算。
- analysis/final_night_residuals.csv：逐夜残差、偏移与lag-1相关性；不将形式误差解释为完整系统误差。
- analysis/product_validation.json、marking_validation.json、pdf_checks.json：数值、标记及PDF检查。
- analysis/from_20261126.diff、from_submission.diff：本轮和累计文字差异。

完整交接包原始SHA256：d3bc950fd949309951967f09fd862be0b23a809f4a90eb03f564c44e128585ae。
