---
id: "a745c3df-9ebf-4751-84c0-88f791ac27c6"
title: "创维 8R710_A7F：Aerial 桌面自启动 + CleanYourTV 去广告（完成与还原手册）"
description: "Aerial 2.17 设为开机桌面的两个真机坑（自启动、ADB 常开），CleanYourTV 仅取去广告清单的 7 包禁用以禁用清单、aigc.home 变砖地雷、恢复快照与还原命令、重启后验收输出。"
status: "active"
created_at: "2026-11-23T14:16:09.498Z"
updated_at: "2026-11-23T14:16:09.498Z"
content_hash: "7b6c32c785c6a4abaf268332883d89dbed45d9521bfca1d8f468a4ee7b833589"
source_paths:
  - ".tools/cleanyourtv/tools/disable.sh"
  - ".tools/cleanyourtv/tools/restore.sh"
  - ".tools/cleanyourtv/tools/tv.py"
  - ".tools/home/.cleanyourtv/recovery-192.168.5.16-4b8d907a.json"
session_ids:
  - "mnemon-run-v1-37978ba5-649a-4012-aecb-3472bcc084f6"
memory_body_ids:
  []
---

# 创维电视：Aerial 桌面 + CleanYourTV 去广告（已完成并重启验证）

状态（2026-11-23）：**已完成**。Aerial 2.17 为默认桌面、开机直进；用 CleanYourTV 的 `tools/disable.sh` 禁用了 7 个厂商包，重启后仍正常（无广告、直入 Aerial、ADB 自启）。
前置阻塞记录见文档 `0022fbd1-ced5-41c3-805c-0e51fd3d0876`（当时 ADB 连不上、型号未知），本文是其结论与后续。

## 设备事实（真机输出）
- 型号 `ro.product.model = 8R710_A7F`，`ro.product.device = titanite`，厂商 SKYWORTH
- Android 13 / `ro.build.version.sdk = 33`，`TQ1A.230205.002 release-keys`
- `ro.adb.secure = 1`，`service.adb.tcp.port = 5555`，IP 192.168.5.16
- Aerial 版本 `versionName=2.17`，包名 `app.orchard.tv`，守护服务 `app.orchard.tv/app.orchard.tv.guard.HomeGuardService`
- 屏保 `app.orchard.tv/app.orchard.tv.dream.AerialDream`；系统内共 118 个三方/厂商包

## 两个真机坑（都是本次踩实、非推测）
1. **开机停在创维原桌面 ≠ 桌面没设对**。`resolve-activity ... -c android.intent.category.HOME` 一直返回 `app.orchard.tv/.MainActivity`（`isDefault=true`），但开机时 `accessibility_enabled=0` 且 `ps -A | grep orchard` 为空 —— Aerial 没自启动，守护不在，按主页键会停在 `com.tianci.movieplatform/com.coocaa.aigc.home.home.rootpage.HomeActivity`。解法：在电视「电视管家/应用管理」里放开 Aerial 自启动。放开后重启，焦点连采 90~124 秒全为 `app.orchard.tv/.MainActivity`。
2. **ADB 每次重启被固件关掉，工厂菜单那个开关不跟 `adb_enabled` 走**。Aerial 的 keep_adb 单靠自己保不住；Aerial 能自启动后，它开机即置 `adb_enabled=1`（重启后约 31~33 秒端口开放），才真正实现「ADB 常开」。
- 环境 quirk（沿用前置文档）：adb daemon 需 `HOME=/Users/chen/DSH/.tools/home`，否则 `Cannot mkdir '/Users/chen/.android'`。

## CleanYourTV 的定位（关键判断）
仓库 `https://github.com/Gathin23/cleanyourtv` 是三件东西，在「Aerial 当界面」前提下**只有第一件可用**：
1. 去广告/去预装（`pm disable-user`，可一键还原）—— ✅ 采用
2. 自带 Apple TV 风格 launcher —— ❌ 会与 Aerial 抢 HOME，不要装
3. addons 小组件面板 —— ❌ 属于它自己 launcher 的插件，Aerial 里没有位置
即「Aerial 当界面 + CleanYourTV 其他功能」= 只取其清理清单。

