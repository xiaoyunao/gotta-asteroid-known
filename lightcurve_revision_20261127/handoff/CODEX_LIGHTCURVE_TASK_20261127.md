# GOTTA 论文光变更新：Codex 执行说明

日期：2026-11-27。对象：RAA-2026-0492，GOTTA Prototype known-asteroid workflow。

## 0. 本轮目标和作者已经确定的要求

在最新工作稿基础上，把合作者 2026-11-27 交付的实际逐点光变数据转为可审查的最终周期结果、正文两例、有限数量附录图和覆盖全部 97 个目标的附表；同步更新论文相应段落。先完成必要的科学复核，再生成正式图表。

作者要求：

1. 不推送 GitHub，不制作 cover letter 或审稿回复。本轮只处理论文、图表及必要分析。
2. 恢复旧论文的画图风格：彩色测光点、真实 errorbar、黑色 Fourier 模型、反向星等轴；增大 x/y 标签及刻度字号。
3. 正文只放两个清晰例子；附录优先两张各 **3 列 × 4 行**，即共 24 个不同目标。若复核后没有足够清晰的对象，可采用作者接受的一张 **3 列 × 6 行**、18 个目标的方案。不要为了凑版面把较差曲线称为优秀定解。
4. 附表包含全部 97 个源。只有部分源画图，不影响全表保留。
5. 正文、图注、表格及新增参考文献中的改动统一蓝色并加粗，累计保留相对正式送审稿的变化。科学图中的数据颜色保持其物理/图例含义，不把整张图染蓝。
6. `pathfinder` 专指 Mini-SiTian；一般行文统一 asteroid；避免反复解释“本文没有做什么”。
7. 保留已核对的 1 arcsec 主样本及统计；不扩大为新的外部周期数据库调查，不重跑全套 GOTTA 提取。

### 稿件起点

工作包中的 `manuscript_previous/GOTTA_revision_20261126_source.zip` 是 11 月 26 日已经整理的工作稿，包含：

- 根目录 `main.tex`：累计蓝色加粗稿；
- `clean_source/main.tex` 和配套文件：后续编辑使用的清稿；
- `REVISION_NOTES_20261126.md`：已完成修改及旧光变占位情况；
- `analysis/selection_mask.csv.gz`：已核对的 1″主样本；
- `analysis/revision_20261126_from_submission.diff`：相对正式送审稿的变更记录。

GitHub `main` 的起点曾是 `423d6a9f6381e091dbcf75dc1cef5948ca0d4baa`，累计标记基线为正式送审稿 `d6c9ca4b133430cb645f3c8dab177435fea590c3`。不要只回到 `423d6a9` 而丢掉 11 月 26 日已完成的文字、表格和标记修改。若当前工作区已有更新且无冲突，先比较，再在其上整合。

目前清稿仍有旧 24 个目标、12/12 分类和旧图作为待替换内容；这些不是新 97 个结果的最终结论。

## 1. 输入文件与读取方式

本交接包已把多层 ZIP 解开。输入根目录为：

```text
input/period_delivery_20261127/
  sitian_period_review_reply_20261127.md
  sitian_verified_full_results.csv
  sitian_period_audit_7.csv
  sitian_verified_folded_points/
    points/<number>.csv
    curves/<number>.csv
  sitian_period_analysis_code/
    README.md
    run.json
    SHA256SUMS.txt
    run_sitian_period_analysis.py
    sitian_wide_period.py
    prepare_sitian_verification.py
    audit_sitian_physical_periods.py
    export_sitian_final.py
    export_sitian_verified_delivery.py
    publish_sitian_1h.py
    ui/sitian_verification_page.py
    upstream/peroid_ana_update.py
    upstream/plot_all_candidates_summary.py
    upstream/search_for_peroid_by_MPC.py
```

保留输入不变，将本轮输出写入单独目录。读取 CSV 时对编号、布尔掩码和日期显式处理；不要把字符串 `"False"` 直接 `astype(bool)`。可用以下路径模式，具体实现不受示例限制：

