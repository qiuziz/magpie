# magpie fork：豆包（doubao）解析器补丁

默认分支 `doubao-ci` 只放两样东西：`patches/doubao.patch` 和构建工作流。
每次运行都重新拉 `yetone/magpie` 的最新 `main`，打补丁，编译静态 linux/amd64
二进制，发到滚动 Release `doubao-latest`（`magpie-linux-amd64` + `.sha256`）。

上游改动了补丁涉及的 4 个文件时会 `git apply` 失败 → 本次构建失败、线上保留
旧版本；此时在本地改好补丁，更新 `patches/doubao.patch` 再推一次即可。

补丁内容见 README 上一级仓库（`~/work/magpie-fork/README.md`）与 workflow 里的落地自检。
