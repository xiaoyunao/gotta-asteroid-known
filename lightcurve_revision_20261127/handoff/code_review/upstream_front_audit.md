# Upstream 前半段审查记录

审查日期：2026-11-27。输入根目录：`period_review_20261127/input/period_delivery_20261127/`。本记录供总审合并使用；输入数据、论文、GitHub 均未修改，未导入或执行带生产目录/网络/绘图副作用的原脚本。

## 范围与阅读方式

- `sitian_period_analysis_code/upstream/peroid_ana_update.py`：全文件 16,127 行，本代理负责 **1–8339**。逐段读取了全部可执行逻辑；重复历史版本以 AST 完全相同检查交叉确认，重点函数另按原始源码行核查。后半 8340–16127 由 `lightcurve_handoff` 审查。
- `sitian_period_analysis_code/upstream/search_for_peroid_by_MPC.py`：**1–131 全部**。
- 为判断活动路径，读了 `run_sitian_period_analysis.py` 全文、`run.json`、交付 README、合作者 `sitian_period_review_reply_20261127.md`；`sitian_wide_period.py` 的动态覆盖由后半代理完整核实。
- 原脚本包含多次同名定义和多个未调用历史版本。不能把搜到的某个 `2P`、KMeans、10 h 上限或旧单位错误直接当成当前结果生成方法。

## 实际调用链

`run_sitian_period_analysis.py:33–44,81–103`：导入 upstream，`wide=True` 时先执行 `configure_wide_search`，再调用 `period_analysis_main_2_valid_new_modified`，该活动主函数调用 **`phase_fold_and_plot_P_only`（2813–4113）**。本次 `run.json` 明确 `wide_search: true`。

后半代理已核实 wide 修改是 inspect→源码 replace→exec，确实覆盖了主函数内部候选选择，不只是替换全局搜索函数。故原始 LS 的 1–10 h、原始 PDM 的 1.2–12 h、原始 modified 仅成功单夜进入多夜等，不应直接写成当前 wide 结果的限制。

`run.json` 记录的 5 个源码 SHA256（run 脚本、upstream period、summary、SBDB 查询、wide 脚本）与此次交付文件 **全部一致**。这是源码来源可追溯的积极证据。

## 活动函数的准确方法

### 输入、时间与星等

`run_sitian_period_analysis.py:25–28,47–77`：

- Aper→`H_aperture`/`best_mag_err`；PSF→`H_PSF`/`MagErr_PSF`；Kron→`H_Kron`/`MagErr_Kron`。
- 输入已是 `results_final_corrected` 中 cleaned/recovered 表。本步骤只把 epoch、corrected_epoch、指定 H 列和误差转数值；要求前 3 项有限。
- 根据原 `epoch` 按 MJD 原点 `1858-11-17` 转日历日期分组，再按 corrected_epoch 排序。
- 输出 `JD_emit = corrected_epoch + 2400000.5`、`relative_jd_emit = corrected_epoch - min(corrected_epoch)`；单位仍是天。
- 非正或非有限误差置 NaN；这里没有重新计算 H、几何/相位改正、light-time correction，也没有传播这些改正的不确定度。
- 每晚至少 60 点是进入初始分析门槛。不能把文件列名本身当成已独立复核几何或时间改正的证据；原校正定义要由上游代码/元数据说明。

### Fourier 拟合及掩码

`phase_fold_and_plot_P_only.fourier_fit:2844–2998`：

- 从 day 转为 phase 时用 `period/24`（2835–2837），单位匹配。
- 有效输入要求 phase/mag 有限；提供误差时还要求误差有限且正（2852–2861）。
- 设计矩阵为常数项与 k 阶 sine/cosine，系数用 `1/sigma_mag^2` 加权线性最小二乘；无误差时单位权重（2870–2889）。
- 最多 5 轮 clipping；有误差时先标准化残差，按 MAD 估计散布，下限 1，做 3σ clipping（2899–2933）。每一轮至少保留一半是相对于该轮剩余点，不是相对于起始全部点。
- keep mask 按原有效点的索引更新（2960–2967），最终保留样本会重新拟合系数（2979–2992）。这已经避免了一些历史版本的过时系数/模糊坐标反查掩码问题。
- 返回 RMS 为最终保留点的非加权 RMS（2996）。