```python
root = Path("input/period_delivery_20261127")
results = pd.read_csv(root / "sitian_verified_full_results.csv")
number = 7531
points = pd.read_csv(root / "sitian_verified_folded_points" / "points" / f"{number}.csv")
curve = pd.read_csv(root / "sitian_verified_folded_points" / "curves" / f"{number}.csv")
```

### 1.1 结果表

97 行、83 列。重要字段如下。

| 字段 | 真实含义与本轮用法 |
|---|---|
| `number`, `name` | 目标标识；用 `number` 关联点表和曲线 |
| `photometry` | `apr` / `psf` / `kron`，是测光方法，不是仪器或滤波片 |
| `selection_scope` | 当前最终选用单夜或多夜序列；multi 69、single 28 |
| `observation_dates`, `observation_nights` | 实际导出日期及夜数；必要时由点表复算 |
| `grade`, `original_grade`, `manual_grade` | 内部筛选/人工调整等级，不是已经定解的自转周期质量码 |
| `P_refined`, `P_err_low`, `P_err_high` | 旧候选周期及其旧误差，仅供溯源 |
| `verified_period_h` | 此次人工选中、重算后导出的周期，单位 h；新图初始来源 |
| `verification_status` | 全部 97 行均为 selected；仅表示选择了面板槽位 |
| `verification_reason` | 97 行全空，不能当作已有逐目标科学判定说明 |
| `verified_fit_order` | 当前模型阶数；86 个 K=2、8 个 K=3、3 个 K=4 |
| `verified_n_points` | 当前最终进入拟合的点数 |
| `verified_fit_rms`, `verified_amplitude` | 对应当前模型的散度及模型峰谷差 |
| `verified_baseline_hr` | 全部有效点的首尾基线，包含跨夜空档 |
| `verified_sum_night_spans_hr` | 各夜首尾时间差之和，仍包含夜内空档 |
| `verified_observed_span_over_period` | 上一项除以当前周期，不是独立相位覆盖率 |
| `verified_max_phase_gap` | 最终拟合点的最大循环相位缺口 |
| `verified_fixed_period_holdout_rms` | 固定周期的条件逐夜留出形状指标，不是每折重新搜索后的独立验证 |
| `MPC_period`, `reference_source` | 历史列名；实际参考来源是 JPL SBDB，不能在文章写成 MPC 周期目录 |
| `MPC_U` | 本批为空；不可解释成 LCDB 光变质量码 |

### 1.2 每个目标的逐点表

列为：

```text
observation_date, JD_emit, mag, mag_err, number, name, photometry,
verified_period_h, relative_time_days, phase, half_cycle,
phase_within_half, cycle, valid_for_fit, in_fit, model_mag, residual_mag
```

正确关系：`phase = (relative_time_days * 24 / verified_period_h) % 1`。时间单位是 day，周期单位是 hour。相对时间零点与 `JD_emit` 的差为常数；保留这个相位基准，任何平移要同时用于点和模型并记录。

`mag_err` 是逐点纵向误差棒，和周期不确定度不是一回事。当前所有点的误差都有限且为正。`valid_for_fit` 是本次有效输入标记；输入此前已经过上游 cleaned 处理。`in_fit` 是当前模型最终实际拟合的掩码。

总计 44,345 个清洗后点，其中 44,111 个 `in_fit=True`，234 个点在最终迭代中排除。绘图、点数、RMS 的口径须匹配。

### 1.3 每个目标的模型曲线

`curves/<number>.csv` 有 500 行，只有 `phase, model_mag` 两列。

- 周期及模型完全不变：直接读取现有点表和曲线重画。
- 周期、阶数、零点处理或掩码改变：必须重算相位、模型、残差、幅度和所有关联统计，并导出新的点表和曲线。不能只改标题或拉伸旧曲线。

### 1.4 已完成的审核，可直接复用

`audit/` 包含独立实现的数值审核和候选预览。3,232 项检查全部通过，点模型复算最大差约 6.4e-14 mag；7 个重点目标、41 行固定周期留夜对照也全部复现。

最有用的文件：

