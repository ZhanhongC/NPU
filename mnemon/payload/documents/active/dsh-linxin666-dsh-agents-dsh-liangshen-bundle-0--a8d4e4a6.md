---
id: "a8d4e4a6-7b5d-4bdd-98a6-47b32ca2305c"
title: "DSH 桌面版安装 @linxin666/dsh-agents 与 dsh-liangshen bundle（0.4.21 已激活）"
description: "桌面 profile 以 bundle patch 方式装入 dsh-agents / dsh-liangshen 的做法与验证点，以及市场提示升 0.4.22 时的引擎版本前置条件。"
status: "active"
created_at: "2026-12-02T14:24:21.614Z"
updated_at: "2026-12-02T14:24:21.614Z"
content_hash: "84beeb6d7f88c7f304ab6c104858f062b5a11c3e32c2d6bc481a7beb483769ec"
source_paths:
  - "~/.dsh/profiles/desktop/cordis.patch.yml"
  - "~/.dsh/profiles/desktop/package.json"
  - "~/.dsh/profiles/desktop/.dsh-market/log.ndjson"
session_ids:
  - "mnemon-review-v1-c52bf323-919d-4772-a397-0f0668a762f8"
memory_body_ids:
  []
---

# 安装 @linxin666/dsh-agents 与 @linxin666/dsh-liangshen（2026-12-02，已生效）

## 结论
两个 bundle 均已装入桌面 profile 并在运行实例中激活：磁盘与 `package.json` 依赖都固定为 `0.4.21`，loader 里对应两行 `enabled: true` / `fiberPhase: "active"`，无 error。

## 接入方式（bundle patch，非独立 app）
- 仓库/包结构：`package.json` 里 `dsh.bundle.patch: "./cordis.patch.yml"`，`dsh.client.inject` 声明 `@deepseek-ai/dsh-client-connection`、`dsh-client-ui-renderer`、`dsh-client-ui-settings`、`dsh-api-remotes`、`dsh-api-session-controller`，`platform: web`，另有 `dsh.engines.dsh` 版本要求。
- `cordis.patch.yml` 只有一条 `insert`，按包名插一行裸插件（node 半在 host 进程运行，向 agent-preset registry 声明内置 LiangShen preset；浏览器半只有 composer 入口与设置卡）：
  ```yaml
  - insert:
      - id: liangshen
        name: '@linxin666/dsh-liangshen'
  ```
- profile 目录是 `~/.dsh/profiles/desktop/`；`cordis.yml` 是空数组根，只改 `cordis.patch.yml`。

## 验证点（可复用）
1. 版本：读 `package.json` 依赖 + `node_modules/@linxin666/*/package.json`，两者一致才算固定（本例均 `0.4.21`）。
2. 运行态：`list_plugins` 输出里应出现两行且 `fiberPhase: "active"`、无 error —— `include:dsh-agents` → `@linxin666/dsh-agents`，`include:liangshen` → `@linxin666/dsh-liangshen`。
3. 功能自检：`squads_list` 返回 `{"ok":true,"squads":[]}` 表示 dsh-agents 的 host 侧已注册并响应；`~/.dsh/dsh-agents/ledger.json.lock` 在启动时被写入说明已初始化。
4. 重启确认：userData 下 SingletonLock 时间戳变化、GUI 端口变化；`.dsh-market/log.ndjson` 在启动后不应新增 `update-compat` / 跳过记录。

## 注意事项：市场里的 0.4.22
市场仍会提示这两个包可升到 `0.4.22`，但该版本要求 `@deepseek-ai/dsh >= 0.2.3-alpha.2`。升级前先确认本机 host 版本；不满足时点更新会再次被拒或装回不兼容版本（此前的拒绝记录出现在 11-25 那次升级尝试）。判断依据是各包 `dsh.engines` 字段，而不是市场提示。
