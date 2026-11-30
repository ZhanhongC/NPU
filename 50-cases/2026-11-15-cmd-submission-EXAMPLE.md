---
type: case
id: 2026-11-15-cmd-submission-example
scope: both
platform: self
stack: { kernel: "5.15", fw: "1.2.3", sdk: "2.0" }
module: cmd-submission
symptom: 推理偶发超时，doorbell 已写但完成中断未到（格式示例，请替换后删除本文件）
severity: P1
status: 已解决
date: 2026-11-15
tags: [timeout, irq, fence]
related: ["../../10-common/os-parity.md"]
---

> **这是格式示例**，内容仅演示字段怎么填。第一条真实案例进库后请删除本文件。

## 现象

`[  512.334] npu0: cmd timeout id=1187, fence not signaled after 2000ms`

复现命令：连续跑 batch=8 的用例 30 分钟，约 1/500 次命中。

## 复现条件

高并发（2 进程共享同一设备）+ 单次提交内含 3 条依赖命令时概率升高。

## 定位过程

1. 假设「提交丢了」→ 寄存器 trace 看 doorbell 写 → 写了且硬件已 ack。**已排除。**
2. 假设「固件没处理」→ 抓固件侧环状态 → 消费指针在动，说明处理了。**已排除。**
3. 假设「完成中断被屏蔽」→ 读中断掩码寄存器 → 掩码正常；再看中断计数，发现中断数 < 完成数。
4. 方向：中断合并路径在连续完成时把最后一条完成事件吞了（合并窗口与 fence 检查的先后顺序）。

## 根因

中断合并逻辑在清 pending 位之后才检查环尾，两者之间的完成事件被合并窗口吞掉，fence 永远等不到 signal。证据：中断计数与完成计数之差等于合并窗口内完成数。

## 修复

环尾检查移到清 pending 之前，并补一次「清后复查」。关键改动见 commit `abc1234`。

## 验证与回归

原用例连续跑 8 小时 0 复现；中断计数 == 完成计数，差值为 0。

## 复发条件

换新的中断合并配置或提高并发时需重新验证；RTOS 侧若也做合并需单独确认。