- `audit/AUDIT_FINDINGS.md`、`audit/summary.json`；
- `audit/object_audit.csv`、`audit/night_diagnostics.csv`；
- `audit/provisional_display_priority_2_plus_24.csv`；
- `audit/seven_object_lono_recalculation.csv`；
- `audit/gotta_identity_overlap.csv`；
- `audit/audit_delivery.py`；
- `code_review/upstream_front_audit.md`、`code_review/upstream_back_and_plot_audit.md`。

这些审核证明文件和数值对应一致，不赋予任何源新的物理可靠性等级。没有必要为绘图重复实施一整轮无关审核。若修改计算逻辑，用现有核查针对实际变化复验即可。

## 2. 先建立论文用的最终结果表

新增一个独立的 `paper_period_results.csv` 作为正文数值、附表及图标题的唯一来源。建议字段：

```text
number, name, photometry, selection_scope,
date_first, date_last, n_nights, n_cleaned, n_fit,
period_adopted_h, period_err_low_h, period_err_high_h,
period_interval_level, period_interval_method,
period_interpretation, period_status, evidence_basis, decision_reason,
fit_order, amplitude_mag, rms_mag, chi2_red,
baseline_hr, sum_night_spans_hr, max_phase_gap,
reference_period_h, reference_source, reference_original_citation,
reference_used_in_selection,
input_grade, figure_role, figure_order,
points_path, curve_path, input_hash
```

允许增加诊断列。原始 ABC 保留在机器表中；建议论文正文不专门展开 ABC，以免把内部候选分组与物理可靠性混在一起。

### 最终状态的含义

- `supported`：有记录的采用依据，已处理该目标实际存在的主要谐波/混叠疑问。依据可以来自本次光变，也可以来自有明确出处与质量的参考周期；后一种在 `evidence_basis` 标记为 `reference_assisted`。
- `tentative`：本次不能唯一确定物理自转解释，或者仍存在未排除的主要竞争解。明确写出具体原因，例如 half-period ambiguity、daily alias、limited phase coverage。

内部处理中可用 `unreviewed`，最终交付不能把它悄悄映射成 supported。对未进一步复核的候选，在论文中保留候选性质即可；这不等于声称该候选已经被证明错误。

`period_interpretation` 要说明数值是采用的整周期解，还是物理归属尚未定的光度候选。附表可统一列 `P_adopt`，由状态/注释解释；不要把全部 97 个数字统一称为 confirmed rotation periods。

不要把 A→supported、B/C→tentative 当成定解算法。A59 中有 9 个由人工从 B/C 升级、2 个最终点表只有一夜。B 的重复计数也包括同一夜不同测光方法；4 个 B 源（37712、51965、111483、6917）恰为 3 次选择但只有 1 个独立支持夜。

## 3. 需要 Codex 完成的最小科学计算

### 3.1 四个明确冲突源优先处理

| 对象 | 当前导出周期/h | 必须纳入比较的旧周期/h | 当前处置 |
|---|---:|---:|---|
| 25745 | 6.234859 | 5.514294 | 待定；表内参考 5.5140 h；不可沿用旧正文“可靠示例”的身份 |
| 19376 | 6.197155 | 5.489631 | 待定；旧值及其半周期都有支持，排序依模型而变 |
| 46082 | 6.452896 | 5.690653 | 待定；旧值在已给固定周期对照中较稳定 |
| 5424 | 4.927812 | 5.488740 | 待定；与所给 5.0000 h 接近也不能消除混叠 |

精确候选值从 `sitian_period_audit_7.csv` 读取，避免抄写舍入值。该表的 `double_current` 是上一轮 P0 的精确两倍，与最新 `verified_period_h` 的局部细化值略有不同。

现有 verification 只在 P0、2P0 各 ±5% 搜索，以上重要旧候选可能处于这些窗口之外。不能再次只跑这两个窗口后宣布排除了日混叠。

对上述四颗及确有竞争解的展示候选：