### Fourier 阶数

`auto_fourier_fit:3177–3298`：先 k=2 拟合得到固定 keep mask，再在该子样本上对 k=2…8 逐个无额外 clipping 拟合；`compute_bic:3137–3144` 使用

`n * log(RMS^2 + 1e-12) + (2*k+1) * log(n)`。

最后选择该分数最小的阶数，再对最初输入重新调用相应 k 的 clipping 拟合。因此“选阶时固定样本”已做到；但最终不同候选的 keep masks 仍可能不同，不能直接用各自清理后 RMS 充当同样样本上的候选似然比较。

### 初始周期局部细化及旧误差

`plot_chi2_period_scan:3633–3892`，调用处 3905–3924：

- 固定此前选定阶数，使用所有输入的有效点；每个试验周期用 `fourier_fit_fixed`，扫描中不做周期依赖 clipping。
- 从种子周期 ±5% 起步，每次增为 ±10%、±15%、±20%、±25%；每次 1001 个等周期格点。
- 寻找局部极小，选择**距种子最近的极小**，不是整个窗口的最低极小（该行为符合“局部 refinement”的定义）。一旦找到便停止扩大。
- 有 dy 时目标为加权 χ²，无 dy 时为原始 magnitude SSE；用最邻近跨过 minimum+1 的两边线性插值得误差。未找到交点保留 NaN，不强造误差。
- 最后折叠模型在 refined period 上重新 clipping；曲线用 500 点，振幅用 model 的 max−min（3926–3928）。

### 导出的旧 fit metrics 与图

`3939–3998`：RMS 用最终 keep points；χ²也用这些点和各自误差；dof = n_keep−(2k+1)；`n_points` 是最终拟合点数，`retention_ratio=n_keep/n_valid_initial`。`span_hr` 是输入首尾跨度，初始函数 `coverage_ratio=span_hr/P`，多夜时由实际主函数覆盖为各夜时间跨度之和/P（后半代理已确认）。

`4003–4020`：仅 scatter，没有 errorbar；按 `floor(time/P_day)` 的**旋转周期编号**着色，非日期。开头 `night_id=floor(time)` 并未用于最终绘图。纵轴 H，500 点黑色 Fourier 曲线，phase 0–1，反转 magnitude 轴。这些是原绘图真实实现，不能把拼图后面板描述为带误差棒或按夜着色。

## 对当前交付/后续 Codex 任务有意义的发现

### 1. 新最终周期的误差仍需独立给出；旧误差不能搬用

合作者已明确 verification 没有重新估计不确定度，这与代码职责吻合。旧 `P_err_low/high` 属于初始 refined period，不能加到不同的 verified period 后面；即使数字变化很小，也应由同一最终模型重新计算，或明确留空。

额外注意：旧扫描 `mag_err is None` 分支计算的是原始 SSE，却仍以 +1 作为“1σ”阈值。该阈值缺少噪声尺度，不是统计上的 Δχ²=1。若必要重分析包含无有效 dy 的对象，应显式定义/估计其噪声模型后重新做 likelihood profile，或通过有解释的 bootstrap 得出区间；不能把 SSE+1 继续命名成 formal 1σ。

还有模型口径区别：旧扫描用全体有效输入，而末尾 model/RMS 用重新 clipping 后样本。新不确定度分析需明确、固定评价样本及噪声模型，并把单峰内部的条件区间与 P/2P/daily alias 多峰的不确定性分开报告。

精确位置：`peroid_ana_update.py:3633–3892,3911–3924,3939–3963`。

### 2. 必要重分析不要原样继承旧 BIC 选阶公式

拟合系数使用 1/σ² 权重，但选择 k 的分数是**非加权 RMS**构造的 BIC。对于异方差、已知测光误差的 Gaussian likelihood，这两者不对应同一个目标函数；它可能改变所选阶数，从而改变局部 minimum、曲线结构和振幅。

Codex 若重做七个疑难对象或最终 uncertainty：在相同点集上使用与误差模型一致的 χ²/log-likelihood，加正确参数数目惩罚；或者把 k=2,3,4 的敏感性并列报告。应以具体诊断结果决定是否扩大到更多目标。当前这条是经源码确认的方法风险，尚未量化为“哪些最终周期已经因此错误”。

