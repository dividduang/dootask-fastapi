---
id: common-faq.upload-image-error.faq
title: 图片预览失败
type: faq
feature: common-faq
scope: end-user
locale: zh
aliases:
  - 图片传上去打不开
  - 图片裂了
  - 缩略图加载不出
  - 显示损坏图标
  - 图片 404
  - 图片预览失败
related_tools: []
related_pages: [file_detail, dialog_image_viewer]
prerequisites: []
negative:
  - 图片入口无法解码的文件在上传阶段就会被拒绝，不会出现「上传成功但预览失败」
  - 没有「重建缩略图」按钮，重传即可
  - 聊天文件不生成独立缩略图，预览直接读原图
last_verified: v1.9.66
---

# 图片预览失败

## 问题
图片成功上传，但消息气泡 / 文件详情显示破图、灰底叹号、加载圈一直转。

## 原因
- **图片本身损坏**：截图工具或传输中断输出不完整的字节
- **浏览器缓存**：之前加载过损坏的图片或旧版本页面
- **下载授权失效**：聊天图片通过 `/api/file/bytes?key=…` 读取，授权过期会报「文件不存在或已过期」；上传者已停用或已不在该会话里会报「没有查看访问权限」
- **服务端解码失败**：头像、聊天贴图、富文本图片上传时服务端用 Pillow 解码并统一转成 PNG，解码失败会直接报「图片数据无效」/「图片格式错误」

## 解决
1. 等几秒后强刷页面（Ctrl/Cmd + Shift + R）绕过缓存
2. 改 PNG / JPG / WEBP 重新上传（HEIC / HEIF 等格式 Pillow 默认不支持）
3. 把图片链接拷出来直接在浏览器打开：能下载但不能渲染 → 图片本身坏；能下能渲染 → 前端缓存问题
4. 重新登录后再打开消息；仍不行让管理员确认上传者是否仍在会话里、账号是否被停用
5. 管理员：`docker compose logs app` 看读取是否报错，并确认磁盘没写满（[[common-faq.upload-disk-full.faq]]）

## 不支持
- 用户端没有「重建缩略图」按钮，重传一次即可
- 改扩展名不能绕过服务端解码校验

通用上传卡顿见 [[common-faq.upload-stuck.faq]]
