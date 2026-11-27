# GOTTA 光变修订交接包 — 2026-11-27

这是本轮审核、输入数据和下一步Codex执行材料。尚未生成新的最终论文图，也没有重新判定全体目标的物理周期。

## 给Codex的入口

先阅读 `CODEX_LIGHTCURVE_TASK_20261127.md`，按其中的范围完成论文光变更新。该文件已写明数据结构、周期复核的具体对象和方法、误差估计、候选选图、errorbar与字号、全97源附表、稿件同步修改、累计蓝色加粗和验证要求。不推送GitHub，不写审稿回复。

可直接粘贴：

> 请解压此包，先读 CODEX_LIGHTCURVE_TASK_20261127.md 和 PERIOD_DELIVERY_REVIEW_20261127.md，然后按任务执行。以 manuscript_previous/GOTTA_revision_20261126_source.zip 中的最新工作稿为基础，保留此前非光变修改和累计蓝色加粗。新输入已展开在 input/period_delivery_20261127/。先处理必要的周期和误差问题，再从实际点表重画正文两例及有限附录图，附表包含全部97源。只对当前资料确实无法确定的仪器、波段和上游校正保留待作者补充项，其他可完成工作继续做。不推送GitHub，不生成cover letter。

## 文件

| 路径 | 内容 |
|---|---|
| `CODEX_LIGHTCURVE_TASK_20261127.md` | 可直接执行的详细任务书 |
| `PERIOD_DELIVERY_REVIEW_20261127.md` | 全部审核结论及文章修改方案 |
| `COLLABORATOR_CLARIFICATIONS_20261127.txt` | 可直接转发合作者的简短补充要求 |
| `input/period_delivery_20261127/` | 已逐层解压的原始说明、总表、点表、模型和源码 |
| `original_delivery/period_delivery_20261127.zip` | 本次用户上传的原始ZIP，字节保持不变 |
| `audit/` | 独立数值复算脚本、3232项检查、按夜诊断、候选排序、内部预览 |
| `code_review/` | 原长程序前后半及绘图代码的完整审阅记录 |
| `style_reference/` | 旧论文两张光变图，只供风格参考 |
| `manuscript_previous/GOTTA_revision_20261126_source.zip` | 昨日最新工作稿，包括clean_source、累计标记稿及已核对主样本 |
| `MANIFEST.sha256` | 本包其余文件的SHA256，可供溯源 |

原始输入没有改写；新审核产品单独存放。`audit/internal_selected_folds.png`只是按交付周期画出的内部诊断，不是最终论文图，也不证明目标已定解。

## 数据一览

97个目标，97份点表和97份模型曲线；44,345个已清洗点，其中44,111个进入现有最终拟合。A/B/C为59/12/26，多夜/单夜为69/28。selected是人工槽位选择状态；新周期没有对应的新误差，不能照搬旧P_err。

四个优先冲突目标：25745、19376、46082、5424。正文暂定优先候选：7531、7558，需完成适当最后复核。附录候选清单仅用于检查优先级，不能当成24个已确认周期。

## 可复现审核

已有审核全部通过；如需在新环境复现，安装NumPy、pandas即可运行数值脚本，预览另需Matplotlib。以下命令在交接包根目录运行：

```bash
python audit/audit_delivery.py --input input/period_delivery_20261127 --output audit_recheck
```

如果还要重现GOTTA编号交集，先解压旧论文包，再按脚本的 `--gotta-mask` 参数提供其中 `analysis/selection_mask.csv.gz`。该交集不能证明同一曝光进入光变拟合。

不要运行原服务器发布脚本；绘图及本轮定向分析不需要重建Web工作台、改写服务器目录或查询全体目标的外部周期。
