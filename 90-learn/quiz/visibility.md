---
type: quiz
scope: common
updated: 2026-12-07
verified_against: 符号级（include/asm-generic/io.h、kernel/dma/mapping.c、include/linux/dma-fence.h）；未逐行复核
---

# 题库：可见性（MMIO / DMA 方向 / fence）

配套材料：[visibility.md](../../10-common/visibility.md)。本组是地基题，答对要能说清机制与失败现象，只报名词不算过。

### V-01 一次 writel 到设备寄存器，中间经过什么？为什么它不是「写内存」
- 层级: L1
- 评分点: ① CPU store → 写缓冲/合并 → 总线写事务 ② MMIO 区是 Device 类型（ARM: Device-nGnRnE，x86: UC），不进 cache ③ 设备看到的是事务不是 cache line ④ writel 返回只代表事务已发出，不代表设备已处理
- 标准答案: 是「发起一次总线写」，不是「改了一段内存」。中间有 store buffer 和 write-combining，可能被合并、可能滞后；终点是设备寄存器，没有 cache 参与。
- 追问: ARM64 上 writel 内含 `__iowmb()`，它约束的是谁和谁？为什么同一个屏障在 x86 上靠不住？
- 来源: 符号名 `writel` / `__iowmb`（include/asm-generic/io.h、arch/arm64/include/asm/barrier.h）

### V-02 先写命令内容到普通内存，再 writel 门铃，能保证设备先看到门铃吗？反过来呢
- 层级: L2
- 评分点: ① 弱序架构下两者可重排，代码顺序 ≠ 设备可见顺序 ② 必须显式 `dma_wmb()` ③ 反向（普通写排在 MMIO 写之后）同样可能，且更难查 ④ 不能靠「实测没出问题」推断顺序成立
- 标准答案: 代码顺序不构成保证。正确写法是写完内容后 `dma_wmb()` 再写门铃；反过来（门铃先到、内容后到）设备会读到半截或旧命令。
- 追问: 如果这个缓冲是 coherent 的，`dma_wmb()` 还需要吗？需要和不需要各是什么理由？
- 来源: LDD/内核 DMA-API 文档的「CPU 写、设备读」一节

### V-03 缺屏障的现场长什么样？「门铃丢了」和「内容没写完」怎么区分
- 层级: L2
- 评分点: ① 门铃丢：设备无反应、wptr 推进但 rptr 不动 ② 内容未写完：设备收到门铃、读到旧/半截命令，表现为执行结果错或超时 ③ 判据是 dump 命令 buffer + 读 rptr/wptr，而不是只看超时 ④ 两者都表现为超时，必须分开取证
- 标准答案: 门铃丢是「没人开始干活」，内容没写完是「开始干活但读错料」。前者看 rptr 是否动，后者看 buffer 内容与 checksum/tag 是否匹配。
- 追问: 如果设备侧没有 rptr 可读，你还剩哪两个可观测点？
- 来源: [submit-queue.md](submit-queue.md) SQ-01 的同源问题

### V-04 `dma_map_single` 的 direction 在表达什么？为什么说它表达「谁写」而不是「数据往哪流」
- 层级: L1
- 评分点: ① `DMA_TO_DEVICE` = CPU 写、设备读 ② `DMA_FROM_DEVICE` = 设备写、CPU 读 ③ 方向决定 sync 时做 clean 还是 invalidate ④ 按「数据流向」理解会正好把方向写反
- 标准答案: 它描述的是写者是谁。TO_DEVICE 意味着 CPU 是写者，所以要在交给设备前保证可见；FROM_DEVICE 意味着设备是写者，所以 CPU 读之前要丢弃自己的 cache。
- 追问: `DMA_BIDIRECTIONAL` 为什么不推荐？它多付了什么代价？
- 来源: 符号名 `dma_map_single` / `dma_sync_single_for_cpu`（kernel/dma/mapping.c）

### V-05 `DMA_FROM_DEVICE` 的缓冲，CPU 读之前为什么要 invalidate？丢掉的到底是什么
- 层级: L2
- 评分点: ① 丢掉 CPU cache 里的旧行（可能是 clean 的旧值） ② 不丢就读到上一轮数据或全 0 ③ 前提是非 coherent 平台 ④ 若有脏行，直接 invalidate 会丢 CPU 未写回的数据，必须先 clean
- 标准答案: invalidate 让下次读落到内存，从设备新写的位置取数。丢的是 CPU 侧的副本；如果那份副本是脏的，说明你的读写顺序本来就错了（设备写、CPU 还在写同一块 = 未定义行为）。
- 追问: 现场见过「读到全 0」——全 0 更像哪一种错误的指纹，为什么？
- 来源: 同上；现场指纹见 [logs/2026-11-30.md](../logs/2026-11-30.md)

### V-06 设备 DMA 写完之后，CPU 读到全 0 或上一轮旧值。列至少三条原因并按先验概率排序
- 层级: L3
- 评分点: ① 方向写错（FROM 当 TO，缺 invalidate） ② 只 invalidate 了部分 cache line / 没覆盖整个缓冲 ③ 映射地址与设备实际写入地址不一致 ④ 读得太早，fence 还没完成
- 标准答案: 先怀疑方向（最高频），再看覆盖范围（长度/偏移算错），再看地址（IOVA 与物理页对不上），最后才怀疑时序（读早于完成）。
- 追问: 这四条里哪一条会在 coherent 平台上「自愈」，从而把你骗过去？
- 来源: 事故复盘归纳；机制见 [visibility.md](../../10-common/visibility.md)

### V-07 dma_fence 是什么？为什么「完成」要做成对象，而不是直接等中断
- 层级: L1
- 评分点: ① 带 context + seqno 的可等待对象 ② 可跨进程/跨设备传递与依赖 ③ 可超时、等待不占 CPU ④ 它是「中断 → 可等待事件」的翻译层
- 标准答案: fence 把一次硬件完成事件变成可组合、可传递的句柄。直接等中断做不到跨进程依赖、做不到多队列合并等待，也没法在用户态表达依赖关系。
- 追问: 一次提交里有两个队列的 fence 都要等，内核侧和用户态侧各怎么写？
- 来源: `include/linux/dma-fence.h`

### V-08 用户态 wait fence 超时，但设备中断计数在涨。你怎么定位
- 层级: L3
- 评分点: ① 先查 fence 是否已被 signal（trace/ debugfs），区分「没 signal」与「signal 了但没唤醒」 ② 查 signal 调用路径是否在中断上下文被漏掉/被锁住 ③ 查 seqno 是否对不上（chain 断裂、跳号） ④ 别一上来就怀疑硬件
- 标准答案: 中断在涨说明硬件在干活，问题在「事件到对象」这一段：要么没调 `dma_fence_signal()`，要么 signal 了别的 seqno，要么等待方挂在了错误的 context 上。
- 追问: 如果 signal 确实发生了但还是超时，下一步查什么？为什么这时候要怀疑链式 fence（chain）？
- 来源: 同上
