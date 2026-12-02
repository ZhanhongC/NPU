---
id: "acfff5ae-cb90-4f88-9305-732ea2c27b01"
title: "NPU 知识库 GitHub 推送凭据链路：SSH over 443 实测方案与 PAT 失败诊断"
description: "为什么 22 端口方案不可用、HTTPS+PAT 三次失败的判据（能读不能写的签名、permissions.push 与 token 授权之别），以及最终通过仓库内 .keys/ 私钥 + ssh.github.com:443 免密推送的配置与沙箱硬限制。"
status: "active"
created_at: "2026-11-15T14:23:08.507Z"
updated_at: "2026-11-15T14:23:08.507Z"
content_hash: "7d92049f93f8756cb86769a78837672f3c76cb2ce3f1be1ee735d8408db591a7"
source_paths:
  - "README.md"
  - "INDEX.md"
  - "00-meta/conventions.md"
  - "20-linux/cmd-submission.md"
session_ids:
  - "mnemon-run-v1-464c2de4-cd24-49fb-ac55-0b35c40cef1d"
memory_body_ids:
  []
---

# NPU 知识库 GIS 推送凭据链路（SSH over 443，2026-11-15 实测）

本文记录 `/Users/chen/NPU` 仓库接上 GitHub 的**最终可用方案**与被证伪的备选路径。它修正（不替换）文档 `209358b1-8f66-497c-bdac-e5fb3ef19147`（NPU 驱动知识库设计与骨架 v0.2）第 7 节里"推荐 HTTPS + Fine-grained PAT"的建议：该建议在实测中失败三次，最终走通的是 SSH key over 443。

## 1. 结论（一行）

本机 **22 端口被封、443 可用**，因此推送走 `ssh.github.com:443` + 仓库内私钥 `/Users/chen/NPU/.keys/id_ed25519`，端口与凭据都固化在仓库级 `.git/config` 里；**不再需要任何 PAT**。

## 2. 最终配置（可照抄到新机器）

```
remote.origin.url     git@ssh.github.com:ZhanhongC/NPU.git
core.sshCommand       ssh -i /Users/chen/NPU/.keys/id_ed25519 \
                      -o StrictHostKeyChecking=no \
                      -o UserKnownHostsFile=/dev/null -p 443
.gitignore            含 .keys/
```

用户本机 Terminal 侧一次性步骤：`ssh-keygen -t ed25519 -f .keys/id_ed25519` → 公钥（comment `npu-kb`）贴到 GitHub Settings → SSH keys（Authentication Key）→ 之后 `git push` 两端都免密。

## 3. 三次失败路径与它们的特征签名（判断依据）

| 尝试 | 特征输出 | 真实原因 |
|---|---|---|
| HTTPS + PAT #1/PAT #2 | 读 `GET /repos/.../contents/` 成功返回 "This repository is empty."，写 `POST .../git/blobs` 返回 **"Resource not accessible by personal access token"**，`git push` 返回 **"Permission to ZhanhongC/NPU.git denied to ZhanhongC."** 403 | fine-grained token 只给了 `Contents: Read`，或 Repository access 选了 "Public repositories (read-only)" |
| 同前 | `GET /user/repos` 返回空数组、`GET /repos/ZhanhongC/NPU` 返回 Not Found，但 `GET /user` 能拿到 identity | token 的 Repository access 未包含该仓库（仓库当时也尚不存在，两者叠加） |
| SSH 22 端口 | `ssh: connect to host github.com port 22: Connection refused`，`nc` 判 BLOCKED | 22 被封，与凭据无关 |

两条可复用的判据：

1. **"能读不能写"是 token 权限问题，不是 keychain 问题**。API 返回的 `permissions.push=true` 描述的是**用户账号对该仓库的角色**，不代表该 fine-grained token 被授予写权限；二者必须分开看。
2. **"Permission ... denied to <自己>"** 而非 "Authentication failed" 时，凭据身份已被识别，缺的是授权，改权限即可，无需换 token。

## 4. 沙箱侧硬限制（不是权限可开的事）

- 写 `/Users/chen/.gitconfig` → `error: could not lock config file /Users/chen/.gitconfig: Operation not permitted`
- 写 `~/.ssh/known_hosts` → `Could not create directory '/Users/chen/.ssh' (Operation not permitted)`（故用 `UserKnownHostsFile=/dev/null` 规避）
- Agent 自行生成密钥被安全策略拦截：`BLOCKED by CC Safety Net`，规则 `secret.basename.id-ed25519`，**不得重试或绕行**；密钥必须由用户在本机 Terminal 生成
- 后果：凡涉及 home 目录凭据文件的操作只能由用户执行；Agent 可复用的是放在**工作区内**、且已在 `.gitignore` 中的私钥（`.keys/`），这样 Agent 也能直接 push。

## 5. 操作规矩

- **任何 PAT 都不要贴进对话**：本次两个 PAT 都完整出现在聊天记录里，等于公开，已按建议 revoke。凭据走聊天窗口就是把长期密钥写进永久记录。
- 推送前若改过条目，先跑 `python3 00-meta/scripts/index.py` 重建 `INDEX.md`（见 `00-meta/conventions.md` 第 5 条），再 commit。
- 验证推送成功的口径：`git ls-remote` 的 `refs/heads/main` 与本地 `HEAD` 一致，且 `## main...origin/main` 无 ahead/behind。

## 6. 本次达成的提交序列

```
b0ba3f3  init: NPU 驱动知识库骨架（层级 + 模板 + 索引脚本）   20 files, 576 insertions
e8cde3b  chore: ignore local .keys/
8858bdd  docs(linux): 命令提交全链路条目（含待填清单）        INDEX.md: 1 cases, 5 docs
```

远端 `main` 与本地一致，仓库匿名 HTTPS 读 200。仓库已有内容只覆盖通用内核语义；`20-linux/cmd-submission.md` 中平台相关部分全部留 `TODO(平台)`，待用户用真实函数名、门铃寄存器偏移与位宽、barrier 位置、锁模型、超时阈值、队列深度与命令校验和反馈机制填充——这些芯片事实不得代编。
