---
id: "0022fbd1-ced5-41c3-805c-0e51fd3d0876"
title: "Aerial 电视桌面安装（创维 SKYWORTH）：阻塞记录与恢复执行路径"
description: "Aerial 安装任务的现场状态：电视品牌/IP、adb daemon 的 HOME quirk、5555 Connection refused 的机制判断与原始输出、创维开 ADB 路径（未验证）、恢复后的完整安装+验收步骤与创维已知坑。"
status: "active"
created_at: "2026-11-21T06:19:54.296Z"
updated_at: "2026-11-21T06:19:54.296Z"
content_hash: "1869bd49403802cf183c065ef6743d1abc4dd4fd80715e62a8a4e5c13693c85c"
source_paths:
  - ".tools/platform-tools/adb"
session_ids:
  - "mnemon-run-v1-e7da99cc-861a-4557-9b87-43fe6a6b0957"
memory_body_ids:
  []
---

# Aerial TV 桌面安装（创维电视）—— 阻塞在现场取证阶段

状态（2026-11-21）：**未开始安装**。ADB 连不上，Aerial 一个字节都还没推到电视上。本文记录已确认的事实、原始证据，以及恢复后的执行路径，供后续会话直接接着做。

## 用户目标（原文意图）
把开源电视桌面 Aerial 装到自家电视上并设为开机桌面，电脑上由 agent 亲自执行命令而非只给步骤，最后按官方「验收」贴原始输出：
- `adb shell "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME"`
- `adb shell settings get secure enabled_accessibility_services`
- 按主页键后 `adb shell "dumpsys window | grep mCurrentFocus"`
用户要求：**保持 ADB 常开**（安装时即 KEEP_ADB=1）。需要用户在电视上动手时会提醒。

## 电视与环境事实
- 品牌：**创维（Skyworth / 酷开 Coocaa）**，具体型号与 Android 版本未知（用户未回传，见「待补」）。
- IP：用户给的 `192.168.005.016`，归一为 **192.168.5.16**；已确认就是这台（用户确认一次）。网关 192.168.5.1，网卡 en0，ARP 有 c8:aa:b2:2c:cd:c3。
- adb 二进制：`/Users/chen/DSH/.tools/platform-tools/adb`（1.0.41 / 37.0.3-16887417）；Homebrew 没装 adb，且 /opt/homebrew 权限不对（提示 sudo chown -R chen ...）。
- **关键环境 quirk**：adb server 默认在 `~/.android` 建目录会 `Cannot mkdir '/Users/chen/.android': Operation not permitted` → daemon 起不来。必须设 `HOME=/Users/chen/DSH/.tools/home`（workspace 内可写）后再启动 daemon。

## 阻塞点与证据
`ping 192.168.5.16` 2/2 通（0% 丢包），但：
```
adb connect 192.168.5.16:5555
failed to connect to '192.168.5.16:5555': Connection refused
adb devices
List of devices attached
```
连续 6 次重试全部 Connection refused；端口扫描 5555/5037/4321/80/443/8080/9000/5557 **全关**。
结论（机制）：refused = 电视主机在线并回了 RST，**地址没问题，是 adbd 没在监听** —— 创维的 ADB 开关常见在重启后回弹为「关」。

## 已给用户的创维开启路径（检索所得，未在真机验证）
设置 → 本机信息，遥控器慢按 上 上 下 下 左 右 左 右 进工厂模式 → 高级设置 → 其他，开启 ADB；部分型号需密码 123456。重启电视后重试连接。用户曾回复「已按这个路径打开 ADB」并选择「已重启」，但仍 refused，说明开关没生效或又被固件关掉 —— 需要用户回传工厂菜单里 ADB 项的当前显示状态。

## 恢复后的执行路径（通了一条命令就能往下跑）
1. 读 `adb shell getprop ro.build.version.sdk`：≥21 装完整版，14–20 改走 Aerial Lite（4.x 无桌面守护，只能靠系统「始终」选择框）。
2. `curl -fsSL https://aerial.qust.me/install.sh | KEEP_ADB=1 TV=192.168.5.16 bash`（macOS 适用）。
3. 逐条跑官方「验收」6 条，第 6 条（主页键后 mCurrentFocus 含 app.orchard.tv）不满足就不算装好；OPPO 类固件需等 5 秒重跑一次。
4. 全部通过并征得用户同意后 `adb reboot`，重连后再跑第 6 条确认开机直入 Aerial；结束 `adb disconnect`（同一时间只接受一台设备）。
5. 创维已知坑（来自官方说明）：`adb install` 报 `INSTALL_FAILED_USER_RESTRICTED` 时，先记 `settings get global verifier_verify_adb_installs` 原值，置 0 后重装，装完写回（原值 null 用 `settings delete`）。
6. 还原：`bash -s restore` 或逐条 revoke；最终 `input keyevent KEYCODE_HOME`。

## 待补（下次会话第一件事）
用户回传：型号 / Android 版本 / 电视上显示的 IP / 工厂菜单里 ADB 项是「开」还是「关」。若无工厂模式入口，考虑路由器固定 IP + 检查电视是否只在特定网络下开 adbd。
安装说明全文来源：https://aerial.qust.me/agent.md（镜像 https://raw.githubusercontent.com/pengchujin/aerial-tv/main/site/agent.md）。