精确位置：`3073–3144,3177–3298`。新 verification 采用旧选定阶数时，也继承了该阶数选择的来历；仅重新画图不用改选阶。

### 3. H / corrected time 的物理定义存在上游证据边界

本包能核查既有列如何被使用；本代理范围内没有 H 转换/光行时修正函数。新图 y label 应根据上游公式确认是 H、reduced magnitude，还是某参考几何下的 corrected magnitude，并注明 passband；不能仅为了旧样式沿用未经确认的 H。时间原点、时标和 corrected_epoch 所代表的发射/到达时间也应在最终方法/README 中说清。

这不是要求重新跑全部上游校正；先从现有 pipeline 元数据把定义补齐，再判断有无实际计算矛盾。

精确位置：`run_sitian_period_analysis.py:25–28,58–75`。

### 4. 外部周期字段应准确标为 SBDB，当前 U 不是可用的光变质量证据

`search_for_peroid_by_MPC.py:70–125` 实际使用 `astroquery.jplsbdb.SBDB.query(...,phys=True)`。`query_period_by_number_H:105–121` 仅返回 rot_per、phys.get('U')、H；没有保留周期参考出处、sigma 或 notes。

官方 JPL 文档把 rot_per 定义为以 h 为单位的 synodic rotation period；SBDB physical-parameter API 提供 ref/sigma/notes。MPC 的 U 在 SBDB 轨道字段 condition_code，含义为轨道不确定度；不能把它等同于 LCDB 光变质量码。当前 `phys.get('U')` 不构成对参考周期可靠性的确认。

只需准确记录已有 SBDB 对照的来源与可用质量信息，不建议借此自动增加整个 LCDB 查询工程。对于文中比较非常接近的周期，还应避免默认观测条件不同的 synodic periods 可以无限精度一一对应。

官方核对（只读文档，没有重新在线查询目标）：

- https://ssd-api.jpl.nasa.gov/doc/sbdb.html （Physical Parameters section）
- https://ssd-api.jpl.nasa.gov/doc/sbdb_filter.html （rot_per、condition_code）
- https://astroquery.readthedocs.io/en/stable/_modules/astroquery/jplsbdb/core.html （原服务解析）

### 5. 旧风格应重绘新数据，而不是套用历史图像

当前生产 P_only 图没有误差棒，颜色是 cycles。新图按用户要求添加真实 mag_err 的 errorbar、统一字体/线宽/版式，可选固定日期颜色且明确图注。应从最终 points/curves CSV 读取相位、period、model、fit flags；不要从历史 P/2P png 截取小图，也不要用旧 title 中的误差值装饰新的 verified period。

## 已排除的误报

- `phase_fold_and_plot` 746–1237 被 1602–2810 同名定义覆盖；两者都不是本次主路径。
- `choose_best_period_ori` 按外部参考选周期（582–651），但新版 `choose_best_period` 不用该参考；更重要的是此次实际候选路径由 modified + wide + verification 决定，不能用旧函数证明新选择“自动抄 SBDB”。手工界面可见参考造成非盲审查，是合作者已承认的另一回事。
- 旧 `_2P` / `_2P_new` / `_2P_new_corrected` 内的天/小时比较、旧曲率误差、旧95−5%振幅、启发式 double-peak probability，不用于此次 P_only 调用，不能当成现交付数值错误。
- 用户要求单个最终周期展示并不等于“对任意 P 乘二”；P_only 函数本身不凭两峰条件确定物理自转周期。最终物理判定仍需实际数据区分谐波和混叠。

## 低优先级代码边界（不宜占正文审查重点）

- 无误差 clipping 的应急保留分支 `n_keep=len(keep)//1.5` 会成为浮点切片索引（2942–2948）；目前没有证据该分支影响已交付97对象。若新分析触及无误差异常对象，转换为 int 并测试即可。
- `auto_fourier_fit` 的 keep mask 相对有效输入构造，却直接用于原 mag_err 数组（3204–3208）；调用者目前以全部误差有效才传入的方法避免大部分长度错位。新通用复算器应先统一有效点过滤，保留稳定 point_id。
- `query_asteroid_radec` 位于另一函数路径，未参与本次周期生成；不把其中座标格式化风险外推为光变结果错误。

