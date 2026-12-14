---
id: ldap.concept
title: LDAP 集成是什么
type: concept
feature: ldap
scope: admin
locale: zh
aliases:
  - LDAP
  - AD 登录
  - Active Directory
  - 域账号登录
  - 企业目录
  - LDAP 集成
  - LDAP 是什么
  - 单点登录 LDAP
related_tools: []
related_pages: []
prerequisites:
  - 已部署可达的 LDAP / AD 服务
negative:
  - 不支持 OAuth / SAML / OIDC（这页只讲 LDAP）
  - 不支持多 LDAP 域，只能配置 1 个目录连接
  - LDAP 用户没邮箱属性就无法首次登录（会抛「LDAP 用户缺少邮箱属性，请联系管理员配置」）
  - LDAP 用户密码不存到本地，LDAP 用户不能修改邮箱
last_verified: v1.9.66
---

# LDAP 集成是什么

## 定义
LDAP（Lightweight Directory Access Protocol）集成让 DooTask 用企业已有的 LDAP / Active Directory 账号体系做认证。开启后用户在登录页输入企业域账号 + 密码，DooTask 通过 LDAP 协议向目录服务器认证，认证成功后在本地自动创建或合并账号。

实现位于后端 `backend/domains/account_integrations.py`（ldap3 库），配置存在设置表的 `thirdAccessSetting` 分组。

## 关键属性

- **ldap_open** — 总开关；非 `open` 时 LDAP 登录直接按「帐号或密码错误」处理
- **ldap_host / ldap_port** — 目录服务器地址（`ldaps://` 前缀表示启用 SSL；端口默认 389，SSL 默认 636）
- **ldap_user_dn / ldap_password** — 管理员 Bind DN 与密码，用于搜索用户
- **ldap_base_dn** — 搜索基准 DN，限定查找范围
- **ldap_login_attr** — 登录属性，可选 `cn` / `uid` / `mail` / `sAMAccountName` / `userPrincipalName`，其它取值回退为 `cn`
- **ldap_sync_local** — 本地账号反向写入 LDAP 的开关

## 工作流程

1. 用户在 DooTask 登录页输入企业账号 + 密码
2. 后端用管理员 Bind 在 Base DN 下搜索 `(&(objectClass=person)(登录属性=输入值))`，命中多条报「LDAP 登录属性不唯一」
3. 用该条目的真实 DN + 用户输入的密码重新 Bind，失败报「帐号或密码错误」
4. Bind 成功 → 从条目里按 `mail / cn / uid / userPrincipalName` 顺序取第一个合法邮箱
5. 本地按邮箱查找用户：找不到则注册（打上 `ldap` 身份），找到但该账号没有 `ldap` 身份则报「LDAP 邮箱与本地帐号冲突，请联系管理员」
6. 同步昵称（`displayName` / `uid`）与头像（`jpegPhoto`）到本地账号

## 与其他概念的关系

- **本地账号**：被 LDAP 合并的本地账号会打上 `ldap` 身份标记
- **同步本地**（`ldap_sync_local=open`）：本地用户登录时若目录里没有该账号，会在 Base DN 下新建 `person` 条目
- **改密码**：LDAP 用户在 DooTask 里改密码，会写回目录的 `userPassword`

配置入口见 [[system-setting.third-access.howto]] 或 [[ldap.config.howto]]。
