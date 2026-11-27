# SiTian 周期分析程序

本包包含数据分析源码及实际运行配置摘要。服务器运行时，批处理和重新计算使用已部署的 tfy 环境（NumPy、pandas、Astropy、SciPy、PyAstronomy、Matplotlib）；审核和最终导出使用 AstroPeriodReview 的 .venv、现有配置及审核数据库。原始数据和数据库按服务器路径读取。

- run_sitian_period_analysis.py — 按对象与测光方式准备清洗前后光变，调用单夜与多夜周期分析，汇总分级结果。
- sitian_wide_period.py — 设定初始宽范围搜索及 1 h 下限，记录谱候选并补充近长周期折叠图。
- prepare_sitian_verification.py — 围绕人工初选 P0 和 2P0 重算 LS/PDM，排序、局部细化、画折叠和前后半周期对照。
- audit_sitian_physical_periods.py — 按实际观测时刻比较七颗的固定候选、采样窗和逐夜留出 RMS，复用原傅里叶工具。
- export_sitian_final.py — 导出上一轮人工选定的 P0，并回查原候选指标、波段测光与实际参与夜次。
- export_sitian_verified_delivery.py — 读取当前工作台验证决策，导出完整 CSV 和逐颗折叠点表，并核对原验证图的 RMS 和相位缺口。
- publish_sitian_1h.py — 历史部署脚本，核对完整批次并替换 1 h 下限版本的周期目录。
- ui/sitian_verification_page.py — 工作台验证页，显示参考值、图和指标，保存人工选择与理由。
- upstream/peroid_ana_update.py — 原周期求解、稳健傅里叶拟合、单夜与多夜排名和质量筛选实现。
- upstream/plot_all_candidates_summary.py — 原候选折叠和误差扫描拼图。
- upstream/search_for_peroid_by_MPC.py — 查询 JPL SBDB 参考周期。历史文件字段名称含 MPC。
- run.json — 原批次参数、对象和脚本哈希。
- SHA256SUMS.txt — 当前压缩包内代码的校验值。

复现原周期批次：从工作台目录调用 tfy Python 运行 run_sitian_period_analysis.py <独立输出目录> --wide。上游模块从服务器 data_process_pipeline 读取；归档副本用于核对。
复现验证候选：使用 tfy Python 运行 prepare_sitian_verification.py <独立输出目录>；读取冻结的人工初选周期表。
导出验证定稿：使用工作台 .venv/bin/python 运行 export_sitian_verified_delivery.py <新输出目录>；读取当前审核人和批次的工作台审核记录。
