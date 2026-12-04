# 暂停交接与恢复开发

状态核对：2026-12-04，本目录为从原仓库7306bd9的220份跟踪文件导出的独立公开开发副本。原三个提交及pre-cleanup-baseline标签仅在受控历史仓库，本公开仓库已完成正式基线提交与上传：`81173ce`，标签 `development-baseline-v1.0`。已配置公开署名及GitHub隐私邮箱（不记录实际邮箱地址），两份Word人工验收通过。公开分发安全检查已完成，未发现阻断项，负责人已批准本轮最终检查结果。正式仓库为[Zhixingwaiyu/zhixing-language](https://github.com/Zhixingwaiyu/zhixing-language)；本地main、origin/main和GitHub远程分支／标签均指向该基线，检查开始前工作区干净。本轮完整存档交接修订未暂存、提交或推送，不能视为已经上传。正式依据见[现行导航](../README.md)，逐文件差异及检查见[公开基线准备记录](public-baseline-2026-12-04.md)。

## 恢复开发顺序

1. 公开基线最终检查已获负责人批准，两份Word人工验收通过；222份公开基线文件已随81173ce提交并上传，标签为development-baseline-v1.0。寒假以本公开开发仓库及正式GitHub仓库为唯一正式开发入口；先核对基线及后续分支变更，本轮未提交的交接修订需在完整快照中另外保留。原7306bd9完整仓库仅作受控历史存档，07d783d／8104109／7306bd9及pre-cleanup-baseline不在公开仓库；需要历史时由保管人从受控本地存档或网盘导出，不用旧快照覆盖新代码。
2. 阅读需求 v1.2、正式架构、constraints1及对应规范，先记录 RU／ER、来源、目标职责、依赖和验证安排。
3. 核对本地资源和控制访问，再验证Windows／目标Ubuntu依赖；对应模块冻结最小接口、权限、版本、幂等、错误及OpenAPI后开发。
4. 先以合成或获准测试数据验证，逐项完成双语质量、位置、持久化、真实邮件、外发条件、费用、混合负载、全版本删除与认证防回滚。U01—U08按各自启用门管理，不因整理关闭。

## 三层存档与协作（2026-12-04确认）

| 存储位置 | 职责与更新方式 | 恢复用途与权限边界 |
|---|---|---|
| 本地完整项目基线存档 | 由项目维护者保管一份完整的开发前项目基线，作为固定回退依据；不随寒假开发持续覆盖 | 需要完整回退或取回历史原件时使用。限定保管人及必要接收人访问；原始备份和独立旧Git历史保持不变 |
| GitHub初期公开仓库 | 后续代码、正式架构及开发文档的主要版本管理和团队协作入口，寒假通过正常Git提交持续更新；后续是否转为私有按项目发展决定 | 公开内容及其可达历史可由任何人读取；仅向实际协作成员按职责授予写入／管理权限。团队先克隆／更新仓库，再按需补齐受控资源；公开前必须完成下述公开分发安全检查 |
| 网盘暂停前完整项目快照及受控资源 | 保存一份暂停前完整项目快照；受控资源与快照共用存储入口，已在快照中的原件不重复存储。寒假无须持续同步完整快照，仅在Git外必要资源发生变化时更新对应副本及本页已有记录 | 快照用于灾难恢复或取回暂停时原件；日常只取所需资源，不用整包覆盖当前仓库。不设公开／任何人可访问链接，成员仅获所需范围的访问权 |

本方案不新增资源管理系统、自动同步、定期整包上传或复杂审批流程。以下仅记录存储入口与保管信息；资源仍使用后文唯一的PR-01—PR-08表，不另建台账。GitHub公开共享已完成；最终完整压缩存档、网盘入口／上传和解压恢复验证仍待人工完成，不因本地完整性核对通过而标记完成。

| 待人工填写项 | 当前状态 |
|---|---|
| 本地完整开发前基线的实际路径及基线日期／版本 | 原项目和旧Git备份实际位置已只读核对，具体路径私下提供；最终压缩存档的实际保存位置／快照日期仍待人工选定。保管职责仍为项目维护者，旧标签不等于完整存档 |
| GitHub公开仓库入口及仓库管理员 | [Zhixingwaiyu/zhixing-language](https://github.com/Zhixingwaiyu/zhixing-language)，公开基线及标签上传完成；组织为Zhixingwaiyu，具体管理员／联系渠道仍待人工落实 |
| 网盘完整快照与受控资源共用入口、快照日期 | 待填写；在同一入口标明资源所在目录及访问范围，不重复存储 |
| 暂停前最终提交编号及快照所含未提交补充说明 | 正式公开开发基线81173ce（完整SHA `81173ceb3b963dcf4c657039f313cc7406f2d517`），附注标签 `development-baseline-v1.0`。本轮交接修订未提交／推送，压缩快照应包含这些本地修订；不表示网盘快照已更新 |
| 网盘实际保管人／联系渠道 | 待人工落实；仅私下提供具体联系信息 |

GitHub正式入口已写入本页；网盘入口及本地存档实际路径按受控范围私下提供，本页仅记录不含秘密的入口标识。不把网盘访问口令、带令牌的下载链接、凭证或个人联系方式写入公开Git文档；具体联系信息通过团队私下渠道告知。保管人负责确认副本实际存在、授权可达及资源范围，未落实前仍标“待落实”，不标资源已可取回。

### 恢复与权限保护

- **日常恢复开发：** 从GitHub仓库取得当前代码和文档，按后文PR编号、既有版本、精确相对路径及SHA-256向保管人申请确有需要的资源；收到后先校验再按已有步骤恢复／安装。只需一次说明用途和接收范围，不新增审批系统。PR-07／08已随正式公开开发基线81173ce提供，不重复取回；模型和英俄词库的现有许可／分发待核事项不因改存网盘而解除。
- **完整回退或灾难恢复：** 从本地基线或网盘快照解到独立受控目录，先核对快照日期、版本及已有校验记录，再核对GitHub中的后续变更；确认恢复范围后使用，不直接覆盖现行工作区。完整快照不是可直接运行或已验收的部署包。
- **Git外资源变更：** 在同一网盘入口仅更新变化的必要资源；原件已在完整快照中时直接按原路径取用，不另复制一份。若需保留后续新版本，仅补充变化资源，不覆盖固定的暂停前快照。在本页原PR记录更新版本／快照说明、相对路径、字节数及SHA-256；变更前的校验记录通过Git历史保留。未变资源和完整快照不持续同步。
- **敏感备份：** 含个人信息的learn.db及旧Git历史仅作受控备份，不进入GitHub或普通成员资源包，不用真实数据库启动团队开发。完整快照若包含数据库或其他敏感内容，整包按敏感备份限权保存，云端副本加密、解密信息分开私下保管；不能将完整快照向全体成员默认开放。两份独立旧Git历史保持原受控备份位置，不为本方案合并或另行上传。
- **GitHub上传前：** 以公开分发安全为检查目标，复核拟公开文件及拟推送分支、标签可达的全部Git历史中的敏感信息、个人信息和第三方资源公开分发权限。负责人批准公开仓库不代表第三方资源自动获准公开分发；仅增加忽略规则或删除当前文件不能去除历史内容，后续转私有也不能收回已被下载的副本。本轮公开分发安全检查已完成，未发现阻断项，最终结果已获负责人批准；不执行上传、提交或历史重写。

### 公开分发安全检查的承接范围

状态：已完成，未发现阻断项（2026-12-04，负责人已批准最终检查结果）。两份Word人工验收通过，已配置公开署名及GitHub隐私邮箱；不在文档记录实际邮箱地址。本轮仅同步这些已确认状态与对应校验记录，不重复全面审计。

2026-12-04项目负责人明确批准两套源码、西法词库、两份手写PDF和教材扫描页、人物照片／图片／品牌素材、教师指导及相关历史材料互联网公开分发；本轮沿用此确认和已有人工内容检查，保留必要版权署名与许可，不重复全面授权或图片扫描材料审查，不新增许可证。英俄词库、三份模型及learn.db仍不进入公开候选。

原仓库的三个提交与旧标签不推送；本目录只导出当前跟踪文件并最小脱敏，原.git及忽略资源不复制。Word隐藏个人字段和WPS账号记录已处理，Logo作者及来源信息保留，7份档案个人路径已改为相对路径／明确占位，旧公网IP只作最小移除。原始证据哈希与公开副本哈希各自保留，差异以[公开清单](../../archive/public-baseline-manifest-2026-12-04.json)为准；原[目录清理清单](../../archive/cleanup-manifest-2026-12-03.json)仍是当时受控原件检查的历史记录。

公开仓库已完成基线81173ce及标签development-baseline-v1.0的上传，远程分支和附注标签目标已核对。后续提交／推送仍按明确授权执行；本轮只修改本地交接说明，不暂存、提交或推送。运行缺陷、真实服务验证及资源可达状态继续保持原未完成口径。

## Git外受控资源与获取方式

| 资源 | 当前边界 | 成员克隆后如何获得／恢复 |
|---|---|---|
| Annotate/backend/app/learn.db | 保留本地数据，继续忽略；不得以原数据库历史导入共享仓库 | 由负责人按权限提供经检查的开发数据或后续迁移／种子；不复制真实私人数据作样例 |
| Annotate/backend/config/dictionaries/en.json、ru.json | 原件保留；来源、版本与许可待补；不进入拟共享历史 | 向资源负责人申请受控副本，核对来源版本后决定是否恢复共享，不假定可公开再分发 |
| Annotate/backend/spacy_models 下3份模型原件 | 原件保留；分发条件及隐私复核未完成，不进入拟共享历史 | 按docs/06及RU-08登记精确版本、可信来源、校验值与许可，审核后由受控位置获取或从核实来源安装；不以框架许可代替模型许可 |
| 构建输出、check_deps、缓存 | 本地开发产物，继续忽略，内容不变 | 依据锁文件和目标环境重新构建，不作为验收或必需共享资源 |

西法词库、两份手写PDF、教材扫描页、两套源码及已确认图片的人工授权决定继续有效。重复视觉ZIP清理仅因15份独立图片内容完全相同且均保留，不是否定授权。尚未评估的Annotateflow原型及其他候选资源原位保留，不据未使用判定失效。

## 寒假候选优化与未完成事项

- M07收敛为应用用例、本地dictionary／word_lookup适配层合并：仅登记候选；恢复后比较复杂度、接口及RU影响，再决定，不改变当前模块所有权。
- 精确依赖与模型兼容、DirectMail真实送达退信、供应商私人文本处理条件、教师工时及质量复验、800 token完整性、混合负载及恢复尚未完成。
- 凭证哈希24小时／7天清理范围、事件桶WORM保护期、其他保留期限、正式停服日期、运行人员与收尾资源仍待确认。主库全失方案A证据缺口保留，不能据邮箱验证或人工签字绕过关闭门。
- 公开基线准备检查见[本轮记录](public-baseline-2026-12-04.md)，最终检查结果已获负责人批准，两份Word人工验收通过；已配置公开署名及GitHub隐私邮箱，公开分发安全检查已完成，未发现阻断项。正式仓库入口、开发基线81173ce和标签development-baseline-v1.0已落实并上传；最终完整存档位置、网盘入口与恢复验证仍未完成。五类已确认公开分发资源不再重复待核；英俄词库来源和模型分发条件仍待核。两个独立旧Git历史可能含数据库，继续受控；原三个提交亦不合并公开，真实数据库不作团队开发资源。

## 本次信息承接与语义对照

- 原V6 §1 模块／所有权／分层 → 正式架构§1、2：M01—10、M04a／b及适配器不变。
- 原V6 §2 接口、任务、端到端 → 正式架构§3、4：63条交互及五阶段原子边界保留；生成质量增量属此前确认。
- 原V6 §3 选型、外部、邮件、生命周期、部署、备份、API、风险 → 正式架构§5、6、7：同源Cookie／CSRF、失败与费用未知、恢复关闭门保留；事件桶增量属此前确认。
- 原V6 §4 ER／FR追溯 → 正式架构§9：ER-01—13、32个历史FR、退役编号及阶段保持。
- 原V6 §5 源码／RU映射 → 正式架构§8：RU-02／03／07／08核心采用及目标规划保持。
- 原V6 §6 风险、§7 U、§8 V5差异 → 正式架构§10：方案A、U01—08启用门及R5历史处置保留。

相对原V6的技术差异只有此前批准的教师质量检查、独立事件桶、图示分支和正式基线状态；本轮不新增技术决策。开篇重复索引合并、旧状态校正和引用迁移属于表达整理；U03／U05独有细则补入日常规范，不改变其原有业务边界。架构图代码与整理前重构版一致。

| 来源条款 | 现行承接位置 | 处置与边界 |
|---|---|---|
| U03 v1.7 一／二：服务路线、组件、RU映射 | docs/02-架构与模块边界.md §1—4；docs/06 §1—3、6；docs/12 §3、5 | 已承接；精确依赖待验证，不实施接口 |
| U03 v1.7 三：预算、分步费用、超时及输出失败 | docs/10 §2—3；docs/04；架构 §4.2、5.3、6.2 | 等价承接；普通初值与新增候选分开 |
| U03 v1.7 四：许可、语言对、文件来源与登记 | docs/06 §6、6.1；docs/12 RU-07／08 | 需要补入后已承接；补用途、日期、负责人、可得哈希、分发场景；云模型不伪造权重哈希 |
| U03 v1.7 五：外发选择、最少输入、供应商口径 | docs/03 §6；docs/06 §3；docs/10 §4；架构 §5.3 | 已承接；去标识不只去账号字段，条件不全不发真实私人文本 |
| U03 v1.7 六：私有OSS、版本与逐次访问 | docs/10 §4、5.3—5.5；架构 §7 | 等价承接；不透明键、Range核权、在途尽力取消、下载不可收回 |
| U03 v1.7 七／八：双语质量及接入责任 | docs/06 §6.2；docs/11；架构 §10.2 | 已承接；质量、国内接入、资源与容量待验 |
| U03 v1.7 九—十四：历史修订与当前阶段 | 需求v1.2；docs/01、03、06、10 | 已被替代；旧TTS、C端邀请、人工找回及旧阶段不执行；当前教师录音、P1课程问答、P2语伴 |
| U03 v1.7 旧备份数量／转码口径 | 架构 §3.3、7.2；docs/10 §5 | 已被替代；最近7天不是7个成功点；不新增自动转码发布前置 |
| U05 v1.7 一—四：邮箱验证、自动重置、安全与试跑初值 | docs/03 §1；docs/10 §11；架构 §5.4 | 已承接；C端邀请与人工找回已被替代；密码重置不解封 |
| U05 v1.7 二：候选期限与责任 | docs/10 §3.2—3.3、5；constraints1 §6—7 | 等价承接；终态凭证24小时／7天待定，候选不自动启用 |
| U05 v1.7 五：告知版本、回执及失效重确认 | docs/03 现行补充；docs/10 §4、5 | 需要补入后已承接；保留正文版本、生效时间、负责人和实际联系渠道；选择分别记录 |
| U05 v1.7 六.1：固定预览全部绑定上下文 | docs/03 现行补充；docs/04、08 | 需要补入后已承接；补所选回答、规则版本、权限状态、时间和摘要，不冻结schema |
| U05 v1.7 六.2—3：幂等、课程身份、撤权、副本关联 | docs/03 §5、7及现行补充；docs/08 | 等价承接；重复确认不重建删除副本，成员并发与私人源隔离 |
| U05 v1.7 七.1：本人活跃、通知窗口、停服取回 | docs/10 §5.5及现行补充 | 需要补入后已承接；实际通知起算，不把后台活动当本人登录；正式期限仍待定 |
| U05 v1.7 七.2：分类保留与例外 | docs/10 §5.2；docs/03 §7 | 等价承接；人工取回文件不进普通备份，个人回执去关联，未知费用不阻碍正文删除 |
| U05 v1.7 八.1—3：主动删除、注销、清理进度及迟到结果 | docs/10 §5.3及现行补充；docs/03 §7 | 需要补入后已承接；注销近期验证、新账号不复用旧身份；原文立即隔离，全部清理不提前宣称 |
| U05 v1.7 八.4：备份核销、旧凭证防回滚、限制记录 | docs/10 §5.4—5.5；架构 §7.3—7.5 | 等价承接；方案A证据缺口保留，证据不足不重开 |
| U05 v1.7 九／十：最小合同、行为案例与完成条件 | docs/04；docs/11；OpenAPI | 已承接；U05-S、ACC、JOB编号沿用，旧案例通过Git／归档追溯 |
| U05 v1.7 十一—十六：历史课程阶段、匿名与学生材料决定 | 需求v1.2 ER-01／02／07／09／10；docs/03、08 | 已被替代；实名默认，匿名可选关闭，学生私人导入取消，基础笔记保留 |

## 文件整理执行与验收

逐文件操作、前后SHA-256、未改动原件、暂停原因和独立检查结果见[机器可读清单](../../archive/cleanup-manifest-2026-12-03.json)。[历史索引](../../archive/INDEX.md)列出每个归档／清理原路径、理由及恢复方法。检查是文件与文档静态检查，不是功能、安全隔离或真实云服务验收。

## 整理实际结果（2026-12-04）

本节及目录树记录原受控工作区整理时的事实，并非本公开目录现状。其中旧提交／标签只在受控历史仓库，96个忽略文件未复制；“归档原件哈希不变”等结论指当时原件，当前脱敏副本差异另见公开清单。

> 以下保留目录精简当时的执行快照，已随8104109提交。其中待提交和工作树统计不表示当前状态；本次可移植性补充见后文，不改写原统计。

| 项目 | 整理前 | 整理后 |
|---|---:|---:|
| 普通文件（不含.git） | 398 | 311 |
| Git索引路径 | 302 | 302（索引未动，含工作树已移除原路径） |
| 受保护忽略文件 | 96 | 96 |
| 后续拟纳入版本管理的现存文件 | 302 | 215（待人工检查后再暂存） |

原302份的实际分类为151保留原样、27修改、33归档、91清理；另新增4份。相较152／26基准，根AGENTS.md按明确批准修正，因此保留转修改1份；不以数量强制验收。无暂停项。

独立检查通过：398个原件均有去向；247个原位未修改文件（含96个忽略文件）哈希不变；33份归档原文字节哈希不变；仅27份批准文档修改；4份新增均在批准名单。Git索引与整个.git文件集合的内容摘要不变，main／基线标签未改变。现行35份Markdown共317个本地链接检查，正式文档及本轮修改入口无失效目标或片段；176条归档原文链接均可按原语境定位当前文件、归档或Git标签，无新增不可恢复目标。

7段架构Mermaid原文不变；原V6的63条调用方／被调用方清单与现行交互分组逐条对应；现行模块所有权、能力适配器、源码处置与目标文件规划未变化。需求ER-01—13正文不变，根规范中的需求／RU／验收编号集合未丢失；OpenAPI逐字比对只改变文档来源引用，路径、schema、security和契约状态均未变。词库及模型是否能运行、真实权限隔离、真实云服务及恢复仍未执行验收。

原Annotate说明保留4处既有失效链接（3个不同来源／目标组合）：BUY-AND-LAUNCH.md与deploy_instruction.md引用不存在的docker-compose.https.yml，Annotate/README.md引用不存在的deploy/tencent-cloud/README.md。本轮不擅自修改这些原项目文件，后续复用部署说明前核对；不能按旧说明宣称可运行。

Git工作树显示27个修改、124个原路径删除、37个未跟踪新路径；124包含33个归档的原路径，37包含33个归档目的文件及4个新增文件。Git未暂存时不会自动把这些工作树文件显示成重命名。已跟踪差异的diff --stat为151 files changed, 133 insertions(+), 32936 deletions(-)，不包含未跟踪文件，因此不能将其中所有删除行理解为丢弃历史原文。

基线Git对文本进行了换行规范化。124份可恢复原件中，51份经当前checkout过滤后的换行字节与整理前不同，但正文内容一致；每份原哈希、Git blob哈希、checkout哈希和原CRLF／LF计数已记录。若须恢复整理前逐字节哈希，按清单还原原换行方式或使用完整备份；归档原件则始终按原字节保留。不要把换行差异误判为正文丢失。

### 整理前目录（按有文件路径统计，展开三层）

```text
./
├─ .gitignore
├─ 02_智语课堂/ [65 files]
  ├─ 02_智语课堂/ [65 files]
    ├─ 05_所依托项目_Annotate语笺/ [3 files]
    ├─ 06_智语课堂程序源码与GitHub/ [62 files]
├─ AGENTS.md
├─ Annotate/ [123 files]
  ├─ .gitattributes
  ├─ .gitignore
  ├─ BUY-AND-LAUNCH.md
  ├─ Dockerfile
  ├─ HOST-NGINX-HTTP.conf.example
  ├─ HOST-NGINX-HTTPS.conf.example
  ├─ README.md
  ├─ ROADMAP.md
  ├─ ROADMAP.pdf
  ├─ backend/ [46 files]
    ├─ API.md
    ├─ Dockerfile
    ├─ app/ [30 files]
    ├─ assets/ [3 files]
    ├─ config/ [4 files]
    ├─ requirements.txt
    ├─ scripts/ [2 files]
    ├─ spacy_models/ [3 files]
    ├─ wsgi.py
  ├─ deploy_instruction.md
  ├─ dist/ [5 files]
    ├─ assets/ [4 files]
    ├─ index.html
  ├─ docker-compose.yml
  ├─ frontend/ [33 files]
    ├─ Dockerfile
    ├─ README.md
    ├─ dist/ [6 files]
    ├─ index.html
    ├─ logo-mark.png
    ├─ logo.png
    ├─ nginx.conf
    ├─ package-lock.json
    ├─ package.json
    ├─ src/ [18 files]
    ├─ vite.config.js
  ├─ index.html
  ├─ logo-mark.png
  ├─ logo.png
  ├─ nginx.conf
  ├─ package-lock.json
  ├─ package.json
  ├─ pretty_print.py
  ├─ src/ [18 files]
    ├─ App.jsx
    ├─ components/ [3 files]
    ├─ context/ [1 files]
    ├─ lib/ [3 files]
    ├─ main.jsx
    ├─ pages/ [8 files]
    ├─ styles.css
  ├─ test.txt
  ├─ test.txtpip
  ├─ vite.config.js
├─ README.md
├─ docs/ [41 files]
  ├─ 01-项目范围与开发需求.md
  ├─ 02-架构与模块边界.md
  ├─ 03-数据与权限设计规范.md
  ├─ 04-统一接口与错误处理规范.md
  ├─ 05-语料入库与结构化处理规范.md
  ├─ 06-词典语言工具与大模型协作规范.md
  ├─ 07-难度改写推荐与复习规范.md
  ├─ 08-教师内容维护与审核规范.md
  ├─ 09-第二阶段AI语伴规范.md
  ├─ 10-运行保障、支付与技术验收规范.md
  ├─ 11-实施步骤与验收标准.md
  ├─ 12-源码复用与实施约束.md
  ├─ architecture/ [26 files]
    ├─ constraints.md
    ├─ constraints1.md
    ├─ file-tree.txt
    ├─ key-files.md
    ├─ response-r1.md
    ├─ response-r2.md
    ├─ response-r3.md
    ├─ response-r4.md
    ├─ response-r5.md
    ├─ review-r1.md
    ├─ review-r2.md
    ├─ review-r3.md
    ├─ review-r4.md
    ├─ review-r5.md
    ├─ review1.md
    ├─ v0-assessment.md
    ├─ v0.md
    ├─ v1.md
    ├─ v2.md
    ├─ v3.md
    ├─ v4.md
    ├─ v5.md
    ├─ v6.md
    ├─ v6重构修订说明.md
    ├─ v6重构版.md
    ├─ 知行外语U01-U08待确认技术问题解决方案_修订版.docx
  ├─ requirements/ [3 files]
    ├─ requirements-v1.0.md
    ├─ requirements-v1.1.md
    ├─ requirements-v1.2.md
├─ ops/ [8 files]
  ├─ backup/ [8 files]
    ├─ README.md
    ├─ backup.py
    ├─ config.example.json
    ├─ environment.example
    ├─ requirements.txt
    ├─ restore-drill.md
    ├─ run-cron.sh
    ├─ tests/ [1 files]
├─ 临时验证/ [107 files]
  ├─ U03_U05_2026-11-17/ [45 files]
    ├─ check_deps/ [43 files]
    ├─ prepare.py
    ├─ verify.py
  ├─ v3.4文档同步/ [6 files]
    ├─ delivery_manifest.json
    ├─ prepare_snapshot.py
    ├─ protected_before.json
    ├─ update_root_docs.py
    ├─ verification.json
    ├─ verify.py
  ├─ 云服务器选型同步/ [5 files]
    ├─ delivery_manifest.json
    ├─ diff_summary.json
    ├─ protected_before.json
    ├─ verification.json
    ├─ verify.py
  ├─ 基线v3.1_2026-11-17/ [38 files]
    ├─ check_deps/ [34 files]
    ├─ edit.py
    ├─ prepare.py
    ├─ refine.py
    ├─ verify.py
  ├─ 基线v3.2_2026-11-18/ [4 files]
    ├─ __pycache__/ [1 files]
    ├─ refine.py
    ├─ update.py
    ├─ verify.py
  ├─ 基线v3.3_2026-11-21/ [9 files]
    ├─ __pycache__/ [1 files]
    ├─ delivery_manifest.json
    ├─ finalize.py
    ├─ prepare.py
    ├─ snapshot_manifest.json
    ├─ update.py
    ├─ update_api.py
    ├─ verification.json
    ├─ verify.py
├─ 交付成果/ [49 files]
  ├─ Annotate功能复用评估报告_2026-11-15.md
  ├─ Annotate复用结论摘要_2026-11-16.md
  ├─ Annotate复用评估证据_2026-11-15/ [30 files]
    ├─ backend-install-network.log
    ├─ backend-install.log
    ├─ backend-startup-original.log
    ├─ behavior-checks.log
    ├─ behavior-results.json
    ├─ behavior_checks.py
    ├─ build_validation_record.py
    ├─ environment.json
    ├─ frontend-build.log
    ├─ frontend-checks.log
    ├─ frontend-differences.diff
    ├─ frontend-install-network.log
    ├─ frontend-install.log
    ├─ frontend-results.json
    ├─ frontend_checks.mjs
    ├─ process-restart-results.json
    ├─ process-restart.log
    ├─ process_restart_check.py
    ├─ python-resolved-requirements.txt
    ├─ root-frontend-build-host.log
    ├─ root-frontend-build.log
    ├─ root-frontend-install.log
    ├─ setup_audit.py
    ├─ source_hashes_before.json
    ├─ source_integrity_after.json
    ├─ spacy-model-install.log
    ├─ startup_probe.py
    ├─ static-inventory.json
    ├─ static_inventory.py
    ├─ verification-summary.json
  ├─ Annotate复用验证记录_2026-11-15.md
  ├─ 知行外语_API_v1.yaml
  ├─ 知行外语_U03_基础服务与语言资源选型解决方案_v1.6_2026-11-22.md
  ├─ 知行外语_U03_基础服务与语言资源选型解决方案_v1.7_2026-11-24.md
  ├─ 知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.6_2026-11-22.md
  ├─ 知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.7_2026-11-24.md
  ├─ 知行外语_v3.4_决策与同步记录_2026-11-22.md
  ├─ 知行外语_v3.5_决策与同步记录_2026-11-24.md
  ├─ 知行外语_工程化需求基线_v3.4_2026-11-22.md
  ├─ 知行外语_工程化需求基线_v3.5_2026-11-24.md
  ├─ 迁移前评估_2026-12-02/ [7 files]
    ├─ 01—12覆盖与差异矩阵.md
    ├─ Git工作区状态与缺失引用.md
    ├─ Git状态证据.json
    ├─ 检查结果.json
    ├─ 迁移前评估与实施计划.md
    ├─ 迁移清单.json
    ├─ 逐文件迁移清单.md
├─ 老师的指导和建议/ [2 files]
  ├─ 11月3号与老师的谈话总结.docx
  ├─ 11月8号老师建议.docx
```

### 整理后目录（按有文件路径统计，展开三层）

```text
./
├─ .gitignore
├─ 02_智语课堂/ [48 files]
  ├─ 02_智语课堂/ [48 files]
    ├─ 05_所依托项目_Annotate语笺/ [2 files]
    ├─ 06_智语课堂程序源码与GitHub/ [46 files]
├─ AGENTS.md
├─ Annotate/ [120 files]
  ├─ .gitattributes
  ├─ .gitignore
  ├─ BUY-AND-LAUNCH.md
  ├─ HOST-NGINX-HTTP.conf.example
  ├─ HOST-NGINX-HTTPS.conf.example
  ├─ README.md
  ├─ ROADMAP.md
  ├─ ROADMAP.pdf
  ├─ backend/ [46 files]
    ├─ API.md
    ├─ Dockerfile
    ├─ app/ [30 files]
    ├─ assets/ [3 files]
    ├─ config/ [4 files]
    ├─ requirements.txt
    ├─ scripts/ [2 files]
    ├─ spacy_models/ [3 files]
    ├─ wsgi.py
  ├─ deploy_instruction.md
  ├─ dist/ [5 files]
    ├─ assets/ [4 files]
    ├─ index.html
  ├─ docker-compose.yml
  ├─ frontend/ [32 files]
    ├─ Dockerfile
    ├─ dist/ [6 files]
    ├─ index.html
    ├─ logo-mark.png
    ├─ logo.png
    ├─ nginx.conf
    ├─ package-lock.json
    ├─ package.json
    ├─ src/ [18 files]
    ├─ vite.config.js
  ├─ index.html
  ├─ logo-mark.png
  ├─ logo.png
  ├─ nginx.conf
  ├─ package-lock.json
  ├─ package.json
  ├─ src/ [18 files]
    ├─ App.jsx
    ├─ components/ [3 files]
    ├─ context/ [1 files]
    ├─ lib/ [3 files]
    ├─ main.jsx
    ├─ pages/ [8 files]
    ├─ styles.css
  ├─ test.txt
  ├─ test.txtpip
  ├─ vite.config.js
├─ README.md
├─ archive/ [35 files]
  ├─ INDEX.md
  ├─ cleanup-manifest-2026-12-03.json
  ├─ docs/ [14 files]
    ├─ architecture/ [14 files]
  ├─ 交付成果/ [17 files]
    ├─ Annotate功能复用评估报告_2026-11-15.md
    ├─ Annotate复用评估证据_2026-11-15/ [10 files]
    ├─ Annotate复用验证记录_2026-11-15.md
    ├─ 知行外语_U03_基础服务与语言资源选型解决方案_v1.7_2026-11-24.md
    ├─ 知行外语_U05_邀请恢复分享与数据生命周期解决方案_v1.7_2026-11-24.md
    ├─ 知行外语_v3.4_决策与同步记录_2026-11-22.md
    ├─ 知行外语_v3.5_决策与同步记录_2026-11-24.md
    ├─ 迁移前评估_2026-12-02/ [1 files]
  ├─ 老师的指导和建议/ [2 files]
    ├─ 11月3号与老师的谈话总结.docx
    ├─ 11月8号老师建议.docx
├─ docs/ [17 files]
  ├─ 01-项目范围与开发需求.md
  ├─ 02-架构与模块边界.md
  ├─ 03-数据与权限设计规范.md
  ├─ 04-统一接口与错误处理规范.md
  ├─ 05-语料入库与结构化处理规范.md
  ├─ 06-词典语言工具与大模型协作规范.md
  ├─ 07-难度改写推荐与复习规范.md
  ├─ 08-教师内容维护与审核规范.md
  ├─ 09-第二阶段AI语伴规范.md
  ├─ 10-运行保障、支付与技术验收规范.md
  ├─ 11-实施步骤与验收标准.md
  ├─ 12-源码复用与实施约束.md
  ├─ README.md
  ├─ architecture/ [2 files]
    ├─ constraints1.md
    ├─ v6重构版.md
  ├─ development/ [1 files]
    ├─ README.md
  ├─ requirements/ [1 files]
    ├─ requirements-v1.2.md
├─ ops/ [8 files]
  ├─ backup/ [8 files]
    ├─ README.md
    ├─ backup.py
    ├─ config.example.json
    ├─ environment.example
    ├─ requirements.txt
    ├─ restore-drill.md
    ├─ run-cron.sh
    ├─ tests/ [1 files]
├─ 临时验证/ [79 files]
  ├─ U03_U05_2026-11-17/ [43 files]
    ├─ check_deps/ [43 files]
  ├─ 基线v3.1_2026-11-17/ [34 files]
    ├─ check_deps/ [34 files]
  ├─ 基线v3.2_2026-11-18/ [1 files]
    ├─ __pycache__/ [1 files]
  ├─ 基线v3.3_2026-11-21/ [1 files]
    ├─ __pycache__/ [1 files]
├─ 交付成果/ [1 files]
  ├─ 知行外语_API_v1.yaml
```

临时验证目录当前仅剩79个受保护本地产物；空目录不递归清理，Git不跟踪空目录。完整原路径及每个移动／删除／修改的目标见机器清单，不以三层树代替逐文件记录。

## 可移植性交接（2026-12-04）

以下可移植性补充的“本次未改动archive原文／核心源码”指先前7306bd9整理阶段；本轮公开副本只增加已登记的脱敏和CORS一行变化，不改变既有RU采用与C1—C6其余待开发边界。

本次只补构建隔离、Shell属性、模板、导航和规范，不实施C1—C6，不安装依赖、构建镜像、启动应用或部署服务。正式架构、核心源码、依赖及锁文件、OpenAPI、archive原文和96个忽略文件不改动。

### 环境模板与实际读取矩阵

| 模板／变量 | 实际读取与作用域 | 限制 |
|---|---|---|
| [Annotate/.env.example](../../Annotate/.env.example) → 同目录.env；SECRET_KEY、HUANYUAN_API_KEY、DATABASE_URL、UPLOAD_FOLDER、MAX_CONTENT_LENGTH | 原Compose的backend.env_file在Python启动前注入，Config及LLM客户端读取；密钥变量实际拼写是HUANYUAN_API_KEY | 仅旧候选容器配置。空凭证待填写，旧代码没有拒绝空／默认密钥保护，不启用真实外部处理 |
| DATABASE_URL、UPLOAD_FOLDER | 模板/app/data及/app/uploads对应原命名卷 | 不用于Windows宿主机，不复制原数据库。MAX_CONTENT_LENGTH只控制旧Flask请求上限 |
| [frontend/.env.example](../../Annotate/frontend/.env.example) → frontend/.env.local；VITE_API_BASE_URL | Vite本地应用环境通过import.meta.env读取，空值同源 | VITE值公开，仅主要frontend入口；Docker忽略.env*且未接build args，所以本模板不影响当前镜像构建 |
| VITE_API_PROXY_TARGET | 当前两份vite.config.js仅读启动进程process.env，导出语法见[Annotate入口](../../Annotate/README.md) | 不放进文件模板假装有效，loadEnv接线留C3 |
| backend/.env | 工厂会加载，但Config已在导入时求值 | 不提供这个文件模板。C2修复前，独立后端须在Python启动前显式提供已核对的进程环境；C1路径差异未解决 |
| CORS_ORIGINS、DICT_PATH、APP_* | 原Config／Compose有值，但CORS仍写死为localhost（旧公网IP已在公开副本移除），词典不消费DICT_PATH，Docker Gunicorn绑定与端口固定 | 不提供无效开关。C2／C4及入口适配后同步模板；不预称已生效 |

使用者获准隔离复现后才复制模板并私下填写。本轮仅创建.example，不创建实际.env，不提供真实凭证；模板存在不代表旧后端或目标新项目可运行。前端依赖按其锁文件，不把宿主node_modules复制进Linux。

### 受控资源登记与恢复

原始字节与校验：根 `.gitattributes` 默认 `* -text`，Annotate子目录同样关闭自动换行转换；仅 `ops` 下Shell继续 `text eol=lf`，无BOM另行检查。根规则同时设置 `whitespace=cr-at-eol`，只将CRLF中的CR视为换行，不隐藏真实行末空格。PR-07／08原件、原SHA-256及资源记录不变，Windows／Linux取回均按原始字节核对。不要运行全库换行转换或格式化来消除警告；已有399处行末空格和3处末尾空行已批准保留。最新属性变更、重新暂存及字节一致性结果见公开基线准备记录，未实施真实Linux业务运行验收。

PR为交接编号，不替代RU／ER。下表是直接读取原件的SHA-256，不是上游许可证明。**各资源的具体保管人、代办人、备份标识及受控存储入口全部待人工落实**；未访问或修改外部原始备份。申请方式：按上文三层存档方案，向实际保管人说明PR编号、用途与运行环境，通过受限渠道按需交付；保管人未落实时联系项目负责人填写，不另设复杂审批，落实前不标“可取回”。D2／D4是既有技术核验角色，不虚构其已保管实物。

| 编号 | 原路径 | 版本／用途与共享边界 | 字节数 | SHA-256 |
|---|---|---|---:|---|
| PR-01 | Annotate/backend/spacy_models/es_core_news_sm-3.8.0-py3-none-any.whl | 3.8.0；西语RU-08，继续忽略，分发／隐私复核未完成 | 12884212 | e451a83d6df79b87e9eed0cb553f03e99e36a3bab18a7b79f0dcfd1fdf875e12 |
| PR-02 | Annotate/backend/spacy_models/fr_core_news_sm-3.8.0-py3-none-any.whl | 3.8.0；法语RU-08，继续忽略，分发／隐私复核未完成 | 16271721 | 7d6ad14cd5078e53147bfbf70fb9d433c6a3865b695fda2657140bbc59a27e29 |
| PR-03 | Annotate/backend/spacy_models/en_core_web_sm-3.8.0-py3-none-any.whl | 3.8.0；原候选英语资源，不是P0必需，继续忽略 | 12806118 | 1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85 |
| PR-04 | Annotate/backend/config/dictionaries/en.json | 本地快照；上游版本、来源和许可待补，继续忽略 | 12567157 | 6653950576226cdf51ca46771423257282ff11820f88ed0aded7de36705efeb8 |
| PR-05 | Annotate/backend/config/dictionaries/ru.json | 本地快照；上游版本、来源和许可待补，继续忽略 | 323310 | 2d2b908371cdf5dd041a97618ab66f86f4fc664013f18f4f9303fef76570189c |
| PR-06 | Annotate/backend/app/learn.db | 本地数据快照，仅保全，不作他人默认开发数据 | 49152 | 580022baefbe93731f5e25d4216abfccf21fa93c2bcfb3b1a856e1b3b84b49d8 |
| PR-07 | Annotate/backend/config/dictionaries/es.json | RU-07已授权采用原件，已随81173ce公开基线提供，互联网公开分发已于2026-12-04人工确认；无可核对上游版号，不虚构 | 2131851 | 4232049b0eb47eb757e99e39874b9c914ac655177924381f6d9dd24aa3ba5a94 |
| PR-08 | Annotate/backend/config/dictionaries/fr.json | RU-07已授权采用原件，已随81173ce公开基线提供，互联网公开分发已于2026-12-04人工确认；无可核对上游版号，不虚构 | 1472314 | 4d5d954b6b2b0545e9da788e0b16c60d074c84eb97060dcc0d76f433475d3bd4 |

后续恢复步骤（本轮未执行）：

1. 按上文三层存档的入口信息，从当前Git仓库开始恢复；向保管人申请指定PR编号和用途，按需从网盘受控副本或本地基线取回。保管人／入口尚未填写时先由项目负责人落实，不假定完整备份已能交付；不共享原Git历史或将其数据库并入共享历史。未完成来源／许可／隐私复核的边界保持。
2. 获准后，从新克隆的项目根按表中精确路径创建缺目录：模型在Annotate/backend/spacy_models，词库在Annotate/backend/config/dictionaries；通过核准渠道取得原件。Windows用 Get-FileHash -LiteralPath '<取回文件>' -Algorithm SHA256，Linux用 sha256sum -- '<取回文件>' 核对；中文／空格路径引用。哈希不符停止使用，不覆盖现存原件。
3. 西法PR-07／08已随正式公开开发基线81173ce提供，只核完整性，不跑download_freedict.py或create_base_dict.py重建／覆盖。英俄仅在核准用途需要时恢复，不要求所有成员默认取得。
4. 模型复制不等于安装。相关开发任务先核独立虚拟环境及spaCy3.8.11／模型3.8.0既有路线；模型meta的>=3.8.0,<3.9.0仅静态依据。获准后，在项目根使用该虚拟环境Python参考以下步骤：

    python -m pip install "./Annotate/backend/spacy_models/es_core_news_sm-3.8.0-py3-none-any.whl" "./Annotate/backend/spacy_models/fr_core_news_sm-3.8.0-py3-none-any.whl"
    python -c "import spacy; spacy.load('es_core_news_sm'); spacy.load('fr_core_news_sm'); print('models_loaded')"

安装解析、双语加载／查询及字符位置须实际验证，本轮未运行。原Dockerfile安装context所有wheel，包括取回的英语模型；保留输入不代表允许公开镜像分发。干净克隆缺模型目录继续标资源未就绪，不执行构建。
5. PR-06仅本地保全，他人不复制真实库启动；后续用独立测试库／获准种子。dist、check_deps及缓存按环境重建，不作必需资源或依赖锁。
6. 交付后登记PR、哈希、许可用途、接收人、渠道、日期及核验结果；公开记录不写私人数据、真实凭证或受控下载令牌。缺项保持待落实，不能因文档齐全关闭资源门。

### 寒假模块适配任务C1—C6

全部为未实施／待开发验证。以下只列既有技术角色，实际执行人和排期待落实；不改变所有权、接口或RU核心采用。

| 编号 | 位置与技术角色 | 适配内容 | 验收方法 |
|---|---|---|---|
| C1 | Config、files.py、两个词库脚本；D2／D4 | 分开容器和Windows路径，上传／输出不隐式随CWD变化；保留DictionaryService基于__file__的有效定位 | 两平台中文／空格路径、项目根与其他启动目录定位同一测试资源；显式CLI参数按约定解析，不误建新库／词库，不接原learn.db |
| C2 | 工厂、Config、词典配置；D2 | 修复.env晚于类求值，接通实际所需DICT_PATH | 隔离配置覆盖数据库、上传和词库；核文件／进程优先级及实际位置，无效配置明确失败，不读原库 |
| C3 | 两份Vite配置和模板；D3 | 分清process.env与文件读取，按需接loadEnv | 进程／文件／默认值分别核测试代理；核VITE_API_BASE_URL及Docker构建边界，未接build args不宣称有效 |
| C4 | CORS、签名密钥和入口；D2／D4 | 旧公网地址仅已从公开副本移除；仍须处理默认签名密钥和地址装配，按既定Cookie／CSRF接入，不延用旧Bearer合同 | 缺失／空／开发默认密钥拒绝启动，批准地址生效，日志不泄凭证；两平台入口覆盖明确，最小合同另冻结 |
| C5 | 依赖、镜像和目标环境；D2／D3／D4 | 旧Python3.10／Flask2.3／Node20不当正式Python3.12／Flask3.1／Node24；适配验证后锁精确依赖 | 独立两平台安装、按lock构建、双语加载及最小启动，分别验证Windows Waitress／Linux Gunicorn；不为旧TTS补P0依赖，不批量升级原件 |
| C6 | 文本解码、test.txt／test.txtpip；D2／D3／语言复核 | 不用errors=ignore丢字；确认旧测试编码但不转换原件 | 西法重音、中文、组合字符、emoji、LF／CRLF及非法编码错误明确；码点／UTF-16和原文／NFC位置正确，未运行不标通过 |

### 本次静态交付边界

A1隔离两个context本地数据及凭证，保留COPY与资源；A2修交接并停用缺失HTTPS步骤；A3登记原件，实际保管人与入口待落实。B1仅ops Shell LF规则，B2分域模板，B3工程和验收约束。本轮未安装、构建、启动或部署；静态规则展开不等于Docker或跨平台运行通过。

历史个人路径、实验条件及Linux标准目录不改动；96个忽略文件、archive原件及项目外原始备份保持不变。


### 可移植性补充静态核验结果（2026-12-04）

- 实际修改9份现有文档，新增根.gitattributes、两个context的.dockerignore及两份分域.env.example，共5份；没有删除或移动文件。
- 其余302份原文件哈希不变，包含96个忽略文件；正式需求／架构／约束、业务源码、原依赖与锁文件、OpenAPI和archive原件保持原字节。Git索引与HEAD未变，本次没有暂存或提交。
- 按本次有限规则静态展开：后端47个文件中排除app/learn.db、保留46个；前端34个文件中排除本地.env.example及6份dist产物、保留27个。两个context原已跟踪输入均保留，后端3份wheel及现有词库未误排。每个context用19个内存路径样例核对凭证、数据库及伴随文件等排除；没有创建样例文件或调用Docker。
- 当前35份Markdown的347个本地链接／片段检查通过，旧说明4处失效链接已修正为有效入口或停用说明；8个PR资源的大小及哈希与原件一致。具体保管人、代办人、备份标识及受控存储入口仍全部待人工落实，不标资源获取通过。
- ops下Shell的有效属性为text=set、eol=lf；现有run-cron.sh保持原LF字节，未全库规范化。两个模板字段按实际读取核对，只保留5个Compose后端变量和1个本地Vite应用变量；未创建实际.env、未写真实凭证，C1—C6仍未实施。
- 本节记录静态检查，不代表安装、Docker构建、Windows／Ubuntu运行、资源交付或真实服务验收通过。外部原始备份未访问或修改。

## 最终完整存档准备（2026-12-04）

正式GitHub公开仓库、开发基线81173ce和附注标签development-baseline-v1.0已完成上传，并已核对本地及远程目标一致。检查开始前开发版工作区干净；本轮5份交接／校验记录修订仅在本地，未暂存、提交或推送，压缩时必须连同这些未提交修订保存。

### 当前存档输入的完整性

| 输入 | 已核对结果 | 边界 |
|---|---|---|
| 原知行外语项目 | main为7306bd9，3个本地提交，pre-cleanup-baseline仍指向07d783d；316份普通文件与既有校验一致，fsck --full --strict通过 | 完整目录包含隐藏.git及96份忽略文件；原数据库、3份模型、英俄词库等受控资源只在此保留，不复制进公开开发版 |
| 知行外语-开发版 | 81173ce及development-baseline-v1.0，本地main与origin/main一致；222份基线文件与已批准字节一致，fsck --full --strict通过 | 包含自身隐藏.git；本轮交接修订尚未提交，完整快照要保留工作区，不能仅导出Git标签 |
| Annotate旧Git备份 | repositories/Annotate.git，HEAD为87fdfbc5d64c，30份Git元数据与原SHA-256清单一致，136个对象，fsck通过 | 原本就是浅克隆，1个本地可读提交及shallow边界保留；上游完整历史未补齐 |
| Annotateflow旧Git备份 | repositories/Annotateflow.git，HEAD为58d184af3520，29份Git元数据与原SHA-256清单一致，173个对象，fsck通过 | 原本就是浅克隆，1个本地可读提交及shallow边界保留；上游完整历史未补齐 |

旧Git备份父目录为保管人提供的 `2026-12-03_113355_91851e`，共69份文件，包括两份Git元数据及10份原有执行／校验材料；整目录保存，不只取repositories。具体本机绝对路径保留在受控检查证据并私下提供，不写入公开Git文档。完整性核对只承接原哈希与对象检查，不重新审计源码或重新认定素材授权；fsck通过不等于压缩包解压恢复已经验证。

### 最简组织与压缩操作方案（未执行）

直接将以下三个现有目录加入一个受控加密压缩包，不先另复制整套资源、不移动原件：

```text
知行外语-完整存档_2026-12-04.7z
├─ 知行外语/                       # 原项目，含.git和全部受控资源
├─ 知行外语-开发版/                # 含.git及本轮未提交交接修订
└─ 2026-12-03_113355_91851e/        # 原旧Git备份父目录，含10份校验材料
   └─ repositories/
      ├─ Annotate.git/
      └─ Annotateflow.git/
```

1. 由维护者选定项目根目录之外的最终存档位置。暂停向这三个源目录写入，使用支持7z加密的工具，将三个完整目录加入同一压缩包；选择整个文件夹，不只选择可见文件，不使用Git导出或排除.git／忽略资源的规则。本机已检测到tar，未检测到7z命令；7z是后续手工方案，本轮未安装或运行压缩工具。
2. 云端完整快照按既有方案加密，启用文件名加密；密码仅由保管人私下管理，不写入命令行、Git或公共文档。打包后检查两个项目的.git/HEAD、Git对象／引用、旧Git备份的shallow边界及其10份原校验材料均在包内，同时确认PR-01—PR-06受控原件已随原项目纳入。
3. 手工运行压缩工具的完整性测试并记录最终压缩包SHA-256，再解到新的受控临时目录；复核原项目和开发版的HEAD／标签、两份旧Git的HEAD／shallow、git fsck，以及既有PR资源哈希和本轮未提交交接文件。不得解压覆盖当前开发目录；未执行前保持“恢复验证待完成”。
4. 本地存档确认后，再由维护者按既有网盘共用入口上传加密快照；资源在原项目内已有一份，不另外重复上传资源包。网盘入口、压缩包实际保存位置／文件名／哈希、快照日期、保管信息和恢复验证结果均待人工填写。此处仅为操作方案，本轮没有压缩、删除、网盘上传或恢复演练。

维持本地固定存档、GitHub日常开发、网盘完整快照与受控资源共用入口三层方案。GitHub上传完成与完整存档完成分别记录；本轮结束时本地开发版会有未提交交接修改，main／origin/main／已发布标签仍保持81173ce。
