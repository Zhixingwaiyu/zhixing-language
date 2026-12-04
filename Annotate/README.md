# Annotate 候选源码与原前端入口

> 2026-12-04：这是保留的旧项目，不是知行外语正式部署工程。产品和验收以[项目根入口](../README.md)、[正式文档导航](../docs/README.md)为准。旧腾讯云／SQLite／Nginx资料不能替代已确认的北京Ubuntu／PostgreSQL／Caddy路线。

## 原项目已有页面

原实现包含登录／注册、首次引导、上传与最近材料、学习库、阅读划词及AI分析、复习卡片、语笺管理和个人页。此列表只描述旧实现，不恢复学生私人材料导入，不表示新项目已验收。

## 目录与配置模板

- [frontend](frontend/)是主要前端复用来源，根src及根package.json保留对照，两套入口不混用。
- [Compose后端模板](.env.example)仅复制为本目录.env后，由[Compose](docker-compose.yml)的backend.env_file在Python启动前注入。先私下填写获准测试凭证；旧代码不会自动拒绝空／开发默认密钥。
- [本地Vite模板](frontend/.env.example)仅在frontend复制为.env.local。VITE_API_BASE_URL由应用读取，空值走同源API；所有VITE变量均公开，不能放密钥。
- VITE_API_PROXY_TARGET当前只读启动进程，不读文件模板。启动Vite前，PowerShell用 $env:VITE_API_PROXY_TARGET='http://127.0.0.1:5000'；POSIX shell用 export VITE_API_PROXY_TARGET='http://127.0.0.1:5000'。本轮未启动Vite。
- 不提供backend/.env模板暗示其配置已生效：Config先导入、后加载文件的问题留待C2。独立后端只能在Python启动前显式提供已核对的进程环境，容器数据库路径不照搬Windows；C1差异仍在。
- CORS_ORIGINS、DICT_PATH及APP_*限制见[读取矩阵](../docs/development/README.md#环境模板与实际读取矩阵)，不声称本轮已接通。

## 后续隔离复现前提

先完成受控资源、外部处理条件及测试环境核查。依赖按所选目录锁文件使用npm ci，主要前端命令在frontend目录执行：npm run dev用于开发，npm run build生成该目录dist。本轮未执行上述命令，也不表示原后端或新项目已可运行。

干净克隆缺模型，原Dockerfile不能直接构建；见[资源恢复](../docs/development/README.md#受控资源登记与恢复)。各context的.dockerignore隔离本地数据和凭证，保留源码、词库及wheel。前端Docker忽略全部.env文件，原Dockerfile没有build args，因此本地Vite模板不会改变镜像构建；当前旧镜像维持默认同源API行为。

## 部署资料状态

[原部署方案与缺失说明](deploy_instruction.md#legacy-deployment-status)只供辨认旧方案，缺失的HTTPS覆盖文件没有补建。新项目暂停、资源待落实及C1—C6验收见[开发交接](../docs/development/README.md#可移植性交接2026-12-04)，不要按旧“明天上线”步骤部署。