1. 用本次同一测光方法、同一组已交付 cleaned 点；保留原始行标识。构建候选频率表，包含当前、旧值、相关半/倍频及已给采样窗支持的日混叠。频率单位明确为 cycle/day，`f = 24/P_h`。日混叠围绕实际光度频率构造，不机械对所有整周期标签做加减。
2. 保留现有固定周期结果作为诊断，同时对可行的多夜对象做留一夜：每一折只用训练夜局部细化每个候选频率及拟合系数，再评价留出夜。局部频率窗口由基线分辨率及相邻峰间距约束，避免跳到另一峰后仍使用旧候选名称。
3. 比较少量合理阶数（例如 K=2、3、4）以及共享零点/夜间零点两种设定。报告逐夜误差和总体汇总，不仅报告一个平均 RMS。
4. 对测试夜允许再估计一个常数零点时，明确这是“允许夜零点的条件形状预测”；不能把该偏置拟合也说成完全未见测试数据。周期与形状参数仍必须由训练夜决定。
5. 比较时使用相同有效点和一致的权重、损失函数。不要按各个候选分别裁掉不利数据后只比较各自 RMS。若需要 robust loss/剔除，规则须预先固定，训练折独立应用，留出点的评价规则保持一致。
6. 若训练夜不足、相位覆盖不足或设计矩阵不满秩，记录该折不可判定；不要编造一个有限优劣分数。
7. 只有候选间差异在合理模型、零点和不同夜下稳定时，才有依据更改最终采用值及状态；仍无法区分的继续列 tentative。不要因这轮审查直接把四颗都替换为旧值。

此项已有点表足够完成，不必让合作者再次画图，也不必重跑 127 个目标 × 三种测光的完整服务器流水线。

### 3.2 正文和附录候选：光变重复周期与完整自转周期

对拟展示且需要明确自转解释的对象，检查实际覆盖、各夜残差、两半周期形状与竞争频率。已有充分采用依据的对象不必为了形式统一强制加做所有检验。

“画出两个峰”是形态检查的一部分，不是独立证明。对任何单峰都机械乘二会人为制造双峰；相反，几乎完全对称的双峰也可能无法由本批数据区分光度重复周期与完整自转周期。

必要时可用同一候选整周期 P_c 上的嵌套 Fourier 比较：

```text
m(phi) = c + sum_k [a_k cos(2*pi*k*phi) + b_k sin(2*pi*k*phi)]
```

仅偶次谐波模型满足 `m(phi+0.5) = m(phi)`；奇次谐波允许两半不同。若原半周期模型阶数为 K，严格对应的整周期零假设使用 2,4,...,2K，完整模型用 1,...,2K。多数导出模型 K=2，检验到整周期 K=4 已可做有针对性的比较。

在完全相同的点、权重、零点处理和周期定义下比较，用合理复杂度惩罚或验证控制新增参数。未检出两半差异只能说明本批数据尚不能区分；显著差异还要看是否跨夜复现，以及是否由夜间零点产生。这个检验不能代替日混叠检查。

同阶 K 的 P 与 2P 模型最高频率不同，这种对比并非数学无效，但其 RMS 差异不能全部解释成半周期不对称。不要把既有同阶检验直接定性成程序错误。

若参考周期参与人工采用，保留 `reference_used_in_selection=True`；可以写 reference-consistent/adopted solution，不写 blind recovery 或由本次观测独立确认。

### 3.3 新采用周期的不确定度

这是本轮必要新增计算。旧 `P_err_low/high` 不属于最新采用周期，禁止复制到新标题或附表。没有可靠区间的暂定对象可在表中用 `--`，不要填 0 或伪造精度。

- 对最终 supported 解及拟正式展示的采用解，使用最终模型、同一评价点集和明确的误差模型，重新估计局部区间。
- 可采用加权 likelihood/profile 或有说明的 bootstrap；拟合系数、需要的零点及误差尺度作为 nuisance 参数一致处理。若用 Δχ²=1 的单参数局部区间，说明它所依赖的误差模型及适用条件。
- 现有 `mag_err` 与残差未必完全匹配；例如 7531、7558 的原约化 χ² 约为 2.06、1.70，5424 约为 17.46。检查实际残差、夜间系统项，不能把明显未拟合的系统差异通过极小形式误差掩盖。若重标误差或增加 jitter，要有定义和记录。
- 夜内相关误差存在时，不把逐点独立 bootstrap 的窄区间当成完整系统误差。夜数很少时，按夜 bootstrap 也可能不稳定；使用与可用数据相称的方法，并报告区间的条件性。
- 局部单峰区间与不同 alias/harmonic 的离散歧义分开记录。不能靠误差很小就升级为可靠。
- 周期及误差按误差有效位数配对舍入；在最终数值确定前，当前表中的多位小数仅作溯源。

