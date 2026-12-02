---
id: "63756dc3-ef17-4a89-9115-45b0dcfada0f"
title: "本机 Wi-Fi 1000M 套餐只能跑 744–883 Mbps 的实测体检与提速路线（M5 MacBook + 中兴晴天 BE5100 Pro+）"
description: "2026-11-17 实测：Mac17,4 (M5, 2×2) 在 ch161/80MHz 上 883 Mbps 已属封顶；已改 DNS 与 MTU 1480，私有 Wi-Fi 地址需手动关；给出有线/160MHz 两条提速路径与回退命令。"
status: "active"
created_at: "2026-11-17T14:59:28.640Z"
updated_at: "2026-11-17T14:59:28.640Z"
content_hash: "f8a445a4760bfdb3a00e1659d354738cae28c645a2602d1d5edfa0c2386d46ba"
source_paths:
  - "."
session_ids:
  - "mnemon-run-v1-60040540-b0f9-4706-a499-fa76c53f8a2a"
memory_body_ids:
  []
---

# 本地网络优化：1000M 套餐为何只跑 744–883 Mbps

2026-11-17 本机实测体检。结论先行：**这不是配置故障**。744–883 Mbps 正好是 2×2 天线 + 80MHz + MCS11 的实际上限（理论 PHY 1200 Mbps，去开销后 55–75%），1000M 套餐在这条无线链路上物理吃不满，只有换链路或换频宽才能突破。

## 环境

| 项 | 值 |
|---|---|
| 主机 | Mac17,4 / Apple M5 / 24 GB / macOS（低电量模式关闭） |
| 无线链路 | 802.11be (Wi-Fi 7)，5GHz，**ch161 / 80MHz**，PHY 1200 Mbps，MCS 11 |
| 信号 | RSSI −27 dBm，噪声 −98 dBm |
| 网关 | 延迟 4.0 ms，丢包 0%（空口本身干净） |
| 路由器 | 中兴 晴天 BE5100 Pro+（双 2.5G 网口，5G 3T3R，支持 160MHz，后台 192.168.5.1） |
| 套餐 | 1000M 下行（用户确认） |
| 有线口 | 系统里已有 en2 / en3 两个 USB 以太网口 |

## 实测数据

| 项目 | 结果 |
|---|---|
| Apple networkQuality | ↓744 Mbps / ↑58 Mbps，空闲延迟 19 ms，响应性 High |
| 8 流聚合下载（华为云镜像） | **883 Mbps**（105.3 MB/s，7 条有效流） |
| 单流下载 | 266–557 Mbps，随服务器差异大（清华 33 MB/s，华为云 70 MB/s） |
| 4 流（改配置后复测） | 78.5 MB/s ≈ 658 Mbps |
| 外网 path MTU | **1480**（1452 载荷 0% 丢包，1464 载荷 100% 丢包 → 典型 PPPoE 承载） |
| 代理 / VPN | 无系统代理、无隧道进程（127.0.0.1:26561 只剩残留配置，未启用） |
| 系统扩展（网络过滤类） | 仅 com.xiaomi.hyperConnect.MiCamera 处于 activated，未见流量劫持 |

测量口径提醒：单流数字随服务端变化极大，**判断链路能力要看多流聚合**（8 流 883 才是有效结论）。

## 已落地的改动（Mac 侧）

1. **DNS** —— 原来只有路由器 192.168.5.1，改为 `223.5.5.5`、`119.29.29.29`
   ```
   networksetup -setdnsservers Wi-Fi 223.5.5.5 119.29.29.29
   # 回退：networksetup -setdnsservers "Wi-Fi" Empty
   ```
   已验证 `scutil --dns` 生效，冷解析 0.11 s，http 连通正常。
2. **MTU** —— 1500 → **1480**，与外网 path MTU 对齐，避免依赖 ICMP 的 PMTUD 被丢时出现"能连上但卡住"
   ```
   networksetup -setMTU Wi-Fi 1480    # 回退：networksetup -setMTU Wi-Fi 1500
   ```
   已验证 `ifconfig en0` 归 1480，且 1452 载荷仍 0% 丢包。

3. **私有 Wi-Fi 地址 —— 未改成**：写这项需要管理员权限，本会话 sudo 被沙箱拦截（`com.apple.airport.preferences.plist` 为 root:wheel，`PrivateMACAddressModeSystemSetting = 0` 表示开启状态）。需手动操作：系统设置 → Wi-Fi → 当前网络「详细信息…」→「私有 Wi-Fi 地址」→ 关闭（或「固定」）。留着它会让路由器周期性把本机当新设备，基于 MAC 的限速/静态绑定失效。

