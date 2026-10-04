# WORKLOG

## 2026-10-04

- completed: 完成47项文字编辑、8张非光变图/3张统计表重算；21页PDF编译成功并逐页视觉检查；提供PDF、源码ZIP、HTML/Markdown详细对照和复现程序。
- author_decision: 用户已确认继续使用当前FITS，轨道来源标签不作为修改依据，正文以论文描述为准；此前来源核对问题已解决。
- final_validation: 原始FITS、作者/单位/致谢/基金/模板、Fig.2及全部LC图表不变；无undefined/overfull；LC完整联合数据仍待合作者。
- remaining: 仅光变科学结果待接入；HTML内容及内嵌图片做静态结构校验，自动浏览器因不支持file协议未做HTML截图，论文PDF已完成视觉核验。

- task: 用户授权按修改说明正式返修并建立 goal；完成所有可执行内容及详细对照。
- files_changed: 新增 scripts/rebuild_revision_products.py、rebuild_example_image.py、vendor 脚本快照及 analysis 审计数据；修改非光变图表中。
- commands_run: git status/branch/fetch/log；Python FITS 列及去重检查；1 arcsec 全样本重算；Astropy 本地太阳几何计算与独立参考系校验；新脚本 py_compile。
- key_findings: 56,230 条中有 463 条 separation > 1 arcsec；筛选后 55,767 次探测、15,957 个目标、73 夜、588 个天区；NEO/PHA 分别 75/17 个。径向 RMS=0.341770607 arcsec。
- root_cause: 历史 get_sun(t).transform_to('icrs') 将有限距离太阳坐标的原点变为太阳系质心，再和观测者方向比较，导致错误太阳距角中位数 90.16 deg。改用太阳减去地球及兴隆观测站位置的向量，保留观测者为顶点；新中位数 141.813349821 deg。
- validation: 30 个跨月、跨距角样本独立参考系检查最大差 0.003465 arcsec；无曝光-源/曝光-目标重复；球面 separation 与旧切平面算法差 < 0.000001 arcsec，不影响筛选成员；Fig.1 原31个关联中4个超阈值，保留27个及原4个放大目标。
- remaining_issues: 光变物理周期和图表等待合作者；已存 SBDB/Horizons 来源与作者本地增补实现的对应关系待核对，不伪造新的增补来源。
- next_step: 生成全套非光变图表、完成英文与引言/讨论修改、编译和逐项新旧对照。

## 2026-10-02

- task: 核对本次 ZIP 与 RAA 系统送审 PDF，初始化 revise1。
- files_changed: 新建本目录；ZIP 内 20 个源文件/图表原样复制；新增核对脚本、manifest、comparison、字体兼容编译入口及项目记忆。
- commands_run: `git status` / branch / fetch / graph log；Python ZipFile/PdfReader；Tectonic 原样编译及 OT1 兼容编译；Poppler 页面渲染；Python 逐页文字与嵌入图像像素比对；视觉核对全部图表。
- key_findings: 系统 PDF 25 页含 2 页封面；论文为 23 页；23/23 页归一化文字一致，22/22 嵌入栅格图像像素一致；本次 ZIP 可作为正式送审底稿。
- compilation: 原样 Tectonic 因 TU/ptm 替换为默认字体变成 24 页；单独 OT1 入口恢复 Times 和 23 页，无需改变主稿。
- validation: 20/20 ZIP 成员逐字节一致；OT1 编译成功，无未定义引用/文献或 overfull；保留 underfull/lineno 警告说明。
- remaining_issues: 修改说明旧版本断言已纠正；本次未执行文字返修或科学统计重算。
- next_step: 后续在 revise1 上开展正式返修，保留原始 ZIP 和 proof 作为底稿证据。