### 3.4 计算实现边界

原代码以加权 Fourier 系数拟合，但部分选阶使用非加权 RMS 构造 BIC。针对需要重分析的对象，用与实际误差模型一致的 likelihood/BIC，或明确比较 K 的敏感性；仅恢复画图样式不因此强制重跑全部对象。

旧无误差分支把原始 SSE+1 用作区间阈值，缺少噪声尺度。本批点误差全有效，新计算应保持这一优势，不继承该无权区间做法。

交付包含已选择方法/日期的点，不包含所有方法、所有未选日期。由现有点表可以做同一输入上的复核；若要比较其他测光方法，必须取得对应点表，不能根据总表名称生成不存在的数据。

## 4. 选图规则和当前候选

先判断实际采用依据，再比较画面清晰度。不要仅按 RMS 排序：小振幅平坦曲线也可能 RMS 很小；也不要把振幅/RMS 排序解释为物理确认。

### 正文暂定首选

| 目标 | 当前采用周期/h | 拟合点/夜数 | 幅度/mag | RMS/mag | 说明 |
|---|---:|---:|---:|---:|---|
| (7531) Pecorelli | 3.337010 | 502/3 | 0.7784 | 0.0872 | 大振幅、结构明显；参考参与采用；优先完成模型和半周期证据检查 |
| (7558) Yurlov | 4.117011 | 388/3 | 0.1302 | 0.0359 | 较小振幅、散度也小；检查局部模型残差和跨夜形状后决定 |

(4479) Charlieparker 可作备用；当前 2.890465 h、1453 点/8 夜。但其模型前后半周差很小且有夜间残差偏移，不能仅凭双峰外形称为独立定解。

内部预览见 `audit/internal_selected_folds.png`。此图仅供挑选，不是论文成图。

### 附录候选池

首轮检查的 18 个编号：

```text
82547, 79589, 22542, 97776, 4479, 171725, 116513, 72918, 105186,
2175, 50292, 54005, 84768, 12148, 56658, 145572, 32707, 172339
```

再六个备选：

```text
30863, 9828, 21304, 11338, 23221, 140983
```

上述池仅是展示复核优先级，来自内部筛选 A、至少两夜、当前模型双极值、排除已知四个冲突及给定参考明显不相容，再按幅度/RMS 排序。末段振幅/RMS 已接近 1；不要认为列表本身意味着都应发表成“最好”的 24 幅。

79589 有明显按夜残差结构；82547 和22542等只有两夜，无法据此得到多折稳定性结论；97776 两半差异较小。根据实际证据替换或标注。四个已知混叠冲突 25745/19376/46082/5424 在解决前不进入可靠优秀示例集合。

最终正文两例与附录例子尽量不重复。正文可以都选清楚的采用解，无需沿用旧图“一个可靠、一个待定”的强制配对。附录如包含待定例子，逐面板或在分组图注中明确，不把两张图强制对应旧的12可靠/12待定。

将最终选择写入 `figure_selection.csv`，包含 role、panel_order、number、选择理由、状态；绘图脚本从这个清单读取，而不在多个脚本中分别手写名单。

## 5. 论文绘图：直接从 CSV 重画

### 5.1 风格参考

参考 `style_reference/lightcurve_reliable_old.png` 与 `style_reference/lightcurve_questionable_old.png`。保留数据点、误差棒、黑模型、反向星等轴和简洁浅网格的视觉语言。旧图的 P/2P 标题、旧误差和旧曲线数值不带入新图。

