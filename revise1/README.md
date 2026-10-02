# RAA-2026-0492 revise1

本目录是正式返修的工作底稿，初始化日期为 2026-10-02。
已确认本次提供的 ZIP 与期刊系统导出的送审 PDF 属于同一稿件版本。
当前 `main.tex`、模板、图件、表格均原样来自 ZIP，尚未进行正文或科学结果修改。

## 版本核对结果

- 系统 PDF 共 25 页：前 2 页为投稿信息，后 23 页为论文。
- ZIP 重编稿共 23 页。移除系统水印/页眉行号、编译日期/文件名，统一空白及姓名重音编码后，23/23 页的文字逐页完全相同；比较保留大小写、数字、标点、正负号和连字符。
- 对应稿件页面中 22/22 个嵌入栅格图像的尺寸及 RGB 像素 SHA-256 完全相同。
- 已并排查看标题/作者、引言、全部 Fig. 1–10、Fig. A.1–A.2、Table 1–3、Table A.1 和参考文献页面；图件内容和布局一致。
- `solar elongation = 90.16 deg`、本地几何量计算、1 arcsec 关联半径、56,230 次检测及 16,053 个目标均对应送审版。
- PDF 文件字节并不相同：系统版包含封面、水印、行号等；编译元数据和 PDF 引擎也不同。

`reference/CODEX_REVISION_BRIEF.md` 第 0.1 节关于本次 ZIP 不对应正式送审稿的判断不适用于本次收到的文件。该说明按原样保存供后续返修参考，以实际核对结果为准。本次只完成版本核对和返修目录初始化，未自动执行说明中的全文修改、统计重算或光变任务。

## 文件结构

- `main.tex`、`raa.cls`、`raa.bst`、`figures/`、`tables/`：可编辑工作副本，初始内容与 ZIP 全部 20 个成员逐字节一致。
- `reference/`：原始 ZIP、系统 proof、修改说明的完整副本，本地保留且忽略 git。
- `audit/baseline_manifest.json`：原始 ZIP 和各成员 SHA-256。
- `audit/comparison.json`：逐页文字、图像像素及工作副本校验结果。
- `audit/compare_baseline.py`：可复现版本比对脚本。
- `compile_local.tex`：Tectonic 字体兼容入口，不改变 `main.tex`。
- `build/baseline.pdf`、`build/baseline.log`：初始化时生成的核对用 PDF 和日志，本地保留且忽略 git；不是返修完成稿。
- `WORKLOG.md`、`PLAN.md`：本轮工作记录和执行计划。

## 本地编译与核对

在本目录运行：

```bash
mkdir -p build
tectonic --keep-logs --keep-intermediates --outdir build compile_local.tex
/Users/yunaoxiao/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 audit/compare_baseline.py \
  --proof reference/RAA-2026-0492_Proof_hi.pdf \
  --compiled build/compile_local.pdf \
  --zip reference/GOTTA_Prototype__Known_Asteroid_Extraction_and_Statistical_Performance_Evaluation.zip \
  --source . --output audit/comparison-rerun.json
```

原稿头部注明 XeLaTeX，但在本机直接用 Tectonic 编译会出现 `TU/ptm` 字体替换并变为 24 页。独立入口指定 `OT1` 后恢复 Times 排版和 23 页分页；未改论文或模板文件。核对用编译成功，无未定义引用/文献或 overfull；仍有原有 underfull 和 `lineno.sty` 编码警告。

比对脚本使用已有 bundled Python 的 `pypdf` 和 Pillow。开始实质返修后，工作副本自然不再与原始 ZIP 相同；原始 ZIP、manifest 和本次核对记录用于追溯底稿。
