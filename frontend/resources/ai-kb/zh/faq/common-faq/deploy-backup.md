---
id: common-faq.deploy-backup.faq
title: 怎么备份 DooTask 数据
type: faq
feature: common-faq
scope: admin
locale: zh
aliases:
  - 数据备份
  - 怎么备份
  - 备份数据库
  - 备份附件
  - 定期备份
  - 怎么导出全部数据
  - 怎么迁移到新服务器
related_tools: []
related_pages: []
prerequisites:
  - 部署机可以执行 docker compose 命令
negative:
  - 没有「一键全量备份」按钮，也没有内置备份 / 还原命令
  - 只有全新空库的初始化命令，没有升级迁移脚本
  - 备份文件不会自动归档到外部存储，要自行同步
last_verified: v1.9.66
---

# 怎么备份 DooTask 数据

## 完整备份包含四部分
1. **数据库**：MariaDB 命名卷 `mariadb-data`（所有任务、项目、消息、用户数据）
2. **应用数据卷** `app-data`：容器内 `/data/storage`（上传的文件内容）与 `/data/appstore`
3. **Redis**：命名卷 `redis-data` 与 `.runtime/docker/redis.conf`
4. **配置与密钥**：`.env`（数据库密码、`CSRF_SECRET`、`PGP_STORAGE_KEY`）和 `deploy/nginx/certs` 证书

## 怎么备份
- 数据库：在 `mariadb` 服务容器内用 MariaDB 自带的 `mariadb-dump` 导出 SQL
- 应用数据卷：停写或用卷快照打包 `/data/storage`
- 配置：直接复制 `.env`、`.runtime/docker/redis.conf`、`deploy/nginx/certs`

## 定期自动备份
用 crontab 定时执行上面的导出与打包，再用 rsync / rclone 同步到 S3 / OSS / NAS 等外部存储。

## 恢复
本项目只有全新空库的初始化命令（`python -m backend.manage init-db`，遇到非空库会拒绝执行），没有还原命令。还原需要运维准备空库、导入 SQL、还原数据卷，再启动服务。

## 不要做
- 不要执行 `docker compose down -v`：会删掉全部命名卷，数据不可恢复
- 不要只备份数据库不备份 `app-data`：附件、头像等文件内容都在应用数据卷里
- 不要弄丢 `.env` 里的 `PGP_STORAGE_KEY`：端到端加密消息的私钥是用它加密存放的，丢了就解不开

## 相关
- 磁盘占用：[[common-faq.deploy-storage.faq]]
