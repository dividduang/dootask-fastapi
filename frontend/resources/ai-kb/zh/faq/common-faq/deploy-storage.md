---
id: common-faq.deploy-storage.faq
title: 磁盘占满 / DooTask 数据目录变大怎么办
type: faq
feature: common-faq
scope: admin
locale: zh
aliases:
  - 磁盘满了
  - 数据目录太大
  - 存储卷太大
  - 数据库占空间
  - 日志文件过大
  - DooTask 越用越大
  - 清理空间
related_tools: []
related_pages: []
prerequisites:
  - 部署机可以执行 docker 命令
negative:
  - 不要手动删应用数据卷里的文件，会导致已上传附件失效
  - 不要清空数据库表，应通过任务回收站、消息删除等业务操作清理
  - 上传的文件内容不按时间自动删除
last_verified: v1.9.66
---

# 磁盘占满 / DooTask 数据目录变大怎么办

## 问题
服务器磁盘越来越满，DooTask 占了大头，想清理释放空间。

## 主要占用点

| 位置 | 内容 | 能否清理 |
|---|---|---|
| `app-data` 卷 `/data/storage/blobs` | 上传的文件内容（按内容哈希命名，不可变） | 不能直接删 |
| `app-data` 卷 `/data/storage/staging` | 写入时的临时文件 | 由定时任务清理 |
| `mariadb-data` 卷 | 数据库 | 不能直接删 |
| `redis-data` 卷 | Redis 持久化 | 不建议直接删 |
| 容器日志 | json-file 驱动，10m × 3 轮转 | 自动轮转 |

## 自动清理
- 回收站里的文件记录超过 `AUTO_EMPTY_FILE_RECYCLE` 天（默认 365）由每小时任务删除
- 过期的上传会话、下载授权记录每小时清理
- `staging` 里超过 `AUTO_EMPTY_TEMP_FILE` 天（默认 30）的临时文件会被删除
- `blobs` 里的文件内容不按时间自动删除

## 解决
1. `df -h` 确认是宿主机根盘还是数据卷所在盘
2. `docker system df` 看镜像 / 容器 / 卷占用
3. 清不再使用的镜像：`docker image prune`（不要加 `--volumes`）
4. 业务侧：把大文件归档到外部存储后在回收站彻底删除

## 不要做
- 不要 `docker compose down -v`：会删掉全部命名卷
- 不要直接删 `blobs` 下的文件：消息、任务附件的引用会失效
- 不要直接清空 `users` 等核心表，依赖关系会断

## 相关
- 备份：[[common-faq.deploy-backup.faq]]
