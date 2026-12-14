---
id: common-faq.deploy-ssl.faq
title: HTTPS / SSL 证书怎么配
type: faq
feature: common-faq
scope: admin
locale: zh
aliases:
  - 配 SSL
  - 装 HTTPS
  - 证书过期
  - 证书续期
  - 自签证书
  - https 配置失败
  - 浏览器不安全提示
related_tools: []
related_pages: []
prerequisites:
  - 部署机可以执行 docker compose 命令
  - 对外端口已在防火墙 / 安全组放行
negative:
  - 没有内置的证书申请 / 自动续期工具，证书要自己准备
  - 自带的 nginx 配置只挂载一份证书，不支持一个实例跑多域名
  - 自签证书浏览器会报「不安全」，仅适合内网测试
last_verified: v1.9.66
---

# HTTPS / SSL 证书怎么配

## 问题
- 想把访问从 http:// 升到 https://
- 证书过期要换
- 配完 https 浏览器还提示不安全

## 怎么配
HTTPS 由 compose 里的 `nginx` 服务终止，证书放在 `deploy/nginx/certs/`（该目录不入库），挂载到容器内的 `/etc/nginx/certs/server.crt` 与 `server.key`：

1. 内网 / 测试用自签证书：`openssl req -x509 -nodes -newkey rsa:2048 -days 365 -keyout deploy/nginx/certs/server.key -out deploy/nginx/certs/server.crt -subj "/CN=<域名>" -addext "subjectAltName=DNS:<域名>,IP:<服务器IP>"`，私钥权限设为 600
2. 有正式证书时，把 crt / key 改名成 `server.crt` / `server.key` 放进同一目录
3. 在 `.env` 里把 `PUBLIC_BIND_IP` 指向要对外的地址，并确认 `HTTPS_PORT`
4. `docker compose up -d --wait nginx`

## 续期
没有自动续期：证书到期前重新生成或替换 `deploy/nginx/certs/` 下的文件，再 `docker compose restart nginx`。

## 配置失败常见原因
- 证书 / 私钥文件名或路径不对（容器内是 `/etc/nginx/certs/`）
- 防火墙 / 安全组没放行 HTTPS 端口
- 证书 CN / SAN 与访问域名不一致
- nginx 容器起不来：`docker compose logs nginx`

## 仍提示不安全
- 证书链不完整（缺中间证书）
- 域名与证书 SAN 不一致
- 清浏览器缓存 / 无痕模式
- WebSocket 没升级到 wss → [[common-faq.sync-websocket-disconnect.faq]]

## 不支持
- 不支持一个实例跑多域名
- 不支持泛域名证书自动签
