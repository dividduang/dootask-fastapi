---
id: common-faq.upload-size-limit.faq
title: 文件超大上传失败
type: faq
feature: common-faq
scope: end-user
locale: zh
aliases:
  - 文件太大
  - 文件超过限制
  - 上传失败 413
  - 文件大小超限
  - 大文件传不上
  - 超出文件大小限制
related_tools: []
related_pages: [file_upload, dialog_send_file]
prerequisites: []
negative:
  - 单个上传请求受系统设置和 nginx 双层限制，前端的「最大尺寸」提示只是友好封装
  - 10MB 及以上的文件已自动走分片上传，不需要手动拆包
  - 同一 hash 文件可秒传命中，但仍受系统设置的单文件上限约束
last_verified: v1.9.66
---

# 文件超大上传失败

## 问题
拖文件或选文件后立即报「超出文件大小限制」「文件过大」「413 Request Entity Too Large」，或上传到 99% 突然失败。

## 原因
DooTask 文件上传受三层限制：

- **系统设置** `file_upload_limit`（MB，默认 1024）：后端在上传初始化和写入时都校验，超出报「文件大小超限」；分片上传在初始化时还叠加 10GB 硬上限
- **nginx**：`client_max_body_size 100m`，限制单个请求体，超出返回 413
- **图片入口**：服务端把图片转成 PNG 后再存，转码结果上限 64MB

任何一层超出都会拒收。出错信息以最先拒绝的那层为准。

## 解决
1. 10MB 以内的文件直接整包上传；10MB 及以上自动走分片上传（每片 5MB），所以大文件不受 nginx 单请求 100m 的限制
2. 同一文件（同 hash + 同大小）之前传到过文件柜时直接秒传，不再上传字节
3. 中途断网或刷新页面，重新选同一文件会跳过已上传分片继续传
4. 管理员需要更大上限：「系统设置 → 文件与存储 → 上传与媒体处理 → 文件上传限制」填 MB 数（如 `5120`=5G），见 [[system-setting.file-upload-limit.howto]]

## 不支持
- 续传只在本机本浏览器内有效（索引存在 localStorage，24 小时过期；服务端上传会话 1 天过期）
- 分片上传必须登录
- 不区分图片 / 视频 / 文档，统一走 `file_upload_limit`

[[file.upload.howto]] 给普通用户看上传入口
