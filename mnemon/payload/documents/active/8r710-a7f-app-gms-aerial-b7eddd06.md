---
id: "b7eddd06-a63b-4307-9a96-faa574157a15"
title: "创维 8R710_A7F 电视 App 选型：无 GMS + Aerial 桌面 + 商店已禁 的可用清单"
description: "该电视装第三方 App 的约束与候选对比：Megacubo / FongMi TV / SmartTube / LibreTV 的适用性与排除理由、leanback vs mobile 版本选择、APK 落盘路径；配套 Aerial+去广告文档。"
status: "active"
created_at: "2026-11-25T14:34:58.661Z"
updated_at: "2026-11-25T14:34:58.661Z"
content_hash: "e1d393206108e6c4a956a0159bc4cb97ef9d75184eb902ddef51fff48252e957"
source_paths:
  - ".tools/apks/megacubo-17.8.0.apk"
  - ".tools/apks/fongmi-leanback-arm64-5.9.0.apk"
  - ".tools/cleanyourtv/tools/disable.sh"
session_ids:
  - "mnemon-review-v1-a9acc15e-2751-41a2-8895-d58281bf342c"
memory_body_ids:
  []
---

# 创维 8R710_A7F 电视 App 选型（在线为主，无 GMS，商店已禁用）

设备与系统前提见 `a745c3df-9ebf-4751-84c0-88f791ac27c6`（Aerial 2.17 为默认桌面、CleanYourTV 已禁用 7 个厂商包、含 `com.tianci.appstore`/`com.coocaa.NewStoreSystem`）。本文只记录「装哪些第三方 App、为什么、怎么装」。

## 硬约束（决定了候选范围）
1. **桌面是 Aerial**：任何自带 launcher 的 App（如 CleanYourTV 自带桌面）会抢 HOME，一律不装；普通 App 装完只出现在 Aerial 应用列表里，不影响开机直入。
2. **应用商店已被禁用**：新增 App 只能 `adb install`、U 盘或另装第三方市场。想恢复内置商店：`pm enable com.tianci.appstore`。
3. **创维 CCOS 无 GMS**：依赖 Google 服务的 App 基本不可用（需在电视上 `pm list packages | grep google` 复核）。
4. **ADB 常被固件关闭**：装之前先确认 `nc -z 192.168.5.16 5555`；`ping` 通但 5555 拒绝 = 电视醒着但 adbd 没监听（重启电视后由 Aerial 的 keep_adb 重新打开）。adb 需 `HOME=/Users/chen/DSH/.tools/home`。
5. **用户偏好：以在线内容为主，极少用本地**。因此本地播放器优先级最低。

## 已下载并在本地校验过的包（`/Users/chen/DSH/.tools/apks/`）
| 文件 | 大小 | 来源 | 校验 |
|---|---|---|---|
| `megacubo-17.8.0.apk` | 68MB | `EdenwareApps/Megacubo` release `v17.8.0` 的 `Megacubo_17.8.0_android.apk` | `zip ok`，`classes.dex` 2.0MB |
| `fongmi-leanback-arm64-5.9.0.apk` | 55MB | `FongMi/Release` tag `5.9.0` 的 `leanback-arm64_v8a.apk`（APK 不在 `FongMi/TV` 主仓） | `zip ok`，`classes.dex` 10MB |
| `kodi-21.3-arm64.apk` / `nova-6.6.5-arm64.apk` / `just-player-0.220.apk` | 65/34/43MB | 官方 GitHub release | 本地播放三件套，按「在线为主」暂缓 |

## 候选与判断
**在线、可直接用**
- **Megacubo**（★~627）：开源 IPTV 播放器，支持 m3u/EPG，内置社区频道列表 → 零配置可看。**首选**。
- **云视听小电视（B站 TV 版）**：遥控器适配最好的正规 TV 端；4K 需大会员。
- **央视频 TV 版 / CCTV.新视听**：央视+卫视直播，免登录，替代已停的电视家。
- **当贝市场**：商店被禁后用它当「电视上的应用市场」，省去每次 adb 传包。
- **云视听极光 / 银河奇异果 / 酷喵 / 芒果 TV 互联网电视版**：按已有会员择一，功能重复不必全装。

**要自己配源、有版权风险**
- **FongMi TV**（`FongMi/TV` ★~10795，`FongMi/Release` ★~7743，5.9.0 / 2026-11-22）：点播聚合，界面最像 Netflix。**它只是播放器**，内容来自用户导入的接口 JSON，源需自找。电视端必须选 `leanback-*` 而不是 `mobile-*` 资产。

**已排除及原因**
- **SmartTube**（★~36639，去广告 YouTube）：需 Google 账号 + GMS，CCOS 基本没有，还需科学上网。
- **LibreTV**（★~25787）：需自行 Docker 部署影视站，电视上无法直接使用。
- **TVBox 类聚合**：能装但源与版权需自负，不主动安装。
- **CleanYourTV 自带 launcher / addons**：与 Aerial 抢 HOME。

## 已知但与本机无关的坑
- 这些 App 自身的片头广告、会员墙独立存在；被禁的 `com.tianci.ad` 只管厂商开机/关机广告，两者不是一回事。
- 系统 OTA 升级可能重置默认桌面与 ADB 开关；升级后重跑一次 `tools/report.sh` 复核。

## 安装与验收要点
1. `nc -z 192.168.5.16 5555` 通 → `adb connect`。
2. `adb install -r <apk>`；遇 `INSTALL_FAILED_USER_RESTRICTED` 时按 `0022fbd1-ced5-41c3-805c-0e51fd3d0876` 记录的方法临时置 `verifier_verify_adb_installs=0`。
3. 装完确认出现在 Aerial 应用列表，且 `resolve-activity ... HOME` 仍为 `app.orchard.tv/.MainActivity`。
