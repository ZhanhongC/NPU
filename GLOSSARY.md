---
type: reference
scope: common
updated: 2026-11-30
---

# 术语与缩写

只收会混淆或跨栈语义不同的词。新增时按组插入。

## 硬件 / 计算

| 词 | 含义 | 易错点 |
|---|---|---|
| MAC / MMA | 乘累加单元 | 峰值算力口径按 MAC 还是 MAC*2(FLOPs) 要统一 |
| TOPS | 每秒万亿次操作 | 常按 INT8 且稀疏前计，实际达成率另算 |
| SRAM / TCM | 片上私有存储 | 容量决定 tile 大小，是性能主约束 |
| MMIO / PIO | 内存映射寄存器 / 端口式访问 | MMIO 写有 posted 特性，回读才算落地 |
| doorbell | 提交命令后写的触发寄存器 | 写完必须回读或加 barrier，否则丢提交 |
| fence | 完成同步原语 | 谁 signal、谁 wait 必须写清，超时归谁处理 |
| DMA engine / 描述符环 | 搬运引擎与环形队列 | 环满与 owner 位翻转是最常见挂死点 |

## 地址与内存

| 词 | 含义 | 易错点 |
|---|---|---|
| IOVA | IO 虚拟地址 | 设备看到的地址，不等于 CPU 虚拟/物理地址 |
| IOMMU / SMMU | IO 侧地址翻译与隔离 | 缺页回填与 stall 模式要分开看 |
| ATS / PASID | 设备侧翻译与进程标识 | 多进程隔离依赖它；不支持时靠 IOMMU 域 |
| SG table | 分散聚集表 | 长度与对齐约束决定是否要 bounce buffer |
| dma-buf / fd | 跨设备共享缓冲 | RTOS 侧通常没有，用自管池替代 |
| coherency | 缓存一致性 | 非一致架构必须手工 clean/invalidate，方向搞反读到旧数据 |

## 驱动 / OS

| 词 | 含义 | 易错点 |
|---|---|---|
| probe / remove | 设备绑定与解绑 | remove 顺序错会留下 DMA 在飞 |
| UAPI | 用户态 ABI | 改了就是破坏兼容，必须走版本化 |
| runtime PM / genpd | 运行时电源管理 | 框架不自动管时钟的场景要手写 reference |
| threaded IRQ | 线程化中断 | 硬中断里只做最小动作 |
| ISR | 中断服务程序 | RTOS 下禁阻塞、禁动态分配，栈极小 |
| BSP / SDK / fw | 板级支持包 / 开发包 / 固件 | 三者版本必须一起记录，否则复现不了 |

## 性能 / 精度

| 词 | 含义 | 易错点 |
|---|---|---|
| utilization | 计算单元占用率 | 与带宽占用率不是一回事，瓶颈常在后者的那个 |
| residency | 电源/时钟状态驻留比 | 频繁进出低功耗态会吃掉性能 |
| quantization | 量化 | 精度问题根因常在量化参数而非算子实现 |
