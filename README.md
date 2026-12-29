# liuliu-context-checkpoint

溜溜 · 上下文管理，是一个为 Codex 长对话设计的中文 Skill。将关键决策、已验证的进度、未解决的问题和下一步整理成 Markdown，方便在新对话里接着做。

## 快速上手

在旧对话中发送 `$liuliu-context-checkpoint 存档并迁移`。将导出的“上下文迁移”文件上传到新对话。安装了此 Skill 的环境可以识别交接标记。附件只提供历史背景，具体操作依照当前授权执行。

| 指令 | 交付内容 | 更新项目存档 |
| --- | --- | --- |
| `$liuliu-context-checkpoint 存档` | 阶段存档 | 是 |
| `$liuliu-context-checkpoint 恢复` | 恢复简报和下一步 | 否 |
| `$liuliu-context-checkpoint 迁移` | 独立交接文档 | 否 |
| `$liuliu-context-checkpoint 检查` | 记录差异和待核实事项 | 否 |
| `$liuliu-context-checkpoint 存档并迁移` | 本地存档和迁移文档 | 是 |

## 安装

需要 Git、Python 3.9 或更高版本，以及支持 Skill 的 Codex 环境。Python 脚本只用标准库。

**v2.2 提示词依赖**

五种模式生成或审查交接提示词时使用 [liuliu-prompt-forge](https://github.com/gubanqi/liuliu-prompt-forge#安装)。本仓库未捆绑该技能。请将它单独安装到 Codex 技能目录，并保留目录名 `liuliu-prompt-forge`。缺少依赖时只交付可核实的资料稿，注明未生成提示词，不会自动调用其他同类技能。

在 PowerShell 中执行以下命令。如果已安装其中一个技能，请跳过对应的 git clone 命令。

```powershell
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
git clone https://github.com/gubanqi/liuliu-prompt-forge.git (Join-Path $base 'skills/liuliu-prompt-forge')
git clone https://github.com/gubanqi/liuliu-context-checkpoint.git (Join-Path $base 'skills/liuliu-context-checkpoint')
```

在新对话中输入 `$liuliu-context-checkpoint` 查看用法。

## 存档与隐私

- 项目根目录的 `AI交接记录/` 包含当前交接稿、决策日志、进度日志和历史快照。恢复不会回滚代码。
- 仅处理当前可见的对话和可访问的资料，无法找回已丢失的上下文。建议在关键阶段主动存档。
- 交接文件可能包含本地路径、研究数据和未公开的项目细节。对外分享前请检查内容。建议在各业务项目的 Git 忽略规则中加入 `AI交接记录/`，提交前检查导出文档。
