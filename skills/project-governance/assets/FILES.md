# V2.2 文件管理

在根目录运行 `python -B -X utf8 .project/files.py` 加以下子命令。仅按需扫描。文件登记用 files.json，任务仍由 state.json 管理。无需建立空目录。

- scan 统计文件数、逻辑容量、大文件和 L1 内临时扩展名。--full 展开前 5 项，--limit 调整。--large 100 为大文件阈值 MiB。跳过版本库、管理目录、链接、嵌套仓库和部分依赖。watch 仅列要求登记的根目录，未登记仅提示。可调整 roots，未分类默认 L0。
- scan --duplicates --budget 64 --max-mib 8 只对预算内同大小非空文件计算 SHA-256。不据此删除。逻辑重复量可能包含硬链接。
- register docs/spec.md --purpose "设计依据" --source "用户提供" --module docs --task T-001 --version v1 登记单文件。任务可省略，来源可用 file:相对路径。show 路径 查记录。check 复核所有登记文件、来源和任务。仅登记关键基准和交付物，勿登记密钥。
- update 路径 --confirm 旧SHA256 --reason "依据" --version v2 --life active 明确变更，保留旧指纹和元数据。life 可用 active、superseded、archived、disposable。归档只改状态，指纹不能替代备份。
- L0 原件和未知项禁止自动覆盖，L1 源码及交付物须追踪，L2 实验独立保存。L3 缓存与 L4 临时文件先 preview，限 Git 仓库根 cache/ 或 temp/ 下已登记 disposable、无跟踪、无链接、指纹一致的单文件。经用户明确许可后用 quarantine 路径 --confirm 完整SHA256 移入 .project/quarantine，restore 路径 --confirm 完整SHA256 恢复到空闲原路径。无永久删除命令。隔离不释放磁盘容量，勿提交隔离内容。操作前暂停并发文件改写，异常中断核对登记与原路径。

等级是管理约定，不改变操作系统权限。外部扫描仅允许 scan --root 目标目录，使用调用方规则，不读取目标登记簿。