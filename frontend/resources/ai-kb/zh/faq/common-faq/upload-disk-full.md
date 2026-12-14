---
id: common-faq.upload-disk-full.faq
title: 服务器存储满
type: faq
feature: common-faq
scope: admin
locale: zh
aliases:
  - 磁盘满
  - 存储空间不足
  - 服务器满了
  - No space left
  - 文件写不进
  - 上传失败磁盘
related_tools: []
related_pages: []
prerequisites:
  - 需要服务器 shell 权限
negative:
  - 没有「按用户配额」机制，任何用户都可用满全部存储
  - 没有内置的「自动清理 N 天前附件」策略
  - 没有 web 界面查询「谁占用最多」，需要在服务器命令行统计
last_verified: v1.9.66
---

# 服务器存储满

## 问题
所有用户都报上传失败，错误日志包含 `No space left on device`、`disk full`、`ENOSPC`。聊天图片发不出，文件中心打不开新文件。

## 原因
后端把上传内容写进应用数据卷（容器内 `/data/storage`：`blobs/` 按内容哈希存放，`staging/` 是写入临时目录）。同一台宿主机上还放着 MariaDB 卷、Redis 卷、镜像层和容器日志，任一卷写满都会让写入立刻失败。

常见膨胀源：
- 文件中心累积多年的大附件
- 聊天图片 + 视频未清理
- Office / 白板文档的历史版本（每改一次留一份）
- 上传中断留下的分片（会话记录会过期清理，内容仍留在 `blobs/`）
- MariaDB 慢日志 / binlog 未限制

## 解决
1. `df -h` 看是宿主机根盘满还是数据卷所在盘满
2. `docker system df` 看镜像 / 容器 / 卷占用
3. 临时释放：`docker image prune` 清不再使用的镜像；容器日志已由 json-file 驱动限制为 10m × 3
4. 长期：业务侧删除超大老文件并清空回收站；给 MariaDB 配 binlog 轮转

## 不支持
- 没有按用户配额功能
- 无内置「自动清理 N 天前」策略；要做需写定时脚本
- 写满时已收到的消息和任务不会丢，只是新上传暂时失败；恢复空间后即可继续上传，无需重启容器

## 相关
- 磁盘占用：[[common-faq.deploy-storage.faq]]
