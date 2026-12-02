---
id: "fe9ca103-c45d-4b8b-ae6a-c1bdcc7cd0d1"
title: "DSH macOS 桌面版版本回退实操：alpha.3→alpha.2 与「上下文」重复标签的归因排除"
description: "本机实测的 DSH 桌面版回退手顺：rollback-dsh.sh 必须在终端手动跑（后台 job 随应用退出被杀）、日志/备份路径与签名校验、alpha.3 残留清理边界，以及重复「上下文」标签并非 alpha.3 引入的证据与临时解法。"
status: "active"
created_at: "2026-11-29T13:26:58.985Z"
updated_at: "2026-11-29T13:26:58.985Z"
content_hash: "b3c83f692d02937d18ad15c3790cbcde1ecd710d2f6c01bcc99a4613f01d6a4b"
source_paths:
  - ".dsh-update/rollback-dsh.sh"
  - ".dsh-update/rollback.log"
  - ".dsh-update/rollback-dsh.command"
session_ids:
  - "mnemon-review-v1-d1b91452-dbd0-4527-80ee-98fc35bffece"
memory_body_ids:
  []
---

# DSH macOS 桌面版回退（2026-11-29 实测，0.2.3-alpha.3 → 0.2.3-alpha.2）

## 关键教训：回退脚本不能在应用内后台跑
第一次尝试把 `rollback-dsh.sh` 作为后台进程从 DSH 会话里启动，结果**应用退出时后台进程被一并终止**：`rollback.log` 只留下 `21:20:59 rollback start` 的快照行，没有 `app exited` / `swapped`，应用仍是 alpha.3，`~/.dsh-backup/` 也没生成 alpha3 备份目录。

可用做法是**在系统「终端」里手动执行**（或 Finder 双击 `.command`）：

```bash
bash ~/DSH/.dsh-update/rollback-dsh.sh
```

出现「等待 DSH 退出中…」后按 **Cmd+Q** 退出 DSH；脚本检测到应用退出后换入目标版本并自动重开。先 Cmd+Q 再跑命令也可以——`rollback-dsh.sh` 第 34 行的等待条件就是 `pgrep -f "DeepSeek Harness.app/Contents/MacOS"`，应用已退出则立即继续。

## 脚本自带的安全校验（失败即中止，不动现有应用）
- 校验 `~/.dsh-backup/` 里备份的 `CFBundleShortVersionString` 是否为目标版本（本例 alpha.2），不符则 abort。
- 暂存副本再次 `codesign` 校验后才 swap。
- 日志：`/Users/chen/DSH/.dsh-update/rollback.log`。

成功日志形态（本次）：
```
21:23:58 app exited
21:24:03 staged copy verified
21:24:03 swapped, installed version now: 0.2.3-alpha.2 (alpha3 kept at /Users/chen/.dsh-backup/DeepSeek Harness-alpha3-20261129-132358.app)
21:24:04 reopened
```
收尾复核：`PlistBuddy -c 'Print :CFBundleShortVersionString'` + `codesign --verify --deep --strict`。

## 「上下文」标签重复：与本轮更新无关
回退后同位置仍有两个「上下文」标签，说明**重复标签在 alpha.2 就已存在，不是 alpha.3 引入的回归**，更新本身没问题（截图逐像素比对确认是新抓的图，非旧图缓存）。

- 标签栏实际为：`对话 / 轨迹 / 上下文 / 上下文 / 编队`。
- 可搜到的插件里只有 `~/.dsh/profiles/desktop/node_modules/dsh-context/lib/client.js` 定义了 `"tab.context": 上下文`（`"tab.fleet": 编队` 同源）；另一份「上下文」来自应用内置页面，属两份入口并存。
- 消除办法：在 dsh-context 设置里把「上下文面板入口」由「标签页」改为「侧边栏」或「隐藏」，只留一个。

## 残留清理的边界
- 可删：`~/DSH/.dsh-update/` 下的 dmg（本例 267M）、`install-dsh.sh`、`install.log`、`/tmp/dsh-install-mnt`。
- 建议保留：`rollback-dsh.sh` / `.command` / `rollback.log` 作为回退能力与存证。
- `~/.dsh-backup/` 中 alpha.3 应用（约 1.0G）与 `profile-alpha3-*` 快照可移入废纸篓（清空后才真正释放）；删前用 PlistBuddy 复核版本号。
- CC Safety Net 会拦 `rm -rf` 工作区外路径（规则 `rm.recursive-force-outside-cwd`），逐条显式路径删除即可，不必升级权限。
- 应用数据目录 `~/Library/Application Support/@deepseek-ai/dsh-desktop/` 无 alpha.3 字样，即不存在残留的「待更新」状态。

## 遗留
- `~/.dsh-backup/DeepSeek Harness-backup-20261129-130636.app`（alpha.2 安装包，1.0G）已无用途，待用户确认后可删。
- 清空废纸篓后，要回 alpha.3 需重新下载 dmg。
