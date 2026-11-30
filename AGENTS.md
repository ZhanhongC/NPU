# AGENTS.md

给 AI 助手与脚本的读写规则。人类入口看 [README.md](README.md)，硬约定看 [00-meta/conventions.md](00-meta/conventions.md)。

本仓库是**公开**仓库（GitHub 匿名可读）。每条内容都按「会被外人看到」的标准写。

## 1. 结构

| 路径 | 放什么 |
|---|---|
| `10-common/` | 平台与 OS 无关的方法论（定位法、双栈对照、指标口径） |
| `20-linux/` | Linux 内核态驱动条目 |
| `30-rtos/` | RTOS 侧驱动条目 |
| `40-platforms/self/ 40-platforms/vendor/` | 平台私有事实：自研 / 外购版本矩阵、errata、厂商工单结论 |
| `50-cases/` | 案例，**一条一个文件**（核心资产） |
| `60-ref/` `80-lab/` | 外部资料索引 / 最小复现与脚本 |
| `70-gaps.md` | 缺口清单，就是下次学习的作业单 |
| `90-learn/` | 学习与交流轨道：roadmap、quiz 题库、logs、sources |
| `00-meta/` | 约定、模板、索引脚本（不参与索引） |

## 2. front-matter schema

每个 `.md`（除 README/INDEX/AGENTS/llms.txt）必须有 front-matter，至少三个字段：

```
---
type: case           # 必填，见下方枚举
scope: common        # common | linux | rtos | both | self | vendor
updated: YYYY-MM-DD  # 最后核对日期，用来判断腐坏
---
```

`type` 枚举：`case` `concept` `contract` `errata` `reference` `explanation` `howto` `quiz` `plan` `log` `index`。

案例额外必填：`id` `module` `symptom` `severity` `status` `date`；平台私有条目再加 `platform:`。

引用上游源码（内核驱动等）时必须写 `verified_against:`，值是 `tag 或 commit`，例如 `v6.12 drivers/accel/...`。**没有版本锚定的 file:line 会在一个 merge window 内失效**。

## 3. 读之前

- 找根因：先看 `INDEX.md` 的案例表，再进 `50-cases/`。
- 查契约与错误码：`20-linux/`、`30-rtos/`。
- 查未知：`70-gaps.md`。
- 出题或学习：`90-learn/roadmap.md`（掌握度）+ `90-learn/quiz/`（题卡）。

## 4. 写的时候

- 复制 `00-meta/templates/` 下对应模板，不要手搓 front-matter。
- 结论必须可证伪：写「根因是 X」要附证据（寄存器值 / 日志行 / `file:line` / 波形），否则标「推测」。
- 失败的假设照写，末尾标「已排除」。
- 标题用中文，术语保留英文原词；链接用相对路径 Markdown，不用 wiki 双链。

## 5. 不许做

- 不写自研平台的寄存器偏移、固件版本、时序参数、内部架构——写「私有，不记录」。
- 不粘贴厂商 NDA 文档原文，只写结论 + 内部存放位置 + 版本日期。
- 不手改 `INDEX.md` / `llms.txt`（脚本生成）。

## 6. 写完必须验证

```
python3 00-meta/scripts/index.py          # 重写 INDEX.md 与 llms.txt
python3 00-meta/scripts/index.py --check  # 校验：元数据、断链、产物是否同步
```

`--check` 退出码非 0 就别提交。CI（`.github/workflows/kb-check.yml`）跑同一条命令。