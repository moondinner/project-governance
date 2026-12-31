# project-governance

[English](README.en.md) · [下载技能包 v2.2.0](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip) · [MIT 许可证](LICENSE)

**让新的 Codex 对话从上次停下的地方继续。** project-governance 把任务、决策、验证证据和下一步保存在项目仓库里。换一个对话或交给另一位开发者时，接手者可以直接查到项目进度。

比如，昨天的导出功能已经通过自动化测试，但用户还没看过导出的文件。今天接手时，你可以直接问：

> 哪些测试已经通过？还有什么需要我确认？谁正在修改导出模块？

只要上次交接留下了记录，Codex 就能指出测试证据、待验收项和已认领的目录。即使聊天记录不可用，这些信息也能随项目保留。

## 安装和首次使用

需要 Python 3.9+。核心脚本仅依赖标准库，无需数据库服务。完整测试、Git 提交核验和文件隔离检查需要 Git。

1. 解压[安装包](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip)，将含有 `SKILL.md` 的 `project-governance` 文件夹复制到 `$CODEX_HOME/skills/`，默认位置为 `~/.codex/skills/`。从源码安装时只复制[技能目录](skills/project-governance/)。已有同名技能时请先比较差异，保留本地改动。
2. 在目标项目的新对话中，先让 Codex 只读检查。

   > 使用 $project-governance 查看当前项目，列出现有管理入口、建议的管理规模和候选测试命令。先不要写文件。

3. 确认适合初始化后，再让 Codex 建立管理文件。

   > 使用 $project-governance 初始化当前项目，保留已有 AGENTS.md 内容，完成后检查能否正常接手。

探测会检查技术栈、模块、Git 和已有管理入口。候选命令需要另行验证。已有权威状态源时应沿用它。遇到路径冲突或需要升级旧版本时，先看[操作说明](skills/project-governance/scripts/setup.md)。

## 交接如何工作

在同一工作目录中，管理、开发和实验对话都通过 `.project/state.json` 交接。每次接手先读简报，按编号查细节，结束前写下实际改动、证据和下一步。

| 你想知道什么 | 可以直接问 Codex | 对应操作 |
| --- | --- | --- |
| 当前进度 | 上次做到哪里了？哪些任务被阻塞或暂停？ | `resume` |
| 决策依据 | 为什么选现在的导出格式？之前的方案被什么取代了？ | `search` |
| 并行分工 | 先检查范围冲突，再认领导出模块。 | `apply` |
| 验证与验收 | 列出技术验证已通过、仍需人工确认的功能。 | 查看任务证据和验收记录 |
| 文件变化 | 核对已登记的交付物，找出变化的文件。 | `files.py check` |
| 磁盘占用 | 只读扫描大文件和重复文件，先不要移动任何文件。 | `files.py scan --duplicates` |

### 任务、决策和验收

需求、里程碑、任务、决策、实验、交付、验收和发布都可以单独编号，通过 `links` 关联、用 `depends` 声明依赖。实验可以记录输入、参数、复现步骤和反例，决策可以记录适用范围和替代依据。

- **技术验证**用 `verified`，在 `evidence` 中说明运行了什么、结果如何、还有什么没测。
- **人工验收**用 `accepted`，需要明确的用户反馈并记录在 `feedback` 中。管理健康检查和项目测试分别运行。
- **暂停**用 `paused`。通过 `apply` 恢复时需要写明恢复依据。

### 多个对话同时开发

每位参与者用稳定的 `actor` 标识自己，声明准备修改的 `scope`。例如，一个对话认领了 `src/export`，另一个对话再认领 `src/export/pdf` 时会收到冲突提示。修改不同目录的参与者仍需使用最新的状态版本 `rev`。

写入锁只协调同一工作目录里的管理命令。它不会锁定源码、同步聊天、替你合并 Git 冲突或协调不同克隆。检查点只保存管理状态和 Git HEAD，未提交的源码、素材及大文件需要另行备份。

