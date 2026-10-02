# WORKLOG

## 2026-10-02

- task: 核对本次 ZIP 与 RAA 系统送审 PDF，初始化 revise1。
- files_changed: 新建本目录；ZIP 内 20 个源文件/图表原样复制；新增核对脚本、manifest、comparison、字体兼容编译入口及项目记忆。
- commands_run: `git status` / branch / fetch / graph log；Python ZipFile/PdfReader；Tectonic 原样编译及 OT1 兼容编译；Poppler 页面渲染；Python 逐页文字与嵌入图像像素比对；视觉核对全部图表。
- key_findings: 系统 PDF 25 页含 2 页封面；论文为 23 页；23/23 页归一化文字一致，22/22 嵌入栅格图像像素一致；本次 ZIP 可作为正式送审底稿。
- compilation: 原样 Tectonic 因 TU/ptm 替换为默认字体变成 24 页；单独 OT1 入口恢复 Times 和 23 页，无需改变主稿。
- validation: 20/20 ZIP 成员逐字节一致；OT1 编译成功，无未定义引用/文献或 overfull；保留 underfull/lineno 警告说明。
- remaining_issues: 修改说明旧版本断言已纠正；本次未执行文字返修或科学统计重算。
- next_step: 后续在 revise1 上开展正式返修，保留原始 ZIP 和 proof 作为底稿证据。
