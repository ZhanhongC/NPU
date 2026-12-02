知识库仓库 https://github.com/ZhanhongC/NPU（main），本地 /Users/chen/NPU；推送走 SSH over 443：origin=git@ssh.github.com:ZhanhongC/NPU.git，core.sshCommand 用 .keys/ 内密钥（.gitignore 已忽略），无需 PAT。
§
Homebrew 7.0.13-228-g2595f4b 已装在 /opt/homebrew（macOS 27.2.1 arm64，属主 chen:staff，无 sudo；官方 install.sh 不可用，改用 git 浅克隆 Homebrew/brew；PATH 由 ~/.zprofile 的 brew shellenv 提供，DSH 的 bash 工具需自行 export PATH）。关键坑：仓库里一个 tag 都没有时，update.sh 的 `if [[ "${DIR}" == "${HOMEBREW_REPOSITORY}" && -z "$(git tag --list)" ]]; then HOMEBREW_UPDATE_FORCE=1; fi` 会强制 `git fetch --tags` 拉全量历史，本机网速下必然卡死（表现为 brew update 长时间无输出）；补上 release tag（已拉到 7.0.14，共 546 个）后 brew update 3 秒完成 "Already up-to-date."。
§
回复格式（用户定）：默认「两行结论 + 证据」——先给两行结论，再给证据（file:line、命令输出、数值）；不要长表格与铺垫。
