"""Project Governance 2.2. External scans are read-only."""
import argparse, hashlib, json, os, stat, sys, time
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
from contextlib import contextmanager
import subprocess

HOME=Path(__file__).resolve().parent
DB=HOME/"files.json"
SKIP={".git",".project",".svn",".hg","node_modules",".venv","venv"}
LIFE=("active","superseded","archived","disposable","quarantined")


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def plain(p):
    st=p.lstat()
    return not (stat.S_ISLNK(st.st_mode) or getattr(st,"st_file_attributes",0)&1024)


def safe(name, internal=False):
    parts=name.split("/")
    require(name and "\\" not in name and ":" not in name and
            all(x not in ("",".","..") and x.rstrip(" .")==x and not PurePosixPath(x).is_absolute()
                for x in parts),"非法路径 "+name)
    require(internal or not any(x.casefold() in SKIP for x in parts),"保留目录")
    p=ROOT
    for part in parts:
        p=p/part
        if os.path.lexists(p):
            require(plain(p),"链接或重解析点 "+name)
    require(p.resolve().is_relative_to(ROOT),"路径越界")
    return p


def level(name):
    first=name.split("/")[0].casefold()
    return rules.get(first,"L0")


def digest(p):
    before=p.stat()
    require(stat.S_ISREG(before.st_mode) and plain(p),"仅普通文件")
    h=hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):
            h.update(chunk)
    after=p.stat()
    require((before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns),"扫描时文件变化")
    return h.hexdigest()


def scan(a):
    count=Counter()
    sizes=Counter()
    tops=Counter()
    groups=defaultdict(list)
    skipped=errors=large=0
    biggest=[]
    unlisted=misplaced=0
    samples=[]
    stack=[ROOT]
    while stack:
        folder=stack.pop()
        try:
            with os.scandir(folder) as entries:
                for e in entries:
                    try:
                        if e.name.casefold() in SKIP or e.is_symlink():
                            skipped+=1
                            continue
                        st=e.stat(follow_symlinks=False)
                        if getattr(st,"st_file_attributes",0)&1024:
                            skipped+=1
                            continue
                        if stat.S_ISDIR(st.st_mode):
                            if (Path(e.path)/".git").exists():
                                skipped+=1
                            else:
                                stack.append(Path(e.path))
                        elif stat.S_ISREG(st.st_mode):
                            name=Path(e.path).relative_to(ROOT).as_posix()
                            key=level(name)
                            if a.root is None and name not in records and name.split("/")[0] in db.get("watch",[]):
                                unlisted+=1
                                if len(samples)<a.limit:
                                    samples.append(name)
                            if key=="L1" and Path(name).suffix.lower() in (".tmp",".pyc",".bak",".log"):
                                misplaced+=1
                                if len(samples)<a.limit:
                                    samples.append(name)
                            n=st.st_size
                            count[key]+=1
                            sizes[key]+=n
                            tops[name.split("/")[0]]+=n
                            if n>=a.large*1048576:
                                large+=1
                            if a.full:
                                biggest=sorted(biggest+[(n,name)],reverse=True)[:a.limit]
                            if a.duplicates and 0<n<=a.max_mib*1048576:
                                groups[n].append(name)
                    except OSError:
                        errors+=1
        except OSError:
            errors+=1
    print("文件",sum(count.values()),"MiB",round(sum(sizes.values())/1048576,2),"大文件",large,"跳过入口",skipped,"读取错误",errors)
    print("数量/MiB"," ".join(f"{k}={count[k]}/{sizes[k]/1048576:.1f}" for k in sorted(count)))
    print("疑似错放",misplaced,"监控目录未登记",unlisted if a.root is None else "不适用")
    if a.full:
        print("示例",samples)
        print("根项 MiB",[(k,round(v/1048576,2)) for k,v in tops.most_common(a.limit)])
        print("最大文件 bytes",biggest)
    if a.duplicates:
        hits=extra=used=omitted=0
        for size,rows in sorted(groups.items(),reverse=True):
            if len(rows)<2:
                continue
            if used+size*len(rows)>a.budget*1048576:
                omitted+=len(rows)
                continue
            used+=size*len(rows)
            same=defaultdict(list)
            for name in rows:
                same[digest(safe(name))].append(name)
            for dup in same.values():
                if len(dup)>1:
                    hits+=1
                    extra+=size*(len(dup)-1)
                    if a.full and hits<=a.limit:
                        print("相同内容",dup[:a.limit])
        print("重复组",hits,"重复逻辑字节",extra,"哈希预算跳过文件",omitted,"单文件上限 MiB",a.max_mib)
    return int(bool(errors))


@contextmanager
def locked():
    lock=HOME/"write.lock"
    with lock.open("x") as f:
        f.write("files")
    try:
        yield
    finally:
        lock.unlink()


def save():
    tmp=HOME/"files.json.tmp"
    with tmp.open("x",encoding="utf8") as f:
        json.dump(db,f,ensure_ascii=False,indent=2)
        f.write("\n")
    tmp.replace(DB)