> 说明：`networksetup` 没有修改私有地址的公开参数；`-getmacaddress` 只读。所以该项无法脚本化。

## 路由器侧：能做的与不能做的

- **双 2.5G 网口**（一个 WAN 一个 LAN，固件可把 LAN1 改成 WAN2 做双 WAN）→ 有线接上即可跑满千兆 ≈940 Mbps，升级 2000M 也不用换路由。
- **5GHz 3T3R + 160MHz 支持**，整机 BE5100（2.4G 688 + 5G 4323 Mbps）；后台存在「Wi-Fi 频段聚合（MLO）」开关、双频合一、访客 Wi-Fi、Wi-Fi5 兼容网络。
- **3T3R 对本机无用**：M5 MacBook 是 2×2，第三条流吃不到。唯一能提 PHY 的是 160MHz（1200 → 2402）。
- **国内 5725–5850MHz（ch149–165）最多只能 80MHz**，160MHz 只有 ch36–64 这条路，其中 52–64 属 DFS（需雷达避让）。
- 后台在本机探不到（80/443 均 code=000，可能关闭了远程管理），需用户在浏览器登录 192.168.5.1 手动改。

### 后台建议改动（按顺序，每步测一次）

| 位置 | 项 | 改成 | 理由 |
|---|---|---|---|
| 网络 → 无线 → 5GHz | 频宽 | 160MHz | PHY 1200→2402，唯一能突破 900 的开关 |
| 同上 | 信道 | 36（或先自动） | 160MHz 只能落在 ch36–64 |
| 同上 | 双频合一 | 关闭 | 锁死 5GHz，避免被甩到 2.4G |
| 应用/QoS | 智能限速 / 终端限速 | 关闭 | 排除隐藏的每设备限速（上行仅 58M 需先排除此项） |
| 网络 → WAN → PPPoE | MTU | 1480 | 与实测 path MTU 对齐 |

## 一个必须先排除的干扰项

ch161/80MHz 上**还有另一个 AP，RSSI −26 dBm，与自己 AP 的 −27 dBm 几乎一样强**。若是邻居路由，则两户共享同一段 80MHz 空口，744 这个数是互相抢出来的。判据与动作：先把 5GHz 从 161 挪到 **149 或 157**（仍 80MHz）复测——若明显上升即为邻频干扰，此时反而**不要**上 ch36–64 的 160MHz，因为周边已有两个 160MHz AP 占着 ch36/ch40。

## 提速路线（按收益/成本排序）

1. **插网线**（0 成本、最省事）：en2/en3 直接接路由器 2.5G 口，千兆口实测 ≈940 Mbps。
2. **5GHz 开 160MHz（ch36–64）**：PHY 2402，实测可到 1.4–1.7 Gbps，但被 1000M 套餐卡在 ~940；代价是频宽更宽、更易受干扰 + DFS 避让。
3. **路由器侧确认**：关智能限速/QoS/家长控制，开硬件 NAT 加速，确认 5G 未被自动降到 40MHz。
4. **上行只有 58 Mbps**：若套餐上行 ≥100M，问题在路由器上行 QoS 或测速并发数，不在 Mac 侧。

## 来源

- 中兴官方产品页：https://www.ztedevices.com/cn/product/%E4%B8%AD%E5%85%B4%E6%99%B4%E5%A4%A9be5100pro%E5%8F%8C2-5g%E5%A2%99%E9%9D%A2%E8%B7%AF%E7%94%B1%E5%99%A8/
- acwifi 拆机实测（记录 5G ch44 / 160MHz 可达）：https://www.acwifi.net/27614.html
- 巡天 BE5100 后台选项（MLO / 双频合一开关）：https://zhuanlan.zhihu.com/p/716025823
- 晴天 BE5100 Pro+ 拆机与芯片/接口分析：https://zhuanlan.zhihu.com/p/1683048450

## 复现用的检查命令

```bash
system_profiler SPAirPortDataType | sed -n '1,80p'   # 当前信道/频宽/PHY/MCS/RSSI
networkQuality -v                                     # Apple 官方吞吐/响应性
ifconfig en0 | grep mtu
scutil --dns | grep nameserver
# path MTU 探测（勿加 -M do 的等价物，macOS 用 -D）
ping -D -s 1452 -c 3 <host>; ping -D -s 1464 -c 3 <host>
```
