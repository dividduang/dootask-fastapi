---
id: ldap.troubleshoot.faq
title: LDAP 连接 / 同步失败排查
type: faq
feature: ldap
scope: admin
locale: zh
aliases:
  - LDAP 连接失败
  - LDAP 同步失败
  - LDAP 登录不上
  - LDAP 验证失败
  - 测试 LDAP 报错
  - LDAP 用户登录不了
  - LDAP 用户没邮箱
  - LDAP 端口连不上
  - sAMAccountName 找不到
related_tools: []
related_pages: []
prerequisites: []
negative:
  - 后端把目录异常统一转成固定提示，不向前端返回原始报文
  - 没有专门的 LDAP 测试用户接口，只能用「测试链接」验通管理员绑定
  - LDAPS 证书必须能通过校验，后端不提供跳过校验或自带证书管理
last_verified: v1.9.66
---

# LDAP 连接 / 同步失败排查

## 问题
- LDAP 设置页点「测试链接」提示「验证失败」/「LDAP连接或认证失败」/「LDAP服务未配置」
- 域账号登录报「帐号或密码错误」，或提示「LDAP 用户缺少邮箱属性，请联系管理员配置」
- 报「LDAP 登录属性不唯一」「LDAP 邮箱与本地帐号冲突，请联系管理员」「LDAP更新失败」「LDAP帐号不存在」「LDAP同步失败」

## 先检查配置（最常见）
打开 LDAP 设置页逐项核对：「LDAP 地址」（Host）、「LDAP 端口」（默认 389）、「Base DN」、「User DN」（绑定 DN）、「密码」、「登录属性」，改完点「测试链接」验证；并确认网络 / 防火墙放通后端容器到 LDAP 的端口。

部署时也可以由环境文件（`DOOTASK_ENV_FILE`）里的 `LDAP_SERVER` / `LDAP_Bind_DN` / `LDAP_Bind_DN_PASSWORD` / `LDAP_Base_DN` / `LDAP_PORT` / `LDAP_Login_Attr` 在启动时写入这些设置；`DOOTASK_LDAP_FROM_ENV=off` 可关闭。

注意：LDAP 用户在**首次登录 DooTask 时**才同步创建本地账号，没有批量预同步，成员列表暂时看不到 LDAP 用户属正常，见 [[ldap.sync.howto]]。

## 1. 管理员绑定失败（验证失败）
- 地址只写域名 / IP；带 `ldaps://` 前缀才会启用 SSL，且证书必须通过校验
- 端口：明文 389 / SSL 636（连接超时 15 秒、接收超时 20 秒）
- User DN 写完整 `cn=admin,dc=example,dc=com`（不是 `admin`）
- 防火墙是否放行后端容器到 LDAP 服务器

## 2. 用户搜不到（登录账号密码错误）
- 「登录属性」选错？AD 一般要选 `sAMAccountName`，OpenLDAP 一般 `uid` 或 `cn`；不在允许列表里的取值会回退成 `cn`
- Base DN 太窄，没覆盖到用户所在 OU
- 搜索命中多条会报「LDAP 登录属性不唯一」
- 用户在 LDAP 实际禁用 / 锁定

## 3. 用户没邮箱 / 邮箱冲突
后端按 `mail / cn / uid / userPrincipalName` 顺序取第一个合法邮箱；新建本地账号时一个都没有就报「LDAP 用户缺少邮箱属性，请联系管理员配置」，给用户补全 `mail` 即可。目录里的邮箱已对应一个没有 `ldap` 身份的本地账号时报「LDAP 邮箱与本地帐号冲突，请联系管理员」。

## 4. 反向同步失败（「LDAP同步失败」）
- 管理员账号是否有写权限到 Base DN
- Schema 是否允许 `person` + `top` 这两个 objectClass（写入 `cn` / `sn` / `uid` / `userPassword` / `displayName` / `mail`）

## 5. 改资料写不回目录
管理员在成员管理里改昵称 / 职业 / 电话 / 密码时会同步到目录；失败报「LDAP更新失败」，按四个邮箱类属性都找不到该账号时报「LDAP帐号不存在」。


详细配置参考 [[ldap.config.howto]]，同步机制见 [[ldap.sync.howto]]。