原 `plot_all_candidates_summary.py` 是 PIL 拼接 PNG，修改其中字体只改变外部标题，不能改变原坐标字或补回 errorbar。本轮新增独立 `plot_paper_lightcurves.py`，以最新结果/点表/模型为输入，不调用历史 PNG 裁切拼接。

### 5.2 每个面板内容

- x 轴 `Rotational phase`（整周期解释有支持时）或 `Phase`；所有面板统一 0–1。显示一个采用周期，不能重复复制半周期数据来制造双峰。
- y 轴在来源定义明确后使用合适的 `H (mag)`、波段约化星等或校正星等。未明确前内部预览用 `Magnitude (mag)` 并在内部说明保留原值；不能猜测 H 的公式或带名。
- 每个保留点都画真实 `mag_err` 的纵向 errorbar。不能用总体 RMS、分箱误差或周期误差替代。可把误差棒和散点分两层画，避免透明度同时使点看不清。
- 按 `observation_date` 分色，按日期排序；同目标不同图中的颜色映射相同。当前旧程序按 cycle 分色，不能把那些颜色直接叫作不同观测夜。
- `in_fit=False` 点采用浅灰叉号，并保留相应误差棒；图注写明为最终拟合排除点。不要写成 down-weighted，现有掩码是排除。
- 黑色 Fourier 曲线覆盖0–1，置于误差棒之上；不能为让曲线更顺而额外平滑、分箱替代模型或移动某夜数据。
- 标题第一行仅编号与短名称；第二行仅一个采用周期及新计算的不确定度（有时用非对称上下标）。APR/PSF/Kron、幅度、N、夜数可放简短角标或表中，不堆成很长标题。没有新误差时不显示伪造 ±。
- 若面板仍为 tentative，标题/角标明确写 `Tentative`；变量使用 candidate/adopted period 的合适含义。
- 显示范围覆盖科学数据和误差；不通过选择性 y 裁切、删点或额外按夜平移来让示例更好看。

### 5.3 排版与字号

以论文最终排版尺寸为准。已核对当前 `main.tex` 使用 `raa` 的 referee 模式，模板在该模式下 `textwidth=200mm`、`textheight=250mm`；非referee模式为145mm×210mm。绘图既要在当前审稿PDF可读，也要考虑最终缩至约145mm宽后的字号。下面是 Matplotlib 起始参数，需编译 PDF 后按实际缩放调整：

| 属性 | 正文两面板 | 附录12面板 |
|---|---|---|
| 布局 | 1行×2列 | 4行×3列 |
| 画布参考 | 约7.1×3.2 inch | 约7.1×8.4–9.0 inch，给图注留空间 |
| x/y标签 | 12 pt左右 | 11.5–12 pt左右 |
| 刻度 | 10.5–11.5 pt | 10–11 pt |
| 面板标题 | 11–12 pt | 10.5–11.5 pt |
| 数据点 | 约2–3 pt | 约1.8–2.5 pt |
| errorbar线宽 | 约0.55–0.8 pt | 约0.45–0.7 pt |
| errorbar透明度 | 约0.35–0.6，实际可辨 | 约0.3–0.55，按拥挤程度调整 |
| 模型线 | 约1.4–1.8 pt | 约1.2–1.6 pt |

关键是编译后最终字号和误差棒的可读性；缩到145mm宽时，刻度力争仍至少8pt、坐标标签约9pt及以上。不要把15英寸画布上的10pt字缩小一半后宣称“字体已经加大”。附录各面板仍保留必要的 x/y 标签及刻度，勿因 sharex/sharey 隐掉全部内部坐标。星等范围按各目标自适应，不强制所有目标同一 y 范围。

正文两例夜数少，可在面板中放紧凑日期图例。附录可用观测夜顺序颜色并在图注解释；完整日期/色映射保留在机器可读清单，不把十条日期挤进每个小面板。颜色区分不同夜，不承担可靠性等级含义。

输出矢量 PDF 和300–600 dpi PNG；字体嵌入 PDF。大量误差棒如导致文件过大，可仅栅格化数据 artist，保留坐标、字体和模型矢量，不删数据点。

