---
name: project-governance
description: 初始化、审计或升级仓库内工程管理与 Agent 交接。适用于空项目、已有工程、多组件工作区、研究与内容生产，支持按项目适配任务、决策、验收、并行认领和版本追踪、文件登记、容量与重复文件巡检。普通开发或咨询不自动初始化。
---

# 通用工程管理 V2.2

初始化、适配、跨仓库探测或升级时读取 [操作说明](scripts/setup.md)。已有管理机制沿用其规则，禁止新建第二份状态源。普通咨询不运行管理命令。

已安装项目按 AGENTS.md 接手。在项目根目录以 python -B -X utf8 .project/manage.py 运行以下子命令。

- 接手一次 resume。按任务 search 关键词，再 search 编号 --full 查详情。按需查 GUIDE.md，避免重复读取状态、历史和日志。涉及暂停、认领范围、依赖或恢复点时先核实完整记录。
- 修改前 checkpoint 保存基准。并发用 apply 搭配 --actor、--rev，成功后直接 health。手工改状态才需要 sync。人工确认必须有明确反馈。
- 仅在摘要不足时加 --full。旧版无此参数则沿用原命令。项目规定的测试和检查照常执行。
文件管理按需读 [说明](assets/FILES.md)。已有 V2 用 scripts/install_files.py 根目录 预检，明确要求升级后加 --apply。外部仓库仅运行 assets/files.py scan --root 根目录，不落盘。日常仅核对相关登记项，不自动隔离。