---
type: concept
id: visibility
scope: common
updated: 2026-12-07
version_note: 内核通用语义（架构相关处已标出）；仅引符号名，不引 file:line
tags: [mmio, dma, fence, barrier]
---

## 结论（一行）

设备能不能看见你写的东西，由三件事共同决定：**用什么写**（MMIO 还是普通内存）、**往哪个方向同步**（DMA 方向）、**什么时候算完成**（fence 在哪一层）。

三问法：一块内存，谁写的？设备从哪个地址看？什么时候一定看得见？

## 机制

### 1. writel 是总线写事务，不是「写内存」

```
CPU store → store buffer / write-combining → 总线事务(AXI/AHB/PCIe posted write) → 设备寄存器
```

- MMIO 区在内核里被映射成 Device 类型（ARM 上 Device-nGnRnE，x86 上 UC），**不进 cache**，但它仍然要经过 CPU 的写缓冲，也可能被合并成一次事务。
- 因此 `writel()` 的语义是「产生一次设备写」，不天然等于「此刻设备已收到」，更不等价于「我前面写的普通内存设备已经看得见」。
- Linux 在多数架构上给 `writel()` 内置了写屏障（ARM64 上是 `__iowmb()`，语义等同 `dma_wmb()`），但这是**实现细节**：x86 上 `__iowmb()` 基本退化为编译器屏障。跨架构能依赖的只有你自己写的 `dma_wmb()`。

### 2. DMA 方向说的是「谁写」，不是「数据流向」

| 方向 | 谁写 | CPU 读之前 | CPU 写之后 |
|---|---|---|---|
| `DMA_TO_DEVICE` | CPU 写、设备读 | 设备写不到这块，CPU 读自己 cache 没问题 | 必须确保对设备可见（`dma_wmb()` 或 sync_for_device） |
| `DMA_FROM_DEVICE` | 设备写、CPU 读 | 必须 invalidate（丢弃 CPU cache 里的旧行） | 之后再写会被设备覆盖 |

- 方向弄反最典型的两种现象：设备已经 DMA 写完，CPU 读到的却是 **全 0 或上一轮的旧数据**（CPU cache 里那份没被 invalidate）；或者设备读到的还是旧内容（该 clean 的时候没 clean）。
- 非 coherent 平台才有这一步；coherent 平台（如 x86 上 DMA coherent、部分 ARM 带 ACE 的加速器）由硬件保证，代码里同样写 direction，但语义退化。**同一份驱动在两种平台上的表现不同，是这类 bug 难查的根本原因。**

### 3. fence 是三层里最上面那层

```
硬件中断/门铃 ──► 驱动 dma_fence ──► 用户态 syncobj / timeline
   「做完了」        「可 wait 的对象」      「可跨进程传递的句柄」
```

- 硬件只给「中断」这一个事件；中断里调用 `dma_fence_signal()`，才把它翻译成一个带 context + seqno 的可等待对象。
- 需要 fence 而不是「等中断」的原因：跨进程传递、跨设备依赖、可合并成一次 wait、可超时、等待不占 CPU。
- 两层常见错误：**signal 太早**（提交还在飞就 signal，用户态读到未写完的结果，表现为随机的脏数据）；**signal 太晚或漏 signal**（在中断下半部之外做重活，表现为 fence 超时但设备其实早就完成）。

## 实证

- `writel()` / `__iowmb()`：`include/asm-generic/io.h`、`arch/arm64/include/asm/barrier.h`
- DMA 方向与 sync：`kernel/dma/mapping.c` 的 `dma_map_single` / `dma_sync_single_for_cpu|for_device`
- fence：`include/linux/dma-fence.h` 的 `dma_fence_signal` / `dma_fence_add_callback`
- 现场证据：2026-11-30 你确认「DMA 方向弄反 → 读到全 0 或上一轮旧数据」与实踩现象一致，见 [logs/2026-11-30.md](../90-learn/logs/2026-11-30.md)。

以上均按符号名引用，未逐行复核行号——随内核 merge window 漂移的是行号，符号名稳定。要精确到行时，届时以 `linux-stable` 具体 tag 复核并补 `verified_against`。

## 适用边界

- 写序部分：ARM64 / ARM32 的 `dma_wmb()` 是真实屏障；x86 上不少 MMIO 屏障是空操作（TSO 兜底）。跨架构驱动不能省。
- 方向部分：只在非 coherent 平台有实际效果；coherent 平台上方向写错通常暴露不出来，直到换平台。
- fence 部分：`dma_fence` 属于内核子系统，`syncobj/timeline` 属于 DRM 的 UAPI 面，两者不是一回事，别混着讲。

## 相关

- [提交环与指针](../90-learn/quiz/submit-queue.md)（第 1 周 B 主题）
- [加速器框架地图](../90-learn/quiz/accel-framework.md)
- 性能指标口径（perf-metrics.md，待写）
