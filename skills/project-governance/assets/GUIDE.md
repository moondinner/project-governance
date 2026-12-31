# 工程管理与接手

默认使用简报。resume、health、archive、search 可加 --full 展开。检索默认返回 5 条，可用 --offset 5 翻页、--limit 3 控制数量。优先用编号定位后展开，避免全量读取。apply 已自动同步，成功后直接 health。

在仓库根目录运行 Python 3.9+，仅使用标准库。以下 python 可替换为 python3 或 py -3。

- 接手用 `python -B -X utf8 .project/manage.py resume`。先核对当前目标、真实调用入口、Git 差异和未跟踪文件。暂停项等待明确恢复。
- 改动前用 `python -B -X utf8 .project/manage.py search 关键词` 核对历史决策及适用范围。实质开发前和阶段切换时运行 `python -B -X utf8 .project/manage.py checkpoint "目标、进展、恢复点和下一步"`。history 保存管理状态与 Git HEAD，不含源码或未提交改动。另行保留必要的源码、资产和实验基准。恢复时比对快照中的 state 并选择性合并，保留新记录。
- 单人可编辑 state.json，多人统一使用下方 apply。更新后运行 `python -B -X utf8 .project/manage.py sync` 和 `python -B -X utf8 .project/manage.py health`。STATUS.md 自动生成。管理检查只验证结构、关联、摘要和入口，项目测试另跑。纯问答无需建档。

## 数据约定

name、goal、baseline、handoff 分别记录项目名、长期目标、已核实基准和最近交接。focus 留空或指向 active、blocked、pending 的编号。items 按优先级排序。最小实例可按需扩展。

```json
{
  "id": "T-001", "kind": "task", "title": "修复空输入处理", "status": "active",
  "goal": "空输入可安全退出", "criteria": "空输入测试及原回归通过",
  "next": "补充边界用例", "recovery": "改动前的提交或备份路径",
  "links": [], "evidence": "", "feedback": ""
}
```

- kind 可用 requirement 需求、 milestone 里程碑、task 开发、delivery 交付、experiment 实验、review 人工验收、decision 决策、release 版本。各自独立建项，通过 links 关联。编号全局唯一，已归档的修正用新编号引用原项。
- status 可用 planned、active、blocked、paused、pending、verified、accepted、done、rejected、retired。进行中、阻塞、待核对须写 next。后五种状态须写 evidence，记录实际改动、验证命令、结果、证据路径与未覆盖范围。accepted 仅在明确人工确认后填写原意及来源到 feedback。技术验证使用 verified。拒绝或替代时保留原因。
- 实验单独存放，记录输入、参数、复现步骤、结果和回退。版本记录区分当前源码、默认版本和交付实际使用版本。决策说明适用范围、反例及取代关系。交接只写本阶段关键变化与下一步。
- 不写入密钥、敏感数据、原始日志或大文件。沿用项目已有测试、发布与审批流程。
## V2 协作与维护

profile 保存探测时的技术栈、规模、模块建议与候选命令。light 只维护目标和当前任务。standard 关联需求、验收和决策。multi 按组件划分 scope，独立仓库各自保留状态源，在上层任务用 repo、外部编号和固定提交关联。探测结果可人工校准，模块是记录建议，检查按实际字段触发。候选命令必须先核实。

推荐统一使用 apply。先 resume 读取 rev，准备仓库外 UTF-8 JSON 局部变更文件，再执行

```text
python -B -X utf8 .project/manage.py apply "<变更文件>" --actor dev-a --rev "<刚读取的rev>"
```

```json
{"items":[{"id":"T-001","kind":"task","title":"修复空输入","status":"active","scope":["src/input"],"next":"复现并补测试","depends":[]}],"focus":"T-001"}
```

按 id 合并字段，数组整体替换，active 由当前 actor 认领，scope 用仓库相对目录或文件，根范围为 "."。depends 表示前置，links 仅关联。移交由原认领者改为 planned 并清空 owner 和 focus。暂停恢复必须先获用户明确同意，写 resumeReason。冲突后重新读取并合并，不强行覆盖。write.lock 只协调同一目录的协作写入，异常退出先确认无人写入并备份后再处理残留锁。不同克隆仍需 Git 审查。

apply 自动保存变更前快照，刷新摘要。若摘要受保护，先查状态是否已写入，保留手工内容再 sync。done、accepted、rejected、retired 自动标记归档，通过 archive 列出，search 仍可查。结束焦点任务时同批设 focus 为空。归档记录用新编号关联修订。health 提醒逾期或缺日期的开放项，不代替人审核。

- quality 用 criteria、evidence 区分测试与人工验收。git 可填写 commit 完整小写提交号。assets 或 release 可用 files 对象映射仓库相对路径到小写 SHA-256，建议只绑定不可变交付物。health 核验两类引用。
- experiments 记录输入、变量、对照与反例。decision 记录 scope、依据和取代关系。release 写明实际版本、默认版本与恢复点。requirement 经 links 关联实现和 review。handoff 仅保留最新关键结果，详细证据放在对应记录。