建议文件名：

```text
figures/lightcurve_examples.pdf
figures/lightcurve_appendix_1.pdf
figures/lightcurve_appendix_2.pdf
```

若选18例单图，则 `lightcurve_appendix.pdf`。按作者给出的两种方案选一个定稿，不重复插入两套。

## 6. 全部97颗的附表

建议打印表的核心列：

```text
编号（必要时名称）、测光方法、N_fit、N_night、时间基线(h)、
采用周期及新误差(h)、模型幅度(mag)、RMS(mag)、最终状态
```

若版面需要，名称移到机器表，打印表保留编号；`P`与误差可合为一列。观测日期、参考值与出处、内部ABC、详细候选诊断等留在完整机器表。使用可续页表格及重复表头，不把97行压到一页微小字号中。

表注必须定义：

- 时间基线与分夜观测跨度不是同一量；
- `N_fit` 的掩码；
- 周期区间是本轮最终解的局部区间，缺失用 `--`；
- supported/tentative 的操作含义及参考辅助采用的标识；
- 对待定条目，列出的一个值是采用候选，不代表其它别名已被排除；
- 参考值如展示，来源名称为 JPL SBDB 或经确认的原始文献，不使用错误的 MPC 标签。

不再保留旧 `Model = P / 2P` 列。确认解只列一个最终自转周期。待定对象的主要备选值可留机器表/说明，不需要重新在97行打印表里同时堆 P 和2P。

## 7. 同步修改论文各处

| 位置 | 具体操作 |
|---|---|
| 摘要 | 删除旧24和12/12结果；先根据真实仪器来源描述光变示例，再以最终结果表给数量。可只写97个候选分析及精选示例，不强求宣传一个尚无依据的“可靠数量”。 |
| Introduction末段/文章结构 | 与最终数据来源一致；若点表仅为辅助仪器，准确写辅助数据上的周期分析示例。保留已改好的科学意义与Mini-SiTian/GOTTA区分。 |
| §2数据 | 用一次清楚说明交代光变数据的仪器、波段、日期和与GOTTA主样本的关系，日期不能套用主统计的2025年1–6月。 |
| §3.4 | 按实际流程重写输入、初搜、最终采用、拟合/误差及可靠性判断；明确每夜至少60个有效测光点的原始门槛。 |
| §4.3 | 从最终机器表统计；删除旧12/12、旧周期范围和中位数；正文展示两个明确采用例子。 |
| Fig.10 | 替换旧25745/51965裁图；使用新正文两例，图注准确说明误差棒、颜色、模型、灰点和周期含义。 |
| Table A.1 | 完整97源新表，确保表内数值和对应图完全相同。 |
| Fig.A.1/A.2 | 更新为两张精选12面板，或所选18面板方案；图注写selected examples，不能再说展示全部97源。 |
| Discussion/Conclusions | 与最终数量和数据来源一致；把结果放在workflow应用上下文，避免重复“不是完整周期普查”等限制句。 |
| 全文标记/交叉引用 | 所有新改内容蓝色加粗；清稿和标记稿编译，检查图表编号、断页和附表续页。 |

### 方法段的已知事实

原始批次启用了 `wide_search=true`：LS/PDM初搜下限1h，上限为该序列首尾基线；初搜峰按相对周期5%合并，一般最多3个，必要时额外保留>10h候选。FFT在原主流程作为辅助诊断计算，但最终候选来自LS/PDM；不应把FFT写成最终采用的决定条件。

后续 verification 是另一阶段：P0和2P0各±5%，以0.5/T频差合并谱峰，每窗口最多3个，局部细化后人工选择。把两个阶段逻辑说明白即可，无需把16k行历史代码和内部经验评分全部写入方法正文。

新的最终采用/误差步骤以本轮实际完成的计算为准；不要先写一个想要的方法，再保留不同实现产生的数值。

### 与仪器来源有关的措辞选择

97 个目标中只有27个编号见于已核对的GOTTA主样本；编号相同不证明拟合含GOTTA曝光。根据合作者补充：

