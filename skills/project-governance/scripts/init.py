"""Initialize a local project without replacing existing management files."""
from probe import inspect, audit
import argparse
import json
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("root", type=Path)
parser.add_argument("--name")
parser.add_argument("--goal")
parser.add_argument("--dry-run", action="store_true")
parser.add_argument("--adopt",action="store_true",help="已有规划文件，经核对允许并存")
args = parser.parse_args()
root = args.root.resolve(strict=True)
if not root.is_dir() or root == Path(root.anchor) or root == Path.home():
    sys.exit("请选择具体项目目录")
profile = inspect(root)
print(json.dumps(profile,ensure_ascii=False))
if profile["mode"] == "external":
    print(json.dumps(audit(root),ensure_ascii=False))
    sys.exit("已有权威状态源，仅只读检查" if not args.dry_run else 0)
if profile["mode"]=="conflict" or (profile["mode"]=="review" and not args.adopt and not (root/".project").exists()):
    sys.exit("检测到已有管理资料，请先核对")
folder = root / ".project"
agents = root / "AGENTS.md"
assets = Path(__file__).resolve().parents[1] / "assets"
marker = "<!-- project-governance v1 -->"
entry = marker + """
## 工程管理

接手运行 `python -B -X utf8 .project/manage.py resume`。按需查 [.project/GUIDE.md](.project/GUIDE.md) 和 search，详情加 --full。
并行开发使用 apply 认领独立范围，禁止直接并发编辑状态。实质改动前检索相关决策并保存检查点。阶段结束更新 .project/state.json，运行同一脚本的 sync 和 health，再报告项目测试结果与未验证项。暂停项不自动恢复，人工验收需明确反馈。纯问答免记录。
"""
entry+="""\n## 文件管理 V2.2

文件操作按需查 [.project/FILES.md](.project/FILES.md)。使用 `python -B -X utf8 .project/files.py check` 核对登记项，scan 按需运行。保护原件，隔离须明确授权。\n"""
for path in (folder,agents):
    if path.is_symlink() or path.resolve() != path:
        sys.exit(f"路径冲突 {path}")
original = agents.read_bytes() if agents.exists() else b""
content = original.decode("utf-8-sig")
if "\0" in content:
    sys.exit("请先核对 AGENTS.md 编码")
if folder.exists() or marker in content:
    if marker in content and all((folder/f).is_file() for f in ["state.json","manage.py","STATUS.md","GUIDE.md"]):
        print("已有管理目录，保留原状，请按 GUIDE.md 核对")
        sys.exit(0)
    sys.exit("管理路径冲突或初始化不完整，已停止，请先核对")
if (root/"planning/current.json").exists():
    sys.exit("检测到已有项目管理状态源，请沿用或先规划迁移")
files = {name:(assets/name).read_bytes() for name in ["manage.py","GUIDE.md","files.py","files.json","FILES.md"]}
profile = dict(profile,mode="native")
state = dict(schema=2,profile=profile,name=args.name or root.name,goal=args.goal or "待明确",
             baseline="待核实",focus="",handoff="管理初始化",items=[])
files["state.json"] = (json.dumps(state,ensure_ascii=False,indent=2)+"\n").encode()
print(root, "新建 .project/ 和", "追加 AGENTS.md" if agents.exists() else "新建 AGENTS.md")
if args.dry_run:
    sys.exit(0)
folder.mkdir()
for name,body in files.items():
    with (folder/name).open("xb") as out:
        out.write(body)
if (agents.read_bytes() if agents.exists() else b"") != original:
    sys.exit("AGENTS.md 已变化，请手动核对接手入口")
with agents.open("ab" if agents.exists() else "xb") as out:
    out.write((("\n\n" if original else "")+entry).encode())
for command in ("sync","health"):
    subprocess.run([sys.executable,"-B","-X","utf8",str(folder/"manage.py"),command],check=True)