# Magpie Fork 功能地图

本文件是 `qiuziz/magpie`（`doubao-ci` 分支）相对上游 `yetone/magpie` 全部定制补丁的**唯一权威索引**。每次新增、修改或删除 `patches/*.patch` 时，必须同步更新本文件；GitHub Actions `doubao-build.yml` 会在构建前执行 `python3 scripts/check-fork-feature-map.py` 强制校验。

## 基准与流水线

- **上游仓库**：`https://github.com/yetone/magpie`（每日 02:00 CST 拉取上游 `main` tip）
- **补丁仓分支**：`qiuziz/magpie` @ `doubao-ci`
- **发布产物**：滚动 Release `doubao-latest`（`magpie-linux-amd64` + `.sha256`）
- **线上部署**：`txy` 每日 04:30 CST（+0~5 分钟随机延迟）通过系统级 `magpie-doubao-deploy.timer` 比对 `.sha256`，变更后自动下载替换并重启 `magpie`
- **回滚命令**：`ssh txy 'cp -p /root/.local/bin/magpie.prev /root/.local/bin/magpie && XDG_RUNTIME_DIR=/run/user/0 systemctl --user restart magpie'`
- **关联 Brain 控制面**：`/Users/qiuz/work/brain/projects/magpie-fork`

## 定制补丁总览

| ID | 能力模块 | 补丁文件 | 涉及上游文件 | 上游冲突策略 | 验证/自检 |
|---|---|---|---|---|---|
| `doubao-sessions` | 豆包 CLI 会话扫描、Transcript 还原与 CLI agent 名称注册 | `patches/doubao.patch` | `internal/sessions/doubao.go`、`internal/sessions/sessions.go`、`internal/sessions/transcript.go`、`internal/cli/sessions_cli.go` | **保留 fork**：上游不原生支持豆包 CLI 会话格式；冲突时基于上游最新 `main` 重新 rebase 补丁 | `doubao-build.yml` 落地自检（文件存在 + `case "doubao"` / `doubaoTranscript` / `Doubao CLI`） |
| `cloudflare-tool-content` | Cloudflare Workers AI 严格 schema 兼容（`tool_calls` 消息不静默省略 `content`） | `patches/cloudflare-tool-content.patch` | `internal/gateway/chat.go` | **上游合入后可移除**：若上游 `buildChat` 已对 `api.cloudflare.com` 做同等处理则删此补丁 | `doubao-build.yml` 落地自检（`api.cloudflare.com`） |
| `deveco-sessions` | DevEco Code（OpenCode 二开）会话扫描、Transcript 还原与本地用量统计 | `patches/deveco.patch` | `internal/sessions/deveco.go`、`internal/sessions/deveco_test.go`、`internal/sessions/access.go`、`internal/sessions/sessions.go`、`internal/sessions/calls.go`、`internal/sessions/call_cache.go`、`internal/sessions/transcript.go`、`internal/sessions/transcript_opencode.go`、`internal/sessions/search.go` | **上游合入后可移除**：若上游在 `internal/sessions/` 原生接入 `deveco.db` 读取则删此补丁 | `doubao-build.yml` 落地自检（`deveco.go` + `devecoCallFiles` + `"deveco":` + `devecoFileOf`）+ `go test` |

## 关联运行态插件 Fork（不在本仓构建，仅作索引）

`txy:/root/.config/magpie/plugins.json` 当前挂接的本地插件 fork（运维记录在 `brain/projects/vps/docs/`）：

- `/root/minimax-fork`（见 `projects/vps/docs/2026-12-07-txy-minimax-fork-rebase-0.2.13.md`）
- `/root/dumate-fork`（见 `projects/vps/docs/2026-12-20-txy-dumate-fork-version-header.md`）
- `/root/aws-quick-fork`（当前 `off: true`）

## 机读清单（CI 同步守卫事实源）

```json fork-feature-map
{
  "schemaVersion": 1,
  "repo": "qiuziz/magpie",
  "branch": "doubao-ci",
  "upstreamRepo": "yetone/magpie",
  "features": [
    {
      "id": "doubao-sessions",
      "title": "豆包 CLI 会话解析与 Transcript 还原",
      "patch": "patches/doubao.patch",
      "purpose": "让 magpie 识别豆包 CLI trajectory.jsonl 会话、还原对话正文并在 CLI 注册 doubao agent 名称",
      "conflictPolicy": "keep-fork",
      "files": [
        "internal/cli/sessions_cli.go",
        "internal/sessions/doubao.go",
        "internal/sessions/sessions.go",
        "internal/sessions/transcript.go"
      ],
      "verify": "doubao-build.yml Apply patches grep checks + go build"
    },
    {
      "id": "cloudflare-tool-content",
      "title": "Cloudflare Workers AI tool_calls 空 content 兼容",
      "patch": "patches/cloudflare-tool-content.patch",
      "purpose": "Cloudflare /ai/v1/chat/completions 严格校验 role 与 content 字段，带 tool_calls 的 assistant 消息不得静默省略 content",
      "conflictPolicy": "drop-if-upstreamed",
      "files": [
        "internal/gateway/chat.go"
      ],
      "verify": "doubao-build.yml Apply patches grep api.cloudflare.com + go build"
    },
    {
      "id": "deveco-sessions",
      "title": "DevEco Code 会话扫描与本地用量统计",
      "patch": "patches/deveco.patch",
      "purpose": "复用 OpenCode SQLite 读取器解析 ~/.local/share/deveco/deveco.db，使 DevEco Code 的会话、Transcript 与非网关 token 用量计入 Magpie",
      "conflictPolicy": "drop-if-upstreamed",
      "files": [
        "internal/sessions/access.go",
        "internal/sessions/call_cache.go",
        "internal/sessions/calls.go",
        "internal/sessions/deveco.go",
        "internal/sessions/deveco_test.go",
        "internal/sessions/search.go",
        "internal/sessions/sessions.go",
        "internal/sessions/transcript.go",
        "internal/sessions/transcript_opencode.go"
      ],
      "verify": "doubao-build.yml Apply patches grep checks + go test ./internal/sessions -run TestDevEcoSessionsAndCalls + go build"
    }
  ]
}
```
