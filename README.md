# magpie fork：豆包（doubao）解析器补丁

默认分支 `doubao-ci` 只放两样东西：`patches/doubao.patch` 和构建工作流。构建全程在 GitHub Actions
上执行，不依赖任何本机（Mac 上没有任何 magpie 定时任务）。

## 链路

```
GitHub 定时 02:00 Asia/Shanghai（schedule: 0 18 * * *）
  → clone yetone/magpie 上游 main
  → 与 doubao-latest Release body 里的 upstream sha 比对
      相同 → already built <sha>, skipping（不重复构建）
      不同 → git apply --3way patches/doubao.patch
             → assetpack/datapack → 交叉编译 linux/amd64（nogui packedassets grpcnotrace）
             → 发滚动 Release doubao-latest：magpie-linux-amd64 + magpie-linux-amd64.sha256
txy
  → magpie-doubao-deploy.timer（hourly）先只拉 .sha256 比对，一致即退出
  → 否则下载、验 sha、--version 试跑、备份 magpie.prev、install、重启、自检
```

- 触发：`schedule`、`push`（仅 `patches/doubao.patch` 或本工作流文件）、`workflow_dispatch`（`force=true` 忽略比对）。
- 版本号 `<上游最新 tag>+doubao.<上游短 sha>`，例如 `0.1.6462+doubao.aee33d4`。
- 补丁内容（4 个文件：新增 `internal/sessions/doubao.go`，注册 `sessions.go`、`transcript.go`、`internal/cli/sessions_cli.go`）说明见上一级 `~/work/magpie-fork/README.md`。

## 已知坑

- 补丁打不上就整轮失败，`doubao-latest` 保持上一次成功产物，txy 因 sha 未变不动，线上不会半上。此时本地改补丁、更新 `patches/doubao.patch` 再推，push 会自动触发重编。
- txy 部署脚本别用 `magpie healthcheck` 判定存活：网关要求鉴权时它返回 401，会误报「not as a magpie gateway」并让部署以 exit 1 收尾（二进制其实已生效）。改用 HTTP 状态码，200/401 都算健康。
- 仓库连续 60 天无活动时 GitHub 会自动停用 schedule，`gh workflow enable doubao-build.yml -R qiuziz/magpie` 一次即恢复。
- 首次构建约 2 分钟；同上游 sha 不重复发布，txy 侧每小时一次比对，无变化秒退。

## 功能地图与 CI 同步守卫

- 全部定制补丁清单见 [`docs/fork-feature-map.md`](docs/fork-feature-map.md)。
- 新增、修改或删除 `patches/*.patch` 必须同步更新功能地图；`doubao-build.yml` 会在构建前运行 `python3 scripts/check-fork-feature-map.py`。
