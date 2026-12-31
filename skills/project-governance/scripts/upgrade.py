"""Upgrade known v1 installations in place with a recovery copy."""
import argparse, hashlib, json, subprocess, sys, tempfile
from pathlib import Path

p=argparse.ArgumentParser()
p.add_argument("root",type=Path)
p.add_argument("--apply",action="store_true")
a=p.parse_args()
root=a.root.resolve(strict=True)
folder=root/".project"
assets=Path(__file__).resolve().parents[1]/"assets"
names=["state.json","manage.py","GUIDE.md","STATUS.md"]
backup=folder/"backup-v1"
if folder.resolve()!=folder or (root/"planning/current.json").exists() or any((folder/x).resolve()!=folder/x for x in names):
    sys.exit("目录或状态源冲突")
old={x:(folder/x).read_bytes() for x in names}
state=json.loads(old["state.json"])
if state.get("schema")==2:
    print("已是 v2")
    sys.exit(0)
if state.get("schema")!=1 or backup.exists() or hashlib.sha256(old["manage.py"].replace(b"\r\n",b"\n")).hexdigest()!="2a56c34be9e1c8b54ce61f24750592fd1e45befa4c04228773efed789a5d7a11":
    sys.exit("非原版 v1 或已有备份，需人工合并")
from probe import inspect
state.update(schema=2,profile=inspect(root))
new=dict(old)
new["manage.py"]=(assets/"manage.py").read_bytes()
guide=(assets/"GUIDE.md").read_text(encoding="utf8")
new["GUIDE.md"]=old["GUIDE.md"]+("\n\n## V2"+guide.split("## V2",1)[1]).encode()
new["state.json"]=json.dumps(state,ensure_ascii=False,indent=2).encode()
with tempfile.TemporaryDirectory() as d:
    stage=Path(d)/".project"
    stage.mkdir()
    for name,b in new.items():
        (stage/name).write_bytes(b)
    subprocess.run([sys.executable,"-B","-X","utf8",str(stage/"manage.py"),"sync"],check=True)
    new["STATUS.md"]=(stage/"STATUS.md").read_bytes()
print("升级预检通过，备份位置",backup)
if a.apply:
    lock=folder/"write.lock"
    with lock.open("x") as f:
        f.write("upgrade")
    try:
        if any((folder/x).read_bytes()!=old[x] for x in names):
            sys.exit("源数据变化")
        backup.mkdir()
        for name,b in old.items():
            (backup/name).write_bytes(b)
        try:
            for name in names:
                (folder/name).write_bytes(new[name])
            subprocess.run([sys.executable,"-B","-X","utf8",str(folder/"manage.py"),"health"],check=True)
        except BaseException:
            for name in names:
                (folder/name).write_bytes(old[name])
            raise
    finally:
        lock.unlink()