---
id: common-faq.sync-websocket-disconnect.faq
title: WebSocket 频繁断开 / 消息推送不再实时
type: faq
feature: common-faq
scope: end-user
locale: zh
aliases:
  - WebSocket 断了
  - 已断开
  - 一直在重连
  - ws 掉线
  - 长连接断开
  - 实时连接失败
  - 消息不推送了
related_tools: []
related_pages: []
prerequisites: []
negative:
  - 没有手动「重连」按钮，断开后每 3 秒自动重连
  - 登录状态失效时重连不会成功，只能重新登录
  - 超过 1 天仍未送达的推送不再补发
last_verified: v1.9.66
---

# WebSocket 频繁断开 / 消息推送不再实时

## 问题
新消息、任务变更不再实时到达，连接反复断开重连。

## 常见原因 + 排查

**1. 登录状态失效**
连接用登录 token 鉴权（`/ws?action=web&token=…`）。token 过期、被强制下线或账号被停用时，服务端会下发错误并关闭连接（关闭码 1008），此时自动重连不会成功。

**2. 反向代理没透传升级头**
nginx 必须转发 `Upgrade` / `Connection` 头。项目自带的 `deploy/nginx/nginx.conf` 已配置，并把 `proxy_read_timeout` / `proxy_send_timeout` 设为 300s；自行改过代理配置后断开，先查这两项。

**3. 客户端网络不稳定**
- 公司代理 / 防火墙拦截长连接
- 移动设备切 WiFi / 蜂窝网络会触发重连
- 浏览器标签页长时间在后台会被系统挂起

**4. 后端异常**
服务端发送失败或数据库异常时会以 1011 关闭连接，管理员看 `docker compose logs app`。

## 解决
1. 刷新浏览器；前端在断开后每 3 秒自动重连一次
2. 仍然连不上 → 重新登录（token 失效时只有重新登录能恢复）
3. 管理员：检查 nginx 的 Upgrade 透传与超时设置
4. 桌面端 / 移动端 App 杀进程重开

## 断线期间的消息
推送先写入数据库并保留 1 天，重连成功后服务端会把没送达的推送补发，已送达的不再重发。

## 相关
- 任务不同步：[[common-faq.sync-task-not-update.faq]]
- 部署性能：[[common-faq.deploy-perf.faq]]
