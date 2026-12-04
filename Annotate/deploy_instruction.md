# 旧 Annotate 腾讯云部署方案（仅参考）

<a id="legacy-deployment-status"></a>

> 2026-12-04适用边界：以下是旧Annotate腾讯云／SQLite／Nginx资料，只供追溯，不是新项目正式部署指南，不能照“明天上线”步骤执行。现行依据见[项目根入口](../README.md)和[开发交接](../docs/development/README.md#可移植性交接2026-12-04)。

原deploy/tencent-cloud目录和docker-compose.https.yml均不存在，原HTTPS覆盖步骤停用，未补建替代设施。当前仅有[旧Compose](docker-compose.yml)，HTTP映射80:80与原宿主反代127.0.0.1:8080不是已验证的一套配置。下文的目录、命令和时间表只解释原方案，不作为可执行部署步骤或运行通过结论。

这套方案按“明天可上线使用”的目标设计，默认部署到一台腾讯云轻量应用服务器或 CVM 上，采用：

- 前端：手机网页版静态资源
- 反向代理：Nginx
- 后端：Flask + gunicorn
- 编排：Docker Compose
- 数据存储：单机 SQLite 持久卷
- 文件存储：本机持久卷

如果你明天必须可用，这是当前仓库最稳、改动最小、落地速度最快的方案。

## 一、适用场景

适合：

- 明天就要给真实用户试用
- 访问量不大，先以可用为先
- 接受先单机部署，后续再升级数据库和对象存储

不适合：

- 高并发生产业务
- 多机扩容
- 对上传文件和数据库有严格高可用要求

## 二、先看购买教程

如果你还没有买服务器，请先看：

- [BUY-AND-LAUNCH.md](BUY-AND-LAUNCH.md)

这份文档会从“去哪里买腾讯云服务器”开始，一步步带你做到域名和 HTTPS。

## 三、服务器建议

- 腾讯云轻量应用服务器 2C4G 起步
- Ubuntu 22.04 LTS
- 安全组开放 80、443、22

如果你暂时不上 HTTPS，至少先开放 80 和 22。

## 四、部署目录建议

建议将仓库放到：

```bash
/opt/annotate
```

## 五、首次部署步骤

### 1. 登录服务器并安装 Docker

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo \"$VERSION_CODENAME\") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### 2. 上传代码

将仓库上传到服务器，例如：

```bash
cd /opt
git clone <你的仓库地址> annotate
cd annotate
```

### 3. 配置环境变量

```bash
cd /opt/annotate/deploy/tencent-cloud
cp .env.example .env
```

编辑 `.env`，至少修改：

- `SECRET_KEY`
- `HUANYUAN_API_KEY`
- `CORS_ORIGINS`

如果你明天先用单域名直跑，可以先写：

```env
CORS_ORIGINS=http://你的公网IP
```

如果你已经有域名，建议写：

```env
CORS_ORIGINS=https://你的域名,https://m.你的域名
```

### 4. 启动服务

```bash
cd /opt/annotate/deploy/tencent-cloud
sudo docker-compose up -d --build
```

### 5. 检查服务状态

```bash
sudo docker-compose ps
sudo docker-compose logs -f backend
sudo docker-compose logs -f web
```

### 6. 打开站点

浏览器访问：

```text
http://你的服务器公网IP
```

## 六、当前部署结构

外部请求流向：

- 浏览器访问 `http://你的域名/`
- Nginx 容器提供前端静态页面
- 访问 `/api/*` 时由 Nginx 反代到 Flask 容器

这意味着手机网页前端不需要单独写线上 API 地址，前后端走同域部署即可。

## 七、明天上线前必须确认的项目

### 必做

1. 已在 `.env` 中替换真实 `HUANYUAN_API_KEY`
2. 已修改 `SECRET_KEY`
3. 已执行 `docker compose up -d --build`
4. 已用手机浏览器实际测试：
   - 登录
   - 注册
   - 上传文本
   - 上传文件
   - 阅读页点词
   - 保存语笺
   - 复习

### 强烈建议

1. 绑定域名
2. 配 HTTPS
3. 做一次服务重启测试，确认数据卷未丢失

## 八、HTTPS 与域名接入

如果你已经有域名，并且准备正式给别人使用，建议切换到“宿主机 Nginx 终止 HTTPS”的方式。

原方案要求以下配套；当前HTTPS覆盖文件缺失，其余仅供原方案参考：

- [原HTTPS文件缺失，步骤停用](#legacy-deployment-status)
- [HOST-NGINX-HTTP.conf.example](HOST-NGINX-HTTP.conf.example)
- [HOST-NGINX-HTTPS.conf.example](HOST-NGINX-HTTPS.conf.example)

### 推荐流程

1. 在服务器上安装 nginx、certbot
2. 原HTTPS覆盖文件缺失，本步骤停用，不能据此改变监听端口；见[适用边界](#legacy-deployment-status)。
3. 宿主机 Nginx 监听 80 和 443
4. 申请 Let’s Encrypt 证书
5. 让宿主机 Nginx 反代到 `127.0.0.1:8080`

### 开启 HTTPS 的命令

```bash
cd /opt/annotate/deploy/tencent-cloud
# 原HTTPS覆盖文件缺失：此启动步骤停用，见文首适用边界。
```

### 启用 HTTP 域名配置

```bash
sudo mkdir -p /var/www/certbot
sudo cp HOST-NGINX-HTTP.conf.example /etc/nginx/sites-available/annotate.conf
```

把里面的 `app.example.com` 改成你的真实域名，然后执行：

```bash
sudo ln -sf /etc/nginx/sites-available/annotate.conf /etc/nginx/sites-enabled/annotate.conf
sudo nginx -t
sudo systemctl reload nginx
```

### 签发证书

```bash
sudo certbot --nginx -d app.你的域名.com
```

### 切换到 HTTPS 模板

```bash
sudo cp HOST-NGINX-HTTPS.conf.example /etc/nginx/sites-available/annotate.conf
```

把里面的域名改成你的真实域名，然后执行：

```bash
sudo nginx -t
sudo systemctl reload nginx
```

### 自动续期检查

```bash
sudo systemctl status certbot.timer
sudo certbot renew --dry-run
```

如果你时间非常赶，也可以先用公网 IP 跑通，明天白天再补 HTTPS。

## 九、如果你今天时间不够

- 今晚先用公网 IP 跑通验收
- 明天白天补域名和 HTTPS

## 十、回滚方式

如果新版本有问题：

```bash
cd /opt/annotate
git checkout <上一版提交>
cd deploy/tencent-cloud
sudo docker-compose up -d --build
```

## 十一、后续升级建议

这套方案适合明天先上线，但后续建议尽快升级：

1. 数据库从 SQLite 切到 MySQL 或 PostgreSQL
2. 上传文件从本机卷切到腾讯云 COS
3. 在宿主机层增加 HTTPS 反代和访问日志
4. 限制 CORS 白名单，不再使用宽松来源

## 十二、仓库中对应文件

- 编排文件：`deploy/tencent-cloud/docker-compose.yml`
- 原HTTPS覆盖文件缺失：见[适用边界](#legacy-deployment-status)，不按此清单部署。
- 环境变量模板：`deploy/tencent-cloud/.env.example`
- 后端镜像：`后端/Dockerfile`
- 前端镜像：`手机网页版前端/Dockerfile`
- 前端 Nginx：`手机网页版前端/nginx.conf`
- 宿主机 HTTP 模板：`deploy/tencent-cloud/HOST-NGINX-HTTP.conf.example`
- 宿主机 HTTPS 模板：`deploy/tencent-cloud/HOST-NGINX-HTTPS.conf.example`

## 十三、明天上线的最短执行路径

如果你时间极紧，只做下面这几步：

1. 买腾讯云轻量服务器 Ubuntu 22.04
2. 安装 Docker 和 Docker Compose
3. 上传代码到 `/opt/annotate`
4. 填好 `deploy/tencent-cloud/.env`
5. 运行 `sudo docker-compose up -d --build`
6. 用手机访问公网 IP 验证

做到这里，就可以先上线试用了。