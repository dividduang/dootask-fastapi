---
id: common-faq.deploy-perf.faq
title: DooTask 系统性能慢 / 卡 / 加载时间长
type: faq
feature: common-faq
scope: admin
locale: zh
aliases:
  - 系统卡
  - 加载慢
  - 响应慢
  - 性能差
  - 任务列表打开慢
  - 消息发送延迟
  - 服务器压力大
  - CPU 100%
related_tools: []
related_pages: []
prerequisites:
  - 部署机可以执行 docker compose 命令
negative:
  - 后端固定单 worker 运行，不能靠加 worker / 加副本提速
  - 没有内置的性能监控面板，只能看容器指标和日志
  - 全文搜索依赖单独部署的 Manticore 服务，没配置时搜索接口直接报错
last_verified: v1.9.66
---

# DooTask 系统性能慢 / 卡 / 加载时间长

## 问题
打开任务列表 / 消息会话 / 仪表盘明显变慢，CPU / 内存占用高，多人操作时卡顿。

## 先看哪里
1. `docker compose ps`：容器是否都在运行、有没有反复重启
2. `docker stats`：app / mariadb / redis / nginx 哪个吃满 CPU 或内存
3. `docker compose logs --tail=100 app`：后端有没有异常堆栈

## 常见原因

**应用进程**
- 后端固定单 worker 运行（定时任务模型只支持一个 worker），大文件合并、图片转码、搜索都会占住这个进程

**数据库**
- 消息、任务表数据量大时慢查询集中在 MariaDB
- 全文搜索依赖单独配置的 Manticore 服务（`MANTICORE_URL`），未配置时搜索接口报「Manticore搜索服务未配置」

**资源不足**
- 四个容器共用一台主机，mariadb / redis 要留足内存
- 静态资源也由应用进程提供，没有单独的静态缓存层

**nginx 反代**
- 上游超时 `proxy_read_timeout` / `proxy_send_timeout` 为 300s

## 解决步骤
1. 先量化：`docker stats` 找出瓶颈容器
2. 加 CPU / 内存（最简单）
3. MariaDB 换到更强的机器，改 compose 里的连接配置
4. 需要全文搜索时单独部署 Manticore 并配置 `MANTICORE_URL`

## 不要做
- 不要为了提速自行给 app 起多个副本或多个 worker，会破坏定时任务模型
- 不要在生产环境留 `APP_DEBUG=yes`

## 相关
- 全局搜索：[[common-faq.search-no-result.faq]]
- 磁盘满：[[common-faq.deploy-storage.faq]]
