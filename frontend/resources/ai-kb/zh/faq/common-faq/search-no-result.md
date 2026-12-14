---
id: common-faq.search-no-result.faq
title: 全局搜索没结果 / 搜索功能不可用
type: faq
feature: common-faq
scope: end-user
locale: zh
aliases:
  - 搜不到东西
  - 全局搜索没结果
  - 搜索为空
  - manticore 没装
  - 搜索功能用不了
  - 搜索失效
related_tools: []
related_pages: []
prerequisites: []
negative:
  - 全局搜索默认不带全文搜索引擎，需单独部署 Manticore 服务
  - 没启用 Manticore 时退化为数据库模糊匹配，只能搜简单关键字且速度慢
  - 没有手动重建索引的界面入口，索引由后台任务维护
last_verified: v1.9.66
---

# 全局搜索没结果 / 搜索功能不可用

## 问题
- 顶部搜索框输关键字转圈或显示「无结果」
- 历史消息 / 任务 / 文件搜不到
- 同义词模糊搜索完全无效

## 原因
全局搜索的索引由 Manticore Search 提供：

| 状态 | 表现 |
|---|---|
| 未启用 Manticore | 退化为数据库模糊匹配，只按名称 / 描述等字段包含关键字，慢且弱 |
| 启用但服务不可达 | 搜索报错（如「Manticore搜索服务未配置」或 Manticore 返回的错误） |
| 索引未建好 | 新数据能搜，老数据搜不到 |

后端按「是否装了 `manticore` 应用或是否配置了 `MANTICORE_URL`」判断是否启用。

## 解决

**启用搜索（管理员）**
由运维部署 Manticore 服务，并在部署环境里配置 `MANTICORE_URL`。

**索引**
索引表由后台任务创建与重建（按 100 条一批回填），没有手动重建的界面入口。

**看后端日志**
`docker compose logs app`，过滤 `Manticore`。

## 不支持
- 不支持自定义同义词词典
- 不支持搜索权限到字段级（只到「可见用户」）
- 部分插件数据（如审批表单）不进索引

## 相关
- 性能慢：[[common-faq.deploy-perf.faq]]
- 插件不工作：[[common-faq.plugin-not-loaded.faq]]
