# 历史索引与Git恢复入口

本目录只供历史追溯。现行开发依据见[docs导航](../docs/README.md)，恢复开发见[交接](../docs/development/README.md)。归档33份，其中复用材料12份；91份清理候选仅在满足承接与依赖条件后从工作树清理。实际结果及暂停原因以[逐文件清单](cleanup-manifest-2026-12-03.json)为准。

## 恢复方式与原文链接

原受控历史仓库保存三个提交07d783d → 8104109 → 7306bd9，整理前附注标签pre-cleanup-baseline指向07d783da821be45852256772d6fe813da7580d0f。本公开仓库从新开发基线开始，不含这些提交或标签，不能在本目录直接用旧标签恢复。

需要历史时，向保管人提供下表原路径或D编号，从受控本地完整存档或网盘快照按相应版本取回至独立受控目录。仅在保管人管理的受控历史仓库中，可只读执行 `git show 'pre-cleanup-baseline:原相对路径'`；二进制使用支持二进制的导出方式。不要在公开仓库执行旧标签restore，也不要复制旧.git或把历史原件未经检查重新加入公开候选。网盘入口／实际保管人仍待私下落实，不宣称已可取回。

归档文件按原路径语境保留历史链接；下表的“恢复”均指上述受控来源，不是公开仓库承诺。外部附件或旧环境缺失继续如实记录。完整复现实验需独立受控副本、原条件与获准资源，归档脚本不是当前测试套件。

本目录保留原始证据的公开副本。7份路径脱敏材料及两份Word元数据处理均见[公开副本差异清单](public-baseline-manifest-2026-12-04.json)，原件留在受控存档；原[清理清单](cleanup-manifest-2026-12-03.json)中的哈希属于当时原件，不能用于断言当前脱敏副本字节相同。

## 归档原件