## 适用场景与规模

| 规模建议 | 常见场景 | 重点记录 |
| --- | --- | --- |
| Light | 小工具、早期原型 | 当前目标、任务、下一步 |
| Standard | 长期软件开发、算法研究、科研实验 | 需求、决策、可复现的验证证据、验收 |
| Multi | 多组件工程、多个团队或 AI 协作 | 组件依赖、负责人、独立开发范围 |

规模用于建议管理深度。实际检查取决于记录中的字段。游戏、三维建模、视频和文档项目也可以用它跟踪原件、制作版本和最终交付物。

## 文件与资产管理

V2.2 支持按用途分级、登记来源和版本、核对 SHA-256 指纹，以及在指定预算内扫描重复文件。以下分级是管理约定，不改变系统权限。

| 等级 | 默认用途 | 处理原则 |
| --- | --- | --- |
| L0 | 原始素材、未分类文件 | 保护原件，避免自动覆盖 |
| L1 | 源码、文档、交付物 | 追踪版本，登记关键文件 |
| L2 | 实验数据、构建产物 | 按实验或版本分开存放 |
| L3 | 缓存 | 先预览，再判断是否可隔离 |
| L4 | 临时文件 | 同样需要核实资格和授权 |

扫描不会删除文件。只有 Git 仓库根目录 `cache/` 或 `temp/` 下符合条件、登记为 `disposable` 的文件，才可在明确授权后隔离。隔离可恢复，不释放磁盘空间。详见[文件管理指南](skills/project-governance/assets/FILES.md)。

## 在临时项目中试跑

从本仓库根目录开始，选择一个尚不存在的 `demo` 目录。Windows 可将 `python` 换成 `py -3`。

```sh
mkdir demo
python -B -X utf8 skills/project-governance/scripts/probe.py demo
python -B -X utf8 skills/project-governance/scripts/init.py demo --dry-run
python -B -X utf8 skills/project-governance/scripts/init.py demo --goal "验证导出功能"
cd demo
python -B -X utf8 .project/manage.py resume
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/files.py check
```

空项目的健康检查应显示 0 条记录。初始化后，项目中的主要文件如下。

```text
demo/
├── AGENTS.md           # Codex 接手入口
└── .project/
    ├── state.json      # 任务和决策的统一状态源
    ├── STATUS.md       # 自动生成的进度摘要
    ├── GUIDE.md        # 协作与维护说明
    ├── manage.py       # 状态管理工具
    ├── files.json      # 文件登记簿
    ├── FILES.md        # 文件管理规则
    ├── files.py        # 文件核验和扫描工具
    └── history/        # 首次创建检查点或应用变更时生成
```

### 认领第一项任务

保持在 `demo` 目录。在它的上一级新建 UTF-8 文件 `patch.json`，写入以下内容。

```json
{
  "items": [{
    "id": "T-001",
    "kind": "task",
    "title": "验证导出功能",
    "status": "active",
    "scope": ["src/export"],
    "next": "添加样例并核对导出结果"
  }],
  "focus": "T-001"
}
```

将下方的 `REV` 替换为刚才 `resume` 输出的版本值。

```sh
python -B -X utf8 .project/manage.py checkpoint "首次认领前"
python -B -X utf8 .project/manage.py apply ../patch.json --actor dev-a --rev REV
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/manage.py search T-001 --full
```

最后一条命令应显示任务负责人 `dev-a` 和范围 `src/export`。`apply` 自动同步摘要，手工编辑状态后请运行 `sync`。如果版本冲突，重新读取状态、核对其他人的改动并合并自己的变更。

公开仓库前，请检查状态、快照、登记簿及文件路径中的私人信息。安装技能不会自动提交或上传项目。

[协作指南](skills/project-governance/assets/GUIDE.md) · [贡献与测试](CONTRIBUTING.md) · [安全与隐私](SECURITY.md) · [版本记录](CHANGELOG.md)