def check(a):
    state=json.loads(safe(".project/state.json",True).read_bytes())
    ids={x["id"] for x in state["items"]}
    issues=[]
    for name,r in records.items():
        try:
            require(r["life"] in LIFE,"生命周期异常")
            require(not r["task"] or r["task"] in ids,"任务失效")
            require(r["level"]==level(name),"分类变化")
            p=safe(name)
            if r["life"]=="quarantined":
                require(not p.exists(),"原路径被占用")
                p=safe(".project/quarantine/"+r["slot"],True)
            require(p.is_file(),"文件缺失")
            if r["source"].startswith("file:"):
                require(safe(r["source"][5:]).is_file(),"来源文件缺失")
            require(digest(p)==r["sha256"],"指纹变化")
        except (ValueError,OSError) as exc:
            issues.append((name,str(exc)))
    print("登记",len(records),"异常",len(issues))
    for item in issues[:a.limit]:
        print(*item)
    return int(bool(issues))


def eligible(name,r):
    if not (r["life"]=="disposable" and level(name)==r["level"] and
            (name.startswith("cache/") and r["level"]=="L3" or name.startswith("temp/") and r["level"]=="L4")):
        return False
    p=safe(name)
    if not p.is_file() or p.stat().st_nlink!=1 or any((x/".git").exists() for x in p.parents if x!=ROOT and x.is_relative_to(ROOT)):
        return False
    if not (ROOT/".git").exists():
        return False
    result=subprocess.run(["git","-C",str(ROOT),"ls-files","--error-unmatch","--",":(icase,literal)"+name],
                          stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return result.returncode==1 and digest(p)==r["sha256"]


def move(src,dst):
    require(not os.path.lexists(dst),"目标已存在")
    if os.name=="nt":
        os.rename(src,dst)
    else:
        os.link(src,dst)
        src.unlink()


def change(a):
    name=a.path
    require(name,"需要项目相对路径")
    p=safe(name)
    r=records.get(name)
    now=datetime.now(timezone.utc).isoformat()
    if a.action=="register":
        require(not (a.source.startswith("file:") and not safe(a.source[5:]).is_file()),"来源文件缺失")
        require(p.is_file() and a.purpose and a.source,"需普通文件、--purpose 和 --source")
        require(not r and all(not p.samefile(safe(k)) for k in records if safe(k).exists()),"重复登记")
        if a.task:
            require(any(x["id"]==a.task for x in json.loads(safe(".project/state.json",True).read_bytes())["items"]),"未知任务")
        records[name]=dict(purpose=a.purpose,source=a.source,task=a.task,module=a.module,version=a.version,
                           level=level(name),life=a.life,sha256=digest(p),updated=now,history=[])
        save()
    elif a.action=="update":
        require(r and r["life"]!="quarantined" and a.reason and a.confirm==r["sha256"],"需登记、--reason 和 --confirm 旧指纹")
        r["history"].append({k:v for k,v in r.items() if k!="history"})
        r.update(sha256=digest(p),life=a.life,version=a.version or r["version"],reason=a.reason,updated=now,level=level(name))
        save()
    else:
        require(r and a.confirm==r["sha256"],"需 --confirm 完整指纹")
        if a.action=="quarantine":
            require(eligible(name,r),"不符合隔离条件")
            slot=str(time.time_ns())
            dst=safe(".project/quarantine/"+slot,True)
            dst.parent.mkdir(exist_ok=True)
            src=p
            r.update(slot=slot,life="quarantined")
        else:
            require(name.startswith(("cache/","temp/")) and r["life"]=="quarantined" and r["slot"].isdigit(),"无隔离记录")
            src=safe(".project/quarantine/"+r["slot"],True)
            require(digest(src)==r["sha256"] and p.parent.is_dir(),"隔离文件异常或原目录缺失")
            dst=p
            r.update(life="active")
            del r["slot"]
        r["updated"]=now
        move(src,dst)
        try:
            save()
        except BaseException:
            move(dst,src)
            raise
    print(a.action,name,records[name]["level"],records[name]["sha256"])


def main():
    global ROOT,db,records,rules
    parser=argparse.ArgumentParser()
    parser.add_argument("action",choices=["scan","register","update","check","show","preview","quarantine","restore"])
    parser.add_argument("path",nargs="?")
    parser.add_argument("--root",type=Path)
    for flag in ("task","module","version","purpose","source","reason","confirm"):
        parser.add_argument("--"+flag,default="")
    parser.add_argument("--life",choices=LIFE[:-1],default="active")
    for flag,n in [("large",100),("limit",5),("max-mib",8),("budget",64)]:
        parser.add_argument("--"+flag,type=int,default=n)
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--duplicates",action="store_true")
    a=parser.parse_args()
    require(min(a.limit,a.large,a.max_mib,a.budget)>0,"参数须为正数")
    require(a.action=="scan" or (HOME.name==".project" and not a.root),"外部仅允许 scan")
    ROOT=(a.root or HOME.parent).resolve(strict=True)
    require(ROOT.is_dir() and plain(DB),"目录或规则文件异常")
    def execute():
        global db,records,rules
        db=json.loads(DB.read_bytes())
        records=db["records"]
        rules={}
        for k,paths in db["roots"].items():
            require(k in ("L0","L1","L2","L3","L4"),"未知等级")
            for x in paths:
                require(x.casefold() not in rules,"重复规则")
                rules[x.casefold()]=k
        if a.action=="scan":
            return scan(a)
        if a.action=="check":
            return check(a)
        if a.action=="show":
            print(json.dumps(records[a.path],ensure_ascii=False))
        elif a.action=="preview":
            hits=[(k,r["sha256"]) for k,r in records.items() if eligible(k,r)]
            print("可隔离",len(hits),hits[:a.limit])
        else:
            change(a)
    if a.action in ("register","update","quarantine","restore"):
        with locked():
            return execute()
    return execute()


if __name__=="__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        sys.exit("文件检查失败 "+str(exc))
