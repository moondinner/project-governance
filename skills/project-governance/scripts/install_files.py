"""Additive v2.x extension. No changes to existing state or scripts."""
import argparse,json,sys,subprocess
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument("root",type=Path)
parser.add_argument("--apply",action="store_true")
args=parser.parse_args()
root=args.root.resolve(strict=True)
folder=root/".project"
assets=Path(__file__).resolve().parents[1]/"assets"
agent=root/"AGENTS.md"
files=["files.py","files.json","FILES.md"]
entry="""## 文件管理 V2.2

文件操作按需查 [.project/FILES.md](.project/FILES.md)。使用 `python -B -X utf8 .project/files.py check` 核对登记项，scan 按需运行。保护原件，隔离须明确授权。"""
if (root/"planning/current.json").exists() or any(x.is_symlink() or x.resolve()!=x for x in [folder,agent]+[folder/n for n in files+["state.json","manage.py","GUIDE.md","STATUS.md"]]):
    sys.exit("路径冲突")
old=agent.read_bytes()
if b".project/manage.py" not in old or json.loads((folder/"state.json").read_bytes()).get("schema")!=2 or not all((folder/n).is_file() for n in ["manage.py","GUIDE.md","STATUS.md"]):
    sys.exit("需要已安装的 V2")
if any((folder/n).exists() for n in files) or entry.encode() in old:
    if entry.encode() in old and all((folder/n).is_file() for n in files) and (folder/"files.py").read_bytes()==(assets/"files.py").read_bytes():
        print("已安装，保留登记簿")
        sys.exit(0)
    sys.exit("文件管理路径冲突，请核对")
print("新增",files,"追加 AGENTS.md，原件备份 .project/AGENTS.pre22.md")
if args.apply:
    lock=folder/"write.lock"
    with lock.open("x") as f:
        f.write("install_files")
    made=[]
    changed=old+b"\n\n"+entry.encode()+b"\n"
    try:
        for name in ["AGENTS.pre22.md"]+files:
            data=old if name=="AGENTS.pre22.md" else (assets/name).read_bytes()
            with (folder/name).open("xb") as f:
                made.append(folder/name)
                f.write(data)
        subprocess.run([sys.executable,"-B","-X","utf8",str(folder/"files.py"),"check"],check=True)
        if agent.read_bytes()!=old:
            sys.exit("协作文件已变化")
        with agent.open("ab") as f:
            f.write(changed[len(old):])
    except BaseException:
        if agent.read_bytes()==changed:
            agent.write_bytes(old)
        for path in made:
            path.unlink()
        raise
    finally:
        lock.unlink()