## 变砖地雷（务必遵守）
仓库 `examples/skyworth-65a3f/`（同代创维 CCOS Android 13）记录：**禁用 `com.coocaa.aigc.home` 会变砖** —— 卡 SKYWORTH LOGO、网络不启动、5555 消失，只能 Recovery 恢复出厂。
因此保持启用：`com.coocaa.aigc.home`、`com.tianci.movieplatform`、`com.skyworth.setting`、`com.coocaa.os.*`、`com.coocaa.safelauncher`、OTA 升级器 `com.coocaa.os.upgrade`。
脚本自带 guard 也值得知道：`SETUP=com.google.android.tungsten.setupwraith` 在 Wi-Fi 由它持有时会被跳过（禁用会删掉已存 Wi-Fi，电视掉网）；HOME owner guard 防止禁用 HOME 承担者。

## 实际禁用清单（7 个包，全部用官方 `tools/disable.sh`）
```
com.tianci.ad                      (开机/关机广告、广告落地页)
com.coocaa.screensaver             (厂商屏保，已被 AerialDream 取代)
com.coocaa.guide                   (引导页)
com.coocaa.NewStoreSystem          (应用商店)
com.tianci.appstore                (酷开商店)
com.skyworth.performance.monitors  (性能监控/遥测)
com.skyworth.testtime              (工厂计时)
```
执行摘要：`recorded 8 packages on 192.168.5.16 (0 already disabled, left alone by undo)`（计数含 HOME 记录），HOME before: `app.orchard.tv/.MainActivity`。
恢复快照（唯一副本，勿删）：`/Users/chen/DSH/.tools/home/.cleanyourtv/recovery-192.168.5.16-4b8d907a.json`
还原命令：
```
cd /Users/chen/DSH/.tools/cleanyourtv && TV_HOST=192.168.5.16 HOME=/Users/chen/DSH/.tools/home \
  bash tools/restore.sh /Users/chen/DSH/.tools/debloat-65A7F.txt
```
安装依赖时报 `error: [Errno 1] Operation not permitted: '/Users/chen/Library/Caches/com.apple.python/Users'`（byte-compile 阶段），但仍打印 `deps ok` 且工具可用 —— 沙箱下可忽略。

## 重装 / 升级
```
curl -fsSL https://aerial.qust.me/install.sh | KEEP_ADB=1 TV=192.168.5.16 bash
```
还原 Aerial：`... | TV=192.168.5.16 bash -s restore`，或电视上 设置 → 应用 → Aerial → 清除默认设置。

## 验收（重启后实机，可复跑）
```
cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME
  -> app.orchard.tv/.MainActivity  (isDefault=true)
settings get secure enabled_accessibility_services
  -> app.orchard.tv/app.orchard.tv.guard.HomeGuardService
input keyevent KEYCODE_HOME; dumpsys window | grep mCurrentFocus
  -> mCurrentFocus=Window{7bb00e u0 app.orchard.tv/app.orchard.tv.MainActivity}
```

## 残留风险 / 后续注意
- 商店被禁 → 电视无内置应用市场，装新 App 只能 `adb install` 或 U 盘；`pm enable com.tianci.appstore` 可恢复。
- 系统 OTA 升级可能重置 ADB 开关与默认桌布，升级后重跑验收（仓库 `report.sh` / `selftest.sh`）。
- 结束 adb 会话务必 `adb disconnect`（电视同一时间只接受一台设备，否则手机端甲壳虫连不上）。
- 以下为已知但未处理的观察：脚本自带的 partial-pip 报错为噪音；未验证 `com.overseas.store.appstore`（该机 ABSENT）。
