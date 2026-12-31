# 通用工程管理 V2.2

以用户指定的根目录为准，阅读已有 AGENTS.md、README、构建配置、Git 状态和管理入口。使用 Python 3.9+ 标准库，下面的 S 指本 Skill 的绝对路径。所有路径加引号。先运行只读探测，可同时传多个根目录。

```text
python -B -X utf8 "S/scripts/probe.py" "<项目根目录>"
```

核实 stacks、components、commands 和 modules。技术栈来自清单与目录，候选命令不代表实际执行或通过。按 mode 分流。

- external 直接使用既有管理机制。可识别 planning/current.json 的 sources 指向的 plan 和 task，读取里程碑、依赖、证据路径、暂停数量和交接。检查 issues 与原生校验结果，分别报告。陌生格式按仓库规则读取，不迁移、不创建第二份状态源。
- review 或 conflict 先核查规划文件与所有权。已有权威机制时沿用。只有确认纯路线文档可以并存时才可对 review 使用 --adopt，路径冲突不得覆盖。检查其他自定义系统，即使探测显示 new。
- native 查阅项目内 .project/GUIDE.md 和脚本来源。已安装直接接手。只有用户要求升级才执行下方升级流程。
- new 按下方初始化。多仓库分别确认实际边界，未要求时不要逐个安装。外部根目录通过 probe.py 逐个汇总，不跨仓库写入。

## 初始化

```text
python -B -X utf8 "S/scripts/init.py" "<项目根目录>" --dry-run
python -B -X utf8 "S/scripts/init.py" "<项目根目录>"
```

可传 --name、--goal。空项目可直接初始化，未知目标留待明确。生成 .project/ 和 AGENTS.md 接手段。保留既有约定，不自动安装依赖、钩子、初始化 Git、提交或发布。核查 Git 忽略规则和变更范围。

按实际证据校准 state.json 的 profile、目标与基准，保留已有记录。light 仅需当前目标与必要任务。standard 补齐需求、验证和决策。multi 明确组件、依赖、负责人及范围。软件项目核对构建及测试入口，实验项目记录输入与复现条件，内容或游戏项目区分源资产、交付、技术验收与用户反馈。将已核实的特有规则写入 GUIDE.md 项目约定段，避免重复。无证据不填完成、版本或验收结论。

## 日常与验收

在项目根目录运行 `python -B -X utf8 .project/manage.py resume`，按 GUIDE.md 使用 search、checkpoint、apply、archive。并发时只用 apply，先认领后开发。更新后依次执行 sync、health、resume，核对摘要、测试证据与未解决事项。归档仍可检索。纯问答不登记。管理检查和实际生产测试分别报告。

## 从 V1 升级

在独占维护窗口先运行 `python -B -X utf8 "S/scripts/upgrade.py" "<项目根目录>"`。仅支持原版 v1 脚本。核对预检后加 --apply，保留历史与自定义说明，原四文件备份在 .project/backup-v1。失败先比对原件和备份。手动回退前另存后续变化，再恢复这四份文件。自改脚本或未知版本逐项比对，不强制覆盖。Skill 自测使用 `python -B -X utf8 "S/scripts/smoke.py"`，只写临时目录。
## 文件模块

新建项目自带文件模块。已有 V2 或完成 V1 升级后，按授权运行 scripts/install_files.py 根目录 预检，再加 --apply。新增 files.py、files.json、FILES.md，保留旧任务与自定义规则，备份 AGENTS.md 后追加说明。核对 files.py check 与 manage.py health。回退先保存新增登记和隔离文件，再比对 AGENTS.pre22.md 移除本轮追加段及模块文件。