# project-governance

[下载技能包 · v2.2.0](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip)

[English](README.en.md) · [MIT](LICENSE) · [协作指南](skills/project-governance/assets/GUIDE.md) · [文件管理](skills/project-governance/assets/FILES.md)

一个面向 Codex 的中文技能，让下次接手项目的开发者或 AI 能从仓库里找到当前任务、已做的决定、验证证据和下一步。运行脚本只依赖 Python 3.9+ 标准库。完整测试、版本关联和文件隔离检查需要 Git。

## 安装

下载独立技能包，解压后把含有 `SKILL.md` 的 `project-governance` 文件夹放到 `$CODEX_HOME/skills/`。默认位置是 `~/.codex/skills/`。从源码安装时只复制 [skills/project-governance](skills/project-governance/)。若已有同名目录，先核对差异，保留本地改动。

在新对话中试用以下请求。

> 使用 $project-governance 只读检查当前项目。列出现有管理入口、建议规模和待核实的测试命令，先不要写文件。

## 用临时目录试跑

在本仓库根目录运行，选择尚不存在的 demo 目录。Windows 也可将 python 改为 py -3。

```sh
mkdir demo
python -B -X utf8 skills/project-governance/scripts/probe.py demo
python -B -X utf8 skills/project-governance/scripts/init.py demo --dry-run
python -B -X utf8 skills/project-governance/scripts/init.py demo --goal "完成第一轮验证"
cd demo
python -B -X utf8 .project/manage.py resume
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/files.py check
```

初次运行会在目标项目建立 `.project/`，并向 `AGENTS.md` 追加接手入口。空项目的健康检查应显示 0 条记录。探测只列出候选命令。已有状态源、路径冲突或旧版本请先看[操作说明](skills/project-governance/scripts/setup.md)。

## 一次交接

1. `resume` 获取当前目标与 rev。用 `search 关键词` 查找相关记录，用 `checkpoint "变更前"` 保存管理状态。
2. 在仓库外创建 UTF-8 JSON 文件 patch.json，例如下面的任务。多人分工时各自使用稳定的 actor 和互不重叠的路径。
3. 在目标项目运行下方命令。把 REV 替换为本次读取的 rev。变更冲突时重新读取状态，合并自己的改动。

```json
{"items":[{"id":"T-001","kind":"task","title":"验证导出","status":"active","scope":["src/export"],"next":"添加样例并核对结果"}],"focus":"T-001"}
```

```sh
python -B -X utf8 .project/manage.py apply ../patch.json --actor dev-a --rev REV
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/manage.py search T-001 --full
```

`apply` 自动同步摘要。手工修改状态后需先运行 `sync`。项目测试另行运行。技术验证和用户验收分别记录，后者需要明确反馈。

## 适用范围

- Light、Standard、Multi 是管理规模建议。实际检查取决于记录中的字段。
- 状态源是 `.project/state.json`，摘要为 `.project/STATUS.md`。写锁只协调同一目录内的管理命令，无法锁定源码、同步聊天或协调不同克隆。
- 检查点保存管理状态和 Git HEAD。源码、未提交成果与大文件需要另行备份。
- 文件登记使用 SHA-256。隔离仅用于满足条件且明确授权的缓存或临时文件。先预览，默认不移动原件。
- 公开项目之前检查状态、快照、文件登记及路径中的私人信息。安装技能不会自动提交或上传项目。

[贡献与测试](CONTRIBUTING.md) · [安全与隐私](SECURITY.md) · [版本记录](CHANGELOG.md)
