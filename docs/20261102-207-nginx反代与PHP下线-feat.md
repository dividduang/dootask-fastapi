# 20261102 207 nginx 反代与 PHP 版下线 —— 把 FastAPI 版放到内网可达的入口

## 1. 本次要解决的问题

2026-11-01 追平后，应用只发布在 `127.0.0.1:18080`，内网同事无法直接访问，只能各自开 SSH 隧道。
同时服务器上仍跑着原厂 PHP 版 DooTask（`dootask-nginx/php/appstore/mariadb/redis-72ca97`，
compose 项目 `/home/dootask`），占用 `25565`/`32768` 两个端口，但它最后一次真实访问是
2026-02-13（之后只剩容器健康检查）。

本次决定：用新的 nginx 容器给 FastAPI 版做反代，端口沿用 PHP 版腾出来的 `25565`(HTTP) 与
`32768`(HTTPS，自签证书)，PHP 栈彻底下线（含容器、卷、镜像）。访问控制按用户选择：**不做认证，
仅内网可达**。

## 2. 改了什么

| 文件 | 内容 | 影响面 |
|---|---|---|
| `deploy/nginx/nginx.conf` | 新增。HTTP/HTTPS 双 server，反代 `app:18080`，WebSocket 透传，`client_max_body_size 100m` | 反向代理 |
| `compose.yaml` | 新增 `nginx` 服务（`PUBLIC_BIND_IP`/`HTTP_PORT`/`HTTPS_PORT`/`NGINX_IMAGE` 可配）；顺带修正 `logging.options.max-files` → `max-file` | 部署编排 |
| `.gitignore` | 忽略 `/deploy/nginx/certs/`（证书不入库） | 仓库卫生 |
| `deploy/README.md` | 新增「Reverse proxy」章节：证书生成、`.env` 键、启动方式与安全边界说明 | 运维文档 |

服务器侧 `.env` 追加：`PUBLIC_BIND_IP=<deploy-host>`、`HTTP_PORT=25565`、`HTTPS_PORT=32768`、
`NGINX_IMAGE=nginx:alpine`。证书由服务器本地生成（`deploy/nginx/certs/server.key|server.crt`，
目录 0700、密钥 0600），不入库。

## 3. 服务器操作实录

```bash
# 1) PHP 栈下线前备份
docker exec dootask-mariadb-72ca97 sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" \
  --all-databases --single-transaction' > /opt/dootask-php-backup/mariadb-all-20261102.sql
docker cp dootask-php-72ca97:/usr/share/dootask /opt/dootask-php-backup/shared_data

# 2) PHP 栈彻底下线（容器 + 卷 + 镜像）
cd /home/dootask && docker compose down -v
docker rmi redis:alpine mariadb:10.7.3 kuaifan/php:swoole-8.0.rc21 dootask/appstore:0.3.9

# 3) 证书 + 反代配置 + 启动
mkdir -p deploy/nginx/certs && chmod 700 deploy/nginx/certs
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout deploy/nginx/certs/server.key -out deploy/nginx/certs/server.crt \
  -subj "/CN=dootask-fastapi.internal" -addext "subjectAltName=DNS:localhost,IP:<deploy-host>"
docker compose config -q && docker compose up -d nginx
```

| 步骤 | 结果 |
|---|---|
| PHP 栈 | 5 个容器删除；卷 `dootask-shared-data-72ca97`、`dootask-redis-data-72ca97` 删除；4 个镜像删除（`nginx:alpine` 保留，`edge443` 在用） |
| 备份 | `mariadb-all-20261102.sql` 7.4 MB、`shared_data` 600 KB，均在 `/opt/dootask-php-backup/` |
| 证书 | `CN=dootask-fastapi.internal`，SAN `DNS:localhost,IP:<deploy-host>`，有效期至 2027-11-01 |
| nginx 容器 | `dootask-fastapi-nginx-1` `Up (healthy)`，`<deploy-host>:25565->80/tcp`、`<deploy-host>:32768->443/tcp` |
| 应用 | `dootask-fastapi-app-1` 未重启，仍是 `20261101-865ee9d-wt` 镜像 |

## 4. 验证数据

从工作站（内网客户端）实测：

```text
http://<deploy-host>:25565/health  → 200 ok
https://<deploy-host>:32768/health → 200 ok
http://<deploy-host>:25565/login   → 200，页面引用 //<deploy-host>:25565/js/build/app.d4008657.js
https://<deploy-host>:32768/login  → 200，页面引用 //<deploy-host>:32768/js/build/app.d4008657.js
GET /js/build/app.d4008657.js      → 200，848,942 字节
```

应用容器内经 nginx 走完整链路（一次性校验脚本，已删除）：

```text
PASS login through nginx
PASS identity through nginx
PASS authenticated WebSocket identity through nginx
```

`docker compose ps`：app / mariadb / redis / nginx 四个服务全部 healthy。

## 5. 踩到的坑

| 症状 | 原因 | 处置 |
|---|---|---|
| `Error response from daemon: unknown log opt 'max-files' for json-file log driver` | json-file 的选项名是 `max-file`（单数）；仓库里 `app` 服务一直写错，旧容器是历史遗留才没暴露 | 仓库与服务器统一改为 `max-file` |
| nginx 容器反复 `Restarting (1)`，`chown("/var/cache/nginx/client_temp", 101) failed` | 服务里 `cap_drop: ALL` 把 master 降权所需的 `CHOWN/SETUID/SETGID` 一并去掉 | `cap_add: [CHOWN, SETUID, SETGID, NET_BIND_SERVICE, DAC_OVERRIDE]`，保留 `no-new-privileges` |
| 页面里的资源地址变成 `//<deploy-host>/js/...`（丢了端口） | 后端按 Host 拼绝对地址，`proxy_set_header Host $host` 会去掉端口 | 改用 `$http_host` 保留端口 |
| 第一次打好的部署包，服务器上前端文件每个多 1 字节 | `git archive` 按 `core.autocrlf=true` 把 LF 转 CRLF | 见 20261101 记录：改用 `git cat-file --batch` 导出 blob 原始字节 |
| `curl -O` 下载的中文文件名落成 `%E9%83%A8…` | `-O` 不解码 URL 百分号编码 | 服务器上用 python `urllib.parse.unquote` 改名 |
| SSH pane 的 root shell 被一次 `Ctrl+C` 打断，落到 `<user>@` 且 `sudo` 要口令 | root shell 是临时提权出来的 | 需要提权时先确认提示符层级，必要时请用户在 pane 里重新 `sudo -i` |

## 6. 遗留项 / 回滚点

- **未做认证**：按用户选择，nginx 不做认证，只靠 `PUBLIC_BIND_IP` 限制在内网可达。仓库 README 的
  安全门禁仍然成立——此实例不是「production ready」，面向范围扩大前应先加一层真实鉴权。
- 证书是自签，浏览器会提示不受信任；正式域名与 CA 到位后应替换。
- PHP 版源码目录 `/home/dootask` 保留（未删除），数据库与上传件备份在 `/opt/dootask-php-backup/`；
  若确认不再需要，可按该目录的 compose 重新拉起（卷已删，需先 `init-db`）。
- 回滚 nginx：`.env` 里去掉 `PUBLIC_BIND_IP` 等键并 `docker compose stop nginx`，应用仍可通过
  `127.0.0.1:18080` 隧道访问；`compose.yaml` 与 `deploy/nginx/` 可从 Git 回退。
