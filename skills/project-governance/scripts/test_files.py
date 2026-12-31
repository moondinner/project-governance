import tempfile, subprocess, sys, hashlib, json
from pathlib import Path
scripts=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)/"测试 project"
    p.mkdir()
    def run(*args,fail=False):
        r=subprocess.run([sys.executable,"-B","-X","utf8",*args],capture_output=True)
        assert bool(r.returncode)==fail,(args,r.stdout,r.stderr)
        return r.stdout.decode()
    run(scripts/"init.py",p)
    run(scripts/"install_files.py",p,"--apply")
    f=p/".project/files.py"
    subprocess.run(["git","init","-q",str(p)],check=True)
    for d in ["cache","assets","src"]:
        (p/d).mkdir()
    src=p/"cache/a"
    src.write_bytes(b"abcd")
    (p/"assets/original").write_bytes(b"abcd")
    (p/"src/a.tmp").write_bytes(b"abc")
    assert "重复组 1" in run(f,"scan","--duplicates")
    flags=["--source","test","--purpose","case","--life","disposable"]
    run(f,"register","../test",*flags,fail=True)
    run(f,"register","cache/a",*flags)
    run(f,"register","assets/original",*flags)
    confirm=["--confirm",hashlib.sha256(b"abcd").hexdigest()]
    run(f,"quarantine","assets/original",*confirm,fail=True)
    run(f,"quarantine","cache/a","--confirm","bad",fail=True)
    assert "可隔离 1" in run(f,"preview")
    run(f,"quarantine","cache/a",*confirm)
    assert not src.exists()
    run(f,"check")
    src.write_bytes(b"occupied")
    run(f,"restore","cache/a",*confirm,fail=True)
    assert src.read_bytes()==b"occupied"
    src.unlink()
    run(f,"restore","cache/a",*confirm)
    assert src.read_bytes()==b"abcd"
    src.write_bytes(b"changed")
    run(f,"check",fail=True)
    run(f,"update","cache/a","--reason","case","--life","disposable",*confirm)
    subprocess.run(["git","-C",str(p),"add","cache/a"],check=True)
    assert "可隔离 0" in run(f,"preview")
    run(f,"check")
    run(f,"register","cache/a","--root",p,*flags,fail=True)
    print("file tests PASS")