---
id: common-faq.account-forget-password.faq
title: 忘记密码怎么办
type: faq
feature: common-faq
scope: end-user
locale: zh
aliases:
  - 忘记密码
  - 重置密码
  - 找回密码
  - 密码忘了
  - 没法登录怎么改密码
  - 管理员怎么重置成员密码
related_tools: []
related_pages: []
prerequisites: []
negative:
  - 没有自助找回：登录页的「重置密码」只提示「请联系管理员！」
  - LDAP / 域账号的密码在域控修改
  - 管理员自己忘密码时没有命令行重置工具
last_verified: v1.9.66
---

# 忘记密码怎么办

## 问题
忘了 DooTask 登录密码，要如何重置。

## 登录页的「重置密码」
登录页「忘记密码了？重置密码」点开后只弹出提示「请联系管理员！」。系统没有发重置邮件、也没有验证码找回的自助流程，密码只能由管理员重置。

## 管理员侧重置
1. 系统管理员进「成员管理」找到该用户
2. 编辑该成员，在密码栏填新密码并保存（默认要求该成员下次登录后自行修改）
3. 私下告知；改密后该成员已登录的设备会被强制下线

## LDAP / 域账号
域账号密码由目录服务保管：找公司 IT 在域控重置，再回 DooTask 用新密码登录。管理员在成员管理里给 LDAP 用户改密码时，开启 LDAP 的部署会把新密码同步写回目录。

## 不要做
- 不要给所有用户用同一个临时密码
- 管理员自己忘密码时没有现成命令可用（`backend/manage.py` 只有新库初始化 `init-db`），需由运维直接处理

## 相关
- 登不进去：[[common-faq.account-cant-login.faq]]
- 邮件收不到：[[common-faq.account-email-not-verified.faq]]