| 编号 | 原相对路径与当前文件 | 保留理由／影响 |
|---|---|---|
| A001 | 原路径：`docs/architecture/response-r1.md`；[归档原件](docs/architecture/response-r1.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A002 | 原路径：`docs/architecture/response-r2.md`；[归档原件](docs/architecture/response-r2.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A003 | 原路径：`docs/architecture/response-r3.md`；[归档原件](docs/architecture/response-r3.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A004 | 原路径：`docs/architecture/response-r4.md`；[归档公开副本](docs/architecture/response-r4.md) | 架构评审、回应、处置及定版证据；原件在受控存档保留；本公开副本有已登记的最小脱敏，哈希不同，现行引用改向此位置 |
| A005 | 原路径：`docs/architecture/response-r5.md`；[归档原件](docs/architecture/response-r5.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A006 | 原路径：`docs/architecture/review-r1.md`；[归档原件](docs/architecture/review-r1.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A007 | 原路径：`docs/architecture/review-r2.md`；[归档原件](docs/architecture/review-r2.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A008 | 原路径：`docs/architecture/review-r3.md`；[归档原件](docs/architecture/review-r3.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A009 | 原路径：`docs/architecture/review-r4.md`；[归档原件](docs/architecture/review-r4.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A010 | 原路径：`docs/architecture/review-r5.md`；[归档原件](docs/architecture/review-r5.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A011 | 原路径：`docs/architecture/review1.md`；[归档公开副本](docs/architecture/review1.md) | 架构评审、回应、处置及定版证据；原件在受控存档保留；本公开副本有已登记的最小脱敏，哈希不同，现行引用改向此位置 |
| A012 | 原路径：`docs/architecture/v0-assessment.md`；[归档原件](docs/architecture/v0-assessment.md) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A013 | 原路径：`docs/architecture/v6重构修订说明.md`；[归档公开副本](docs/architecture/v6重构修订说明.md) | 架构评审、回应、处置及定版证据；原件在受控存档保留；本公开副本有已登记的最小脱敏，哈希不同，现行引用改向此位置 |
| A014 | 原路径：`docs/architecture/知行外语U01-U08待确认技术问题解决方案_修订版.docx`；[归档原件](docs/architecture/知行外语U01-U08待确认技术问题解决方案_修订版.docx) | 架构评审、回应、处置及定版证据；历史原文不改写；原文哈希不变，现行引用改向此位置 |
| A015 | 原路径：`交付成果/Annotate功能复用评估报告_2026-11-15.md`；[归档公开副本](交付成果/Annotate功能复用评估报告_2026-11-15.md) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |
| A016 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/behavior-results.json`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/behavior-results.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A017 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/behavior_checks.py`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/behavior_checks.py) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A018 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/environment.json`；[归档公开副本](交付成果/Annotate复用评估证据_2026-11-15/environment.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |
| A019 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/frontend-results.json`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/frontend-results.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A020 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/frontend_checks.mjs`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/frontend_checks.mjs) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A021 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/process-restart-results.json`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/process-restart-results.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A022 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/process_restart_check.py`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/process_restart_check.py) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A023 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/python-resolved-requirements.txt`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/python-resolved-requirements.txt) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A024 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/source_hashes_before.json`；[归档原件](交付成果/Annotate复用评估证据_2026-11-15/source_hashes_before.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原文哈希不变，现行引用改向此位置 |
| A025 | 原路径：`交付成果/Annotate复用评估证据_2026-11-15/static-inventory.json`；[归档公开副本](交付成果/Annotate复用评估证据_2026-11-15/static-inventory.json) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |
| A026 | 原路径：`交付成果/Annotate复用验证记录_2026-11-15.md`；[归档公开副本](交付成果/Annotate复用验证记录_2026-11-15.md) | 独立复用结论、行为结果或必要复验证据；仅历史参考，不能代替新项目验收；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |
| A027 | 原路径：`交付成果/知行外语_U03_基础服务与语言资源选型解决方案_v1.7_2026-11-24.md`；[归档原件](交付成果/知行外语_U03_基础服务与语言资源选型解决方案_v1.7_2026-11-24.md) | 独立技术与生命周期确认；现行细则已承接，保留原文追溯；原文哈希不变，现行引用改向此位置 |
| A028 | 原路径：`交付成果/知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.7_2026-11-24.md`；[归档原件](交付成果/知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.7_2026-11-24.md) | 独立技术与生命周期确认；现行细则已承接，保留原文追溯；原文哈希不变，现行引用改向此位置 |
| A029 | 原路径：`交付成果/知行外语_v3.4_决策与同步记录_2026-11-22.md`；[归档原件](交付成果/知行外语_v3.4_决策与同步记录_2026-11-22.md) | 人工决定及范围变化的独立追溯；原文哈希不变，现行引用改向此位置 |
| A030 | 原路径：`交付成果/知行外语_v3.5_决策与同步记录_2026-11-24.md`；[归档原件](交付成果/知行外语_v3.5_决策与同步记录_2026-11-24.md) | 人工决定及范围变化的独立追溯；原文哈希不变，现行引用改向此位置 |
| A031 | 原路径：`交付成果/迁移前评估_2026-12-02/01—12覆盖与差异矩阵.md`；[归档原件](交付成果/迁移前评估_2026-12-02/01—12覆盖与差异矩阵.md) | 正式规范与架构覆盖的历史差异矩阵；原文哈希不变，现行引用改向此位置 |
| A032 | 原路径：`老师的指导和建议/11月3号与老师的谈话总结.docx`；[归档公开副本](老师的指导和建议/11月3号与老师的谈话总结.docx) | 独立教师反馈与定稿输入；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |
| A033 | 原路径：`老师的指导和建议/11月8号老师建议.docx`；[归档公开副本](老师的指导和建议/11月8号老师建议.docx) | 独立教师反馈与定稿输入；原件哈希留在历史清单，本公开副本哈希不同，现行引用改向此位置 |

## 仅由Git历史保存的候选

下列每项均从标签按原路径恢复；无批准之外的删除。依赖／信息承接失败则原位保留并在逐文件清单注明。当前文档链接改向现行规范或本索引，历史报告保持原文。

<a id="d001"></a>

- D001 `02_智语课堂/02_智语课堂/05_所依托项目_Annotate语笺/03_程序源码与GitHub/源码校验清单.json`：下载时旧快照已失效；本次SHA清单替代当前完整性用途，来源url及交接保留。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/05_所依托项目_Annotate语笺/03_程序源码与GitHub/源码校验清单.json`。

<a id="d002"></a>

- D002 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/brand/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/brand/.gitkeep`。

<a id="d003"></a>

- D003 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/demo/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/demo/.gitkeep`。

<a id="d004"></a>

- D004 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/references/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/references/.gitkeep`。

<a id="d005"></a>

- D005 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/ui/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/ui/.gitkeep`。

<a id="d006"></a>

- D006 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/deliverables/asset-packs/zhiyu-classroom-visual-assets-pack_v1.zip`：15份成员与独立图片逐字节一致；保留全部独立图片。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/deliverables/asset-packs/zhiyu-classroom-visual-assets-pack_v1.zip`。

<a id="d007"></a>

- D007 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/api/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/api/.gitkeep`。

<a id="d008"></a>

- D008 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/mock-data/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/mock-data/.gitkeep`。

<a id="d009"></a>

- D009 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/schemas/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/schemas/.gitkeep`。

<a id="d010"></a>

- D010 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/services/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/app/services/.gitkeep`。

<a id="d011"></a>

- D011 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/scripts/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/scripts/.gitkeep`。

<a id="d012"></a>

- D012 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/tests/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/tests/.gitkeep`。

<a id="d013"></a>

- D013 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/assets/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/assets/.gitkeep`。

<a id="d014"></a>

- D014 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/public/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/public/.gitkeep`。

<a id="d015"></a>

- D015 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/src/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/src/.gitkeep`。

<a id="d016"></a>

- D016 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/scripts/maintenance/.gitkeep`：仅空骨架或非空目录重复占位；无运行依赖；清理不要求保留空目录。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/scripts/maintenance/.gitkeep`。

<a id="d017"></a>

- D017 `02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/源码校验清单.json`：下载时旧快照已失效；本次SHA清单替代当前完整性用途，来源url及交接保留。恢复：`pre-cleanup-baseline:02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/源码校验清单.json`。

<a id="d018"></a>

- D018 `Annotate/Dockerfile`：旧路径COPY失效；Compose实际使用backend及frontend各自Dockerfile。恢复：`pre-cleanup-baseline:Annotate/Dockerfile`。

<a id="d019"></a>

- D019 `Annotate/frontend/README.md`：与Annotate/README.md字节相同；开发说明从根入口读取。恢复：`pre-cleanup-baseline:Annotate/frontend/README.md`。

<a id="d020"></a>

- D020 `Annotate/pretty_print.py`：旧上传接口调试脚本失效；现行代码无调用；test.txt与test.txtpip保留。恢复：`pre-cleanup-baseline:Annotate/pretty_print.py`。

<a id="d021"></a>

- D021 `docs/architecture/constraints.md`：旧约束或过时文件树／入口由constraints1、docs导航及RU台账替代。恢复：`pre-cleanup-baseline:docs/architecture/constraints.md`。

<a id="d022"></a>

- D022 `docs/architecture/file-tree.txt`：旧约束或过时文件树／入口由constraints1、docs导航及RU台账替代。恢复：`pre-cleanup-baseline:docs/architecture/file-tree.txt`。

<a id="d023"></a>

- D023 `docs/architecture/key-files.md`：旧约束或过时文件树／入口由constraints1、docs导航及RU台账替代。恢复：`pre-cleanup-baseline:docs/architecture/key-files.md`。

<a id="d024"></a>

- D024 `docs/architecture/v0.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v0.md`。

<a id="d025"></a>

- D025 `docs/architecture/v1.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v1.md`。

<a id="d026"></a>

- D026 `docs/architecture/v2.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v2.md`。

<a id="d027"></a>

- D027 `docs/architecture/v3.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v3.md`。

<a id="d028"></a>

- D028 `docs/architecture/v4.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v4.md`。

<a id="d029"></a>

- D029 `docs/architecture/v5.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v5.md`。

<a id="d030"></a>

- D030 `docs/architecture/v6.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/architecture/v6.md`。

<a id="d031"></a>

- D031 `docs/requirements/requirements-v1.0.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/requirements/requirements-v1.0.md`。

<a id="d032"></a>

- D032 `docs/requirements/requirements-v1.1.md`：旧版已由正式需求／架构完整承接；历轮结论及语义映射另存，不作日常入口。恢复：`pre-cleanup-baseline:docs/requirements/requirements-v1.1.md`。

<a id="d033"></a>

- D033 `临时验证/U03_U05_2026-11-17/prepare.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/U03_U05_2026-11-17/prepare.py`。

<a id="d034"></a>

- D034 `临时验证/U03_U05_2026-11-17/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/U03_U05_2026-11-17/verify.py`。

<a id="d035"></a>

- D035 `临时验证/v3.4文档同步/delivery_manifest.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/delivery_manifest.json`。

<a id="d036"></a>

- D036 `临时验证/v3.4文档同步/prepare_snapshot.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/prepare_snapshot.py`。

<a id="d037"></a>

- D037 `临时验证/v3.4文档同步/protected_before.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/protected_before.json`。

<a id="d038"></a>

- D038 `临时验证/v3.4文档同步/update_root_docs.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/update_root_docs.py`。

<a id="d039"></a>

- D039 `临时验证/v3.4文档同步/verification.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/verification.json`。

<a id="d040"></a>

- D040 `临时验证/v3.4文档同步/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/v3.4文档同步/verify.py`。

<a id="d041"></a>

- D041 `临时验证/云服务器选型同步/delivery_manifest.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/云服务器选型同步/delivery_manifest.json`。

<a id="d042"></a>

- D042 `临时验证/云服务器选型同步/diff_summary.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/云服务器选型同步/diff_summary.json`。

<a id="d043"></a>

- D043 `临时验证/云服务器选型同步/protected_before.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/云服务器选型同步/protected_before.json`。

<a id="d044"></a>

- D044 `临时验证/云服务器选型同步/verification.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/云服务器选型同步/verification.json`。

<a id="d045"></a>

- D045 `临时验证/云服务器选型同步/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/云服务器选型同步/verify.py`。

<a id="d046"></a>

- D046 `临时验证/基线v3.1_2026-11-17/edit.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.1_2026-11-17/edit.py`。

<a id="d047"></a>

- D047 `临时验证/基线v3.1_2026-11-17/prepare.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.1_2026-11-17/prepare.py`。

<a id="d048"></a>

- D048 `临时验证/基线v3.1_2026-11-17/refine.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.1_2026-11-17/refine.py`。

<a id="d049"></a>

- D049 `临时验证/基线v3.1_2026-11-17/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.1_2026-11-17/verify.py`。

<a id="d050"></a>

- D050 `临时验证/基线v3.2_2026-11-18/refine.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.2_2026-11-18/refine.py`。

<a id="d051"></a>

- D051 `临时验证/基线v3.2_2026-11-18/update.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.2_2026-11-18/update.py`。

<a id="d052"></a>

- D052 `临时验证/基线v3.2_2026-11-18/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.2_2026-11-18/verify.py`。

<a id="d053"></a>

- D053 `临时验证/基线v3.3_2026-11-21/delivery_manifest.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/delivery_manifest.json`。

<a id="d054"></a>

- D054 `临时验证/基线v3.3_2026-11-21/finalize.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/finalize.py`。

<a id="d055"></a>

- D055 `临时验证/基线v3.3_2026-11-21/prepare.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/prepare.py`。

<a id="d056"></a>

- D056 `临时验证/基线v3.3_2026-11-21/snapshot_manifest.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/snapshot_manifest.json`。

<a id="d057"></a>

- D057 `临时验证/基线v3.3_2026-11-21/update.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/update.py`。

<a id="d058"></a>

- D058 `临时验证/基线v3.3_2026-11-21/update_api.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/update_api.py`。

<a id="d059"></a>

- D059 `临时验证/基线v3.3_2026-11-21/verification.json`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/verification.json`。

<a id="d060"></a>

- D060 `临时验证/基线v3.3_2026-11-21/verify.py`：旧同步中间稿、重复快照或静态验证产物；有效要求已由现行规范承接。恢复：`pre-cleanup-baseline:临时验证/基线v3.3_2026-11-21/verify.py`。

<a id="d061"></a>

- D061 `交付成果/Annotate复用结论摘要_2026-11-16.md`：RU台账及评估报告已完整承接；不再并行维护摘要。恢复：`pre-cleanup-baseline:交付成果/Annotate复用结论摘要_2026-11-16.md`。

<a id="d062"></a>

- D062 `交付成果/Annotate复用评估证据_2026-11-15/backend-install-network.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/backend-install-network.log`。

<a id="d063"></a>

- D063 `交付成果/Annotate复用评估证据_2026-11-15/backend-install.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/backend-install.log`。

<a id="d064"></a>

- D064 `交付成果/Annotate复用评估证据_2026-11-15/backend-startup-original.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/backend-startup-original.log`。

<a id="d065"></a>

- D065 `交付成果/Annotate复用评估证据_2026-11-15/behavior-checks.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/behavior-checks.log`。

<a id="d066"></a>

- D066 `交付成果/Annotate复用评估证据_2026-11-15/build_validation_record.py`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/build_validation_record.py`。

<a id="d067"></a>

- D067 `交付成果/Annotate复用评估证据_2026-11-15/frontend-build.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/frontend-build.log`。

<a id="d068"></a>

- D068 `交付成果/Annotate复用评估证据_2026-11-15/frontend-checks.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/frontend-checks.log`。

<a id="d069"></a>

- D069 `交付成果/Annotate复用评估证据_2026-11-15/frontend-differences.diff`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/frontend-differences.diff`。

<a id="d070"></a>

- D070 `交付成果/Annotate复用评估证据_2026-11-15/frontend-install-network.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/frontend-install-network.log`。

<a id="d071"></a>

- D071 `交付成果/Annotate复用评估证据_2026-11-15/frontend-install.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/frontend-install.log`。

<a id="d072"></a>

- D072 `交付成果/Annotate复用评估证据_2026-11-15/process-restart.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/process-restart.log`。

<a id="d073"></a>

- D073 `交付成果/Annotate复用评估证据_2026-11-15/root-frontend-build-host.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/root-frontend-build-host.log`。

<a id="d074"></a>

- D074 `交付成果/Annotate复用评估证据_2026-11-15/root-frontend-build.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/root-frontend-build.log`。

<a id="d075"></a>

- D075 `交付成果/Annotate复用评估证据_2026-11-15/root-frontend-install.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/root-frontend-install.log`。

<a id="d076"></a>

- D076 `交付成果/Annotate复用评估证据_2026-11-15/setup_audit.py`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/setup_audit.py`。

<a id="d077"></a>

- D077 `交付成果/Annotate复用评估证据_2026-11-15/source_integrity_after.json`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/source_integrity_after.json`。

<a id="d078"></a>

- D078 `交付成果/Annotate复用评估证据_2026-11-15/spacy-model-install.log`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/spacy-model-install.log`。

<a id="d079"></a>

- D079 `交付成果/Annotate复用评估证据_2026-11-15/startup_probe.py`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/startup_probe.py`。

<a id="d080"></a>

- D080 `交付成果/Annotate复用评估证据_2026-11-15/static_inventory.py`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/static_inventory.py`。

<a id="d081"></a>

- D081 `交付成果/Annotate复用评估证据_2026-11-15/verification-summary.json`：复用评估的重复日志／临时脚本／派生产物；报告、结果、环境、源哈希与核心验证脚本12份归档；全量重现从基线恢复。恢复：`pre-cleanup-baseline:交付成果/Annotate复用评估证据_2026-11-15/verification-summary.json`。

<a id="d082"></a>

- D082 `交付成果/知行外语_U03_基础服务与语言资源选型解决方案_v1.6_2026-11-22.md`：U03／U05已由v1.7及本次现行规范承接；旧范围调整由决策记录追溯。恢复：`pre-cleanup-baseline:交付成果/知行外语_U03_基础服务与语言资源选型解决方案_v1.6_2026-11-22.md`。

<a id="d083"></a>

- D083 `交付成果/知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.6_2026-11-22.md`：U03／U05已由v1.7及本次现行规范承接；旧范围调整由决策记录追溯。恢复：`pre-cleanup-baseline:交付成果/知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.6_2026-11-22.md`。

<a id="d084"></a>

- D084 `交付成果/知行外语_工程化需求基线_v3.4_2026-11-22.md`：旧全量需求已纳入v1.2；各次独立决定记录归档。恢复：`pre-cleanup-baseline:交付成果/知行外语_工程化需求基线_v3.4_2026-11-22.md`。

<a id="d085"></a>

- D085 `交付成果/知行外语_工程化需求基线_v3.5_2026-11-24.md`：旧全量需求已纳入v1.2；各次独立决定记录归档。恢复：`pre-cleanup-baseline:交付成果/知行外语_工程化需求基线_v3.5_2026-11-24.md`。

<a id="d086"></a>

- D086 `交付成果/迁移前评估_2026-12-02/Git工作区状态与缺失引用.md`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/Git工作区状态与缺失引用.md`。

<a id="d087"></a>

- D087 `交付成果/迁移前评估_2026-12-02/Git状态证据.json`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/Git状态证据.json`。

<a id="d088"></a>

- D088 `交付成果/迁移前评估_2026-12-02/检查结果.json`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/检查结果.json`。

<a id="d089"></a>

- D089 `交付成果/迁移前评估_2026-12-02/迁移前评估与实施计划.md`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/迁移前评估与实施计划.md`。

<a id="d090"></a>

- D090 `交付成果/迁移前评估_2026-12-02/迁移清单.json`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/迁移清单.json`。

<a id="d091"></a>

- D091 `交付成果/迁移前评估_2026-12-02/逐文件迁移清单.md`：旧迁移过程与重复检查清单；独有覆盖矩阵归档，当前执行由本清单记录。恢复：`pre-cleanup-baseline:交付成果/迁移前评估_2026-12-02/逐文件迁移清单.md`。

## 受控保存与后续风险

96个原忽略文件不清理，外部备份与旧Git历史不变。无独立采用评估的源码及素材不因暂时未使用删除。M07与查词适配层两项建议仅登记寒假候选，未实施。本轮公开副本的个人路径、Word隐藏标识及旧公网IP处理见公开差异清单；五类资源的互联网公开分发授权已人工确认，Logo作者与来源保留。英俄词库及三份模型仍排除并保留原待核边界。

## 实际变更清单

归档33份及清理91份逐项见上表／编号，均完成，无暂停项；它们以外未删除原文件。

### 修改（27份）

- [02_智语课堂/02_智语课堂/05_所依托项目_Annotate语笺/03_程序源码与GitHub/00_程序交接说明.md](../02_智语课堂/02_智语课堂/05_所依托项目_Annotate语笺/03_程序源码与GitHub/00_程序交接说明.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/00_程序交接与进度说明.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/00_程序交接与进度说明.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/README.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/README.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/README.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/assets/README.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/README.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/README.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/architecture-note.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/backend/architecture-note.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/README.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/demo/frontend/README.md)
- [02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/docs/INDEX.md](../02_智语课堂/02_智语课堂/06_智语课堂程序源码与GitHub/Annotateflow/docs/INDEX.md)
- [AGENTS.md](../AGENTS.md)
- [README.md](../README.md)
- [docs/01-项目范围与开发需求.md](../docs/01-项目范围与开发需求.md)
- [docs/02-架构与模块边界.md](../docs/02-架构与模块边界.md)
- [docs/03-数据与权限设计规范.md](../docs/03-数据与权限设计规范.md)
- [docs/04-统一接口与错误处理规范.md](../docs/04-统一接口与错误处理规范.md)
- [docs/05-语料入库与结构化处理规范.md](../docs/05-语料入库与结构化处理规范.md)
- [docs/06-词典语言工具与大模型协作规范.md](../docs/06-词典语言工具与大模型协作规范.md)
- [docs/07-难度改写推荐与复习规范.md](../docs/07-难度改写推荐与复习规范.md)
- [docs/08-教师内容维护与审核规范.md](../docs/08-教师内容维护与审核规范.md)
- [docs/09-第二阶段AI语伴规范.md](../docs/09-第二阶段AI语伴规范.md)
- [docs/10-运行保障、支付与技术验收规范.md](../docs/10-运行保障、支付与技术验收规范.md)
- [docs/11-实施步骤与验收标准.md](../docs/11-实施步骤与验收标准.md)
- [docs/12-源码复用与实施约束.md](../docs/12-源码复用与实施约束.md)
- [docs/architecture/constraints1.md](../docs/architecture/constraints1.md)
- [docs/architecture/v6重构版.md](../docs/architecture/v6重构版.md)
- [docs/requirements/requirements-v1.2.md](../docs/requirements/requirements-v1.2.md)
- [ops/backup/README.md](../ops/backup/README.md)
- [交付成果/知行外语_API_v1.yaml](../交付成果/知行外语_API_v1.yaml)

### 新增（4份）

- [docs/README.md](../docs/README.md)
- [docs/development/README.md](../docs/development/README.md)
- [archive/INDEX.md](../archive/INDEX.md)
- [archive/cleanup-manifest-2026-12-03.json](../archive/cleanup-manifest-2026-12-03.json)

数量、前后目录树、语义对照、独立检查与剩余事项见[开发交接](../docs/development/README.md)。暂存前先人工检查工作树；本轮没有执行提交或远程上传。