- 若确实联合拟合：给出每个目标或至少总体各仪器实际参与点数、波段与零点处理；
- 若全为辅助望远镜：把光变段定位为共享数据处理框架/周期组件的辅助数据示例，删除“Prototype contributes additional epochs”等未经证实的具体贡献；
- 若只有部分目标联合：分别说明，不能把全97写成联合样本。

这一来源澄清只须在数据/方法交代一次，摘要、结果及结论使用一致名称。

## 8. 尚需合作者提供的最小信息

详见 `COLLABORATOR_CLARIFICATIONS_20261127.txt`。优先需要：

1. 实际仪器/波段及GOTTA曝光是否进入这些点表；尽量给每目标每夜或逐点来源索引。
2. H_*与corrected_epoch的生成公式、时间系统、光行时与几何/相位校正；已有上游脚本或短说明即可。
3. 仅对确实要借参考周期支撑采用的正文/附录例子，补已有参考原文或缓存里的ref/sigma/notes；无须新查全体目标。

最终ABC可保留内部溯源，不以补齐Streamlit工作台、SQLite和core模块为本轮前置条件。若准备发表自动ABC规则或127→97筛选比例，才需要相应完整选择记录；本轮建议直接使用实际97个候选样本及明确的最终状态。

拿到这些说明前，Codex仍可做逐点绘图预览、候选比较和表格生成。科学来源不能靠文件夹名或变量名猜测。

## 9. 交付内容和完成条件

建议交付：

1. 清稿源文件和PDF；累计蓝色加粗稿源文件和PDF；
2. 正文图及附录图的PDF/PNG；完整97源LaTeX表和CSV；
3. `paper_period_results.csv`、`figure_selection.csv`、修改过周期/模型的最终points/curves；
4. 独立、参数化的绘图及必要复核脚本、配置、依赖说明和实际运行命令；
5. 简明 `REVISION_LOG.md`：采用值变动、状态判定依据、尚待作者补充的实际信息；
6. 四个冲突源及展示对象的必要候选/误差诊断表。内部诊断不自动放进论文。

完成检查仅覆盖实际风险：

- 每个图题、模型、点相位、误差和附表来自同一最终结果；
- 97个唯一编号齐全，主文与附录例子数正确，无意外重复；
- 新周期未沿用旧误差；selected/ABC未被自动当成物理定解；
- 全部最终科学主张有明确来源；缺少元数据的部分留下清楚工作标记，不伪装最终投稿稿；
- 实际排版后的坐标字和errorbar可读，文字无遮挡、附表可续页；
- 标记稿保留此前蓝色粗体并覆盖本轮所有实际改动；剥除标记后的内容与清稿一致。

已有基线和mark脚本时继续使用；否则在现有累计标记稿上保留旧标记并追加本轮变化，核对清稿一致性。不要只相对昨天标蓝本轮几行而丢失原始累计变化，也不要因无法访问Git而阻塞全部科学工作。

保持本轮范围：无需重跑GOTTA1″关联/主统计，无需替合作者部署或执行`publish_sitian_1h.py`，无需上传GitHub。完成论文和必要数据产品后交作者审阅。

## 10. 方法和字段参考

- 合作者说明及源码：`input/period_delivery_20261127/`；源码定位见`code_review/`。
- 本轮独立复算：`audit/AUDIT_FINDINGS.md`与CSV明细。
- VanderPlas, J. T. 2018, Understanding the Lomb–Scargle Periodogram, ApJS, 236, 16, https://doi.org/10.3847/1538-4365/aab766 ；公开稿 https://arxiv.org/abs/1703.09824 。用于采样窗、谐波与别名解释。
- JPL SBDB字段官方定义：https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html 。`rot_per`为以h计的synodic rotation period；`condition_code`中的MPC U是轨道不确定度，不能当成光变质量。
- JPL SBDB物理参数字段：https://ssd-api.jpl.nasa.gov/doc/sbdb.html 。可携带原始ref、sigma与notes；本次原查询脚本未完整留存这些字段。

本说明中的候选名单和当前数值用于执行定位；最终论文数值由完成复核后的统一结果表生成。
