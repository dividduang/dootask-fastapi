# LDAP 配置由 .env 自动引导

## 目标
部署目录（AD/LDAP）参数原本只在「第三方接入」页面手工填写，页面与仓库 `.env`（历史 PHP 变量名）两处容易漂移。本次把 `.env` 接成后端启动时的配置来源：进程启动即把文件翻译成 `settings` 表 `thirdAccessSetting` 分组，页面不再是必填项。

## 实现
- 新增 `backend/ldap_env.py`：
  - `parse_env_file` 解析 PHP 风格 `.env`（`KEY = 'value'`、`KEY="value"`、JSON 数组、注释行）；
  - `domain_root` 把多个 Base DN 归一为公共域根（`DC=example,DC=com`），因为 `.env` 列出的两个容器并不覆盖目录里的全部用户；
  - `build_config` 映射为 `ldap_open`/`ldap_host`/`ldap_port`/`ldap_user_dn`/`ldap_password`/`ldap_base_dn`/`ldap_login_attr`；
  - `sync` 在 lifespan 内写库，值相同则不写（重启幂等）。
- `backend/config.py` 增加 `env_file`（默认仓库根 `.env`，可用 `DOOTASK_ENV_FILE` 覆盖）；`backend/main.py` 在 `db.configure` 之后调用 `ldap_env.sync`。
- 新增 `backend/tests_ldap_env`（6 项单元测试）：PHP 风格解析、域根归一、字段映射、单 Base DN 与 `ldaps://` 默认端口、凭据不全不产出配置、登录属性白名单。

## 规则与边界
- 只覆盖文件里给出的字段；`ldap_sync_local` 等页面已保存的值保持不变。
- 文件缺失、凭据不全、或 `DOOTASK_LDAP_FROM_ENV=off` 时完全不写库，此时仍可在页面手工维护。
- 登录检索属性默认 `mail`（AD 中 `cn`/`sAMAccountName` 是账号名，`mail` 才是可登录邮箱），可用 `LDAP_Login_Attr` 显式指定，仅接受 `cn`/`uid`/`mail`/`sAMAccountName`/`userPrincipalName`。
- `.env` 含服务账号明文口令，已被 `.gitignore` 忽略，不入库。

## 实测证据（真实 AD，本机隔离环境）
1. 启动前把库中 `thirdAccessSetting` 改成陈旧值（`ldap_open=close`、`ldap_base_dn=OU=STALE,DC=example,DC=com`、`ldap_login_attr=cn`），重启后被 `.env` 覆盖为 `open` / `DC=example,DC=com` / `mail`。
2. 删除该行后重启 → 行被重新创建为同一份 `.env` 派生值。
3. 再次重启 → `settings.updated_at` 未变，确认无重复写入。
4. 覆盖后 LDAP 登录复测：`testldap` 验证通过；错误口令 → 「帐号或密码错误」；正确口令 → 「登录成功」，`identity=ldap`、昵称取自 `displayName`；用该 token 请求 `users/info` 成功。
5. 浏览器真实登录页登录成功并进入仪表盘（标题「夜深了，<昵称>」）。

## 本机运行前提（本次补齐，均在被忽略目录）
`.venv`（锁文件安装）、`.runtime/runtime.env`、`.runtime/redis.conf`、`.runtime/backend.env`；WSL `Ubuntu-22.04` 缺 `/etc/resolv.conf` 已补 DNS；官方 Docker Hub 不可达，MariaDB/Redis 镜像经 `docker.m.daocloud.io` 按锁定 digest 拉取，落地镜像 ID 与 `.runtime/compose.yaml` 固定值一致。

## 未覆盖
LDAP 反向同步（`ldap_sync_local`）、AD 组/部门映射、改密回写 AD（`ldap_update`）、LDAPS 证书校验路径。
