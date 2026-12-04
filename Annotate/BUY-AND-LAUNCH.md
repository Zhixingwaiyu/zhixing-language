# 旧 Annotate 腾讯云购买与部署说明（仅参考）

<a id="legacy-deployment-status"></a>

> 2026-12-04适用边界：以下是旧Annotate腾讯云／SQLite／Nginx资料，只供追溯，不是新项目正式部署指南，不能照“明天上线”步骤执行。现行依据见[项目根入口](../README.md)和[开发交接](../docs/development/README.md#可移植性交接2026-12-04)。

原deploy/tencent-cloud目录和docker-compose.https.yml均不存在，原HTTPS覆盖步骤停用，未补建替代设施。当前仅有[旧Compose](docker-compose.yml)，HTTP映射80:80与原宿主反代127.0.0.1:8080不是已验证的一套配置。下文的目录、命令和时间表只解释原方案，不作为可执行部署步骤或运行通过结论。

这份文档按“第一次买服务器、明天就要上线”的场景来写。

目标效果：

- 你买一台腾讯云服务器
- 把 Annotate 部署上去
- 先用公网 IP 打通
- 再绑定域名
- 最后接 HTTPS

## 1. 去哪里买服务器

打开腾讯云官网，然后进入控制台。

优先购买：

- 轻量应用服务器

不要优先买：

- CVM

原因很简单：

- 轻量应用服务器对新手更友好
- 自带更简单的防火墙和管理界面
- 你的项目当前是单机部署，轻量服务器更省事

## 2. 买什么配置

建议直接买：

- 地域：离你和用户近的地区
- 镜像：Ubuntu 22.04 LTS
- 套餐：2 核 4G 内存起步
- 系统盘：默认即可，最好 60G 以上
- 带宽：5Mbps 起步

如果预算允许，优先把内存买到 4G，不要只盯带宽。

## 3. 购买时要注意什么

在购买页注意这几项：

1. 记录公网 IP
2. 设置 root 密码，或者配置密钥登录
3. 开通后进入防火墙 / 安全组

需要放行端口：

- 22：SSH 登录
- 80：HTTP
- 443：HTTPS

## 4. 怎么登录服务器

Windows 下推荐用：

- PowerShell
- Windows Terminal
- Xshell 或 FinalShell 也可以

登录命令示例：

```bash
ssh root@你的公网IP
```

第一次登录会提示确认指纹，输入 `yes`。

## 5. 服务器到手后先做什么

登录后先执行：

```bash
apt-get update
apt-get upgrade -y
timedatectl set-timezone Asia/Shanghai
```

## 6. 安装 Docker 和 Docker Compose

直接复制执行：

```bash
apt-get update
apt-get install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
chmod a+r /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo \"$VERSION_CODENAME\") stable" > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin nginx certbot python3-certbot-nginx
```

安装完检查：

```bash
docker --version
docker-compose --version
nginx -v
certbot --version
```

## 7. 上传项目代码

推荐把代码放这里：

```bash
/opt/annotate
```

如果你已经有 Git 仓库：

```bash
cd /opt
git clone 你的仓库地址 annotate
cd /opt/annotate
```

如果你没有远程仓库，也可以本地打包上传。

## 8. 先用公网 IP 跑通项目

进入部署目录：

```bash
cd /opt/annotate/deploy/tencent-cloud
cp .env.example .env
```

编辑 `.env`：

```bash
nano .env
```

至少改这几个值：

- `SECRET_KEY`
- `HUANYUAN_API_KEY`
- `CORS_ORIGINS`

如果今天先用公网 IP，写成：

```env
CORS_ORIGINS=http://你的公网IP
```

然后启动：

```bash
docker-compose up -d --build
```

看状态：

```bash
docker-compose ps
docker-compose logs -f backend
```

手机浏览器打开：

```text
http://你的公网IP
```

如果这一步能打开首页，说明主流程已经通了。

## 9. 域名要去哪里买

你有两个选择：

1. 直接在腾讯云买域名
2. 在阿里云、Namecheap、GoDaddy 等平台买域名

如果你是第一次做，建议直接在腾讯云买，省事。

域名买完之后，你至少准备一个域名：

- `app.你的域名.com`

如果你以后准备拆前后端，也可以准备两个：

- `app.你的域名.com`
- `api.你的域名.com`

但当前这套方案更推荐单域名：

- 浏览器访问前端页面
- `/api/*` 由同域名 Nginx 转发给后端

## 10. 域名解析怎么配

去腾讯云 DNS 解析控制台，给你的域名添加一条 A 记录：

- 主机记录：`app`
- 记录类型：`A`
- 记录值：你的服务器公网 IP

保存后等待几分钟到几十分钟生效。

你可以在电脑上测试：

```bash
ping app.你的域名.com
```

如果返回的是你的服务器公网 IP，就说明解析基本生效了。

## 11. 什么时候开始配 HTTPS

域名解析生效后再配 HTTPS，不要在域名还没指到服务器时就急着申请证书。

## 12. HTTPS 怎么做

本仓库已经给你准备了：

- [README.md](README.md)
- [HOST-NGINX-HTTPS.conf.example](HOST-NGINX-HTTPS.conf.example)
- [HOST-NGINX-HTTP.conf.example](HOST-NGINX-HTTP.conf.example)
- [原HTTPS文件缺失，步骤停用](#legacy-deployment-status)

你按下面顺序做：

1. 改 `.env` 里的 `CORS_ORIGINS` 为你的正式域名
2. 原HTTPS覆盖文件缺失：此启动步骤停用，见文首适用边界。
3. 把 `HOST-NGINX-HTTP.conf.example` 复制到 `/etc/nginx/sites-available/annotate.conf`
4. 把里面的域名改成你自己的
5. 建软链接到 `/etc/nginx/sites-enabled/`
6. 执行 `nginx -t`
7. 执行 `systemctl reload nginx`
8. 执行 `certbot --nginx -d app.你的域名.com`
9. 证书签好后，把 HTTP 模板切换成 HTTPS 模板
10. 再次 `nginx -t && systemctl reload nginx`

## 13. 明天上线前最后验收什么

必须测这几件事：

1. 手机浏览器能打开首页
2. 注册能成功
3. 登录能成功
4. 上传文本能成功
5. 上传文件能成功
6. 阅读页点词能成功
7. AI 分析能成功
8. 语笺能保存
9. 复习页能打开
10. 重启服务器后数据还在

## 14. 如果你时间真的来不及

最短路径是：

1. 先买轻量服务器
2. 先不用域名
3. 先不用 HTTPS
4. 先用公网 IP 跑通明天演示

这样风险最低。

然后今晚或明天白天再补域名和 HTTPS。