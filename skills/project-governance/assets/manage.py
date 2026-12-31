"""Repository-local project governance. Python 3.9+."""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parent
ROOT = HOME.parent
STATE = HOME / "state.json"
BOARD = HOME / "STATUS.md"
HISTORY = HOME / "history"
KINDS = "requirement milestone task delivery experiment review decision release".split()
STAGES = "planned active blocked paused pending verified accepted done rejected retired".split()


def read(path):
    if path.is_symlink():
        raise ValueError(f"拒绝符号链接 {path}")
    return path.read_text(encoding="utf-8-sig")


def render(data):
    if data.get("schema") not in (1,2) or not data.get("name"):
        raise ValueError("项目名或格式版本异常")
    items = data["items"]
    index = {}
    for row in items:
        key = row["id"]
        if not key.strip() or key in index or not row["title"].strip():
            raise ValueError(f"重复或空编号、标题 {key}")
        index[key] = row
        status = row["status"]
        if row["kind"] not in KINDS or status not in STAGES:
            raise ValueError(f"{key} 类型或状态无效")
        for field in ("goal", "criteria", "next", "recovery", "evidence", "feedback"):
            if not isinstance(row.get(field, ""), str):
                raise ValueError(f"{key} {field} 应为字符串")
        if status in ("verified", "accepted", "done", "rejected", "retired") and not row.get("evidence","").strip():
            raise ValueError(f"{key} 缺少证据")
        if status == "accepted" and not row.get("feedback","").strip():
            raise ValueError(f"{key} 缺少人工确认")
        if status in ("active","blocked","pending") and not row.get("next","").strip():
            raise ValueError(f"{key} 缺少下一步")
        if row["kind"] == "review" and status == "done":
            raise ValueError(f"{key} 人工验收请使用 accepted 或 rejected")
    for key,row in index.items():
        if not isinstance(row.get("links",[]), list) or any(x not in index or x == key for x in row.get("links",[])):
            raise ValueError(f"{key} 关联编号无效")
    validate(data)
    focus = data["focus"]
    if focus and (focus not in index or index[focus]["status"] not in ("active","blocked","pending")):
        raise ValueError("焦点须指向进行中、阻塞或待验证事项，或留空")
    lines = ["<!-- project-governance v1 | 自动生成 -->", "# "+data["name"],
             "", "目标 · "+data["goal"], "","当前基准 · "+data["baseline"], "",
             "当前焦点 · "+(focus+" "+index[focus]["title"] if focus else "未指定"),
             "", "下一步 · "+(index[focus]["next"][:160] if focus else "等待指定"), ""]
    for stage,label in zip(("active","blocked","pending","paused","planned"),("进行中","阻塞","待验证或验收","暂停","计划")):
        rows = [x["id"]+" "+x["title"] for x in items if x["status"] == stage]
        lines.append(f"- {label} ({len(rows)}) "+ " / ".join(rows[:3]))
    for row in [x for x in items if x["status"]=="active" and x.get("owner")][:5]:
        lines.append("- "+row["id"]+" · "+row["owner"]+" · "+", ".join(row["scope"])[:120])
    lines += ["", "最近交接 · "+data["handoff"][:200], "", "[状态源](state.json) · [维护说明](GUIDE.md)"]
    return "\n".join(lines)+"\n"


def git(*args):
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL,
                                       encoding="utf-8", errors="replace").strip()
    except (OSError, subprocess.CalledProcessError):
        return "不可用"


def revision():
    return hashlib.sha256(STATE.read_bytes()).hexdigest()


def validate(data):
    if not isinstance(data.get("profile",{}),dict):
        raise ValueError("profile 格式异常")
    if data["schema"]==1:
        return
    index = {r["id"]:r for r in data["items"]}
    scopes = []
    seen = set()
    def walk(key,path):
        if key in path or key not in index:
            raise ValueError("依赖循环或缺失 "+str(path+[key]))
        if key in seen:
            return
        seen.add(key)
        for dep in index[key].get("depends",[]):
            walk(dep,path+[key])
    for key,r in index.items():
        walk(key,[])
        if not isinstance(r.get("depends",[]),list):
            raise ValueError("depends 应为列表")
        if r["status"]=="active":
            for dep in r.get("depends",[]):
                if index[dep]["status"] not in ("done","accepted","verified"):
                    raise ValueError("前置未完成 "+dep)
            if r.get("owner"):
                if not isinstance(r.get("scope"),list) or not r["scope"]:
                    raise ValueError("认领需要 scope 路径列表")
                for p in r["scope"]:
                    if not p or "\\" in p or ".." in p.split("/") or ":" in p or p.startswith("/"):
                        raise ValueError("非法范围 "+p)
                    p = "/"+"/".join(x for x in p.casefold().split("/") if x not in ("","."))
                    p = p.rstrip("/")+"/"
                    for other,k in scopes:
                        if k!=key and (p.startswith(other) or other.startswith(p)):
                            raise ValueError("工作范围冲突 "+key+" / "+k)
                    scopes.append((p,key))
        if r.get("archived") and r["status"] not in ("accepted","done","retired","rejected"):
            raise ValueError("开放事项不可归档 "+key)


def update(data, args):
    if not args.term or not args.actor or args.rev!=revision():
        raise ValueError("需要变更 JSON、--actor 与最新 --rev")
    patch = json.loads(Path(args.term).read_bytes())
    if set(patch)-{"items","goal","focus","baseline","handoff","profile"}:
        raise ValueError("未知更新字段")
    rows = {x["id"]:x for x in data["items"]}
    now = datetime.now(timezone.utc).isoformat()
    changes=patch.pop("items",[])
    if len({x["id"] for x in changes})!=len(changes):
        raise ValueError("重复变更编号")
    for diff in changes:
        key=diff["id"]
        old=rows.get(key,{})
        if old.get("archived"):
            raise ValueError("归档变更请新建关联编号")
        if old.get("owner") and old["owner"]!=args.actor and old.get("status") in ("active","blocked","paused"):
            raise ValueError("事项已被认领 "+key)
        if old.get("status")=="paused" and diff.get("status","paused")!="paused" and not diff.get("resumeReason"):
            raise ValueError("需要明确恢复依据")
        row={**old,**diff,"updated":now,"by":args.actor}
        if row.get("status")=="active":
            row["owner"]=args.actor
        if row.get("status")=="blocked" and not row.get("blocker"):
            raise ValueError("缺少阻塞原因")
        if row.get("status") in ("done","accepted","rejected","retired"):
            row["archived"]=True
        rows[key]=row
    data.update(patch,items=list(rows.values()))
    render(data)
    if revision()!=args.rev:
        raise ValueError("状态已变化")
    stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    if HISTORY.is_symlink() or HISTORY.resolve()!=HISTORY:
        raise ValueError("检查点目录异常")
    HISTORY.mkdir(exist_ok=True)
    with (HISTORY/(stamp+".json")).open("x",encoding="utf8") as f:
        json.dump(dict(time=now,head=git("rev-parse","HEAD"),note="before apply "+args.actor,
                       state=json.loads(read(STATE))),f,ensure_ascii=False,indent=2)
    tmp=HOME/"state.json.tmp"
    with tmp.open("x",encoding="utf8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2)
    tmp.replace(STATE)
    print("已写状态",revision())


def report(data, full):
    stale=[]
    now=datetime.now(timezone.utc)
    for r in data["items"]:
        key=r["id"]
        if r["status"] in ("active","pending","blocked"):
            if not r.get("updated") or (now-datetime.fromisoformat(r["updated"])).days>=30:
                stale.append(key)
        if r.get("commit"):
            ref=r["commit"]
            if len(ref) not in (40,64) or any(x not in "0123456789abcdef" for x in ref) or git("cat-file","-t",ref)!="commit":
                raise ValueError("提交不可核实 "+key)
        for path,digest in r.get("files",{}).items():
            file=(ROOT/path).resolve()
            if Path(path).is_absolute() or not file.is_relative_to(ROOT) or not file.is_file():
                raise ValueError("证据文件异常 "+key)
            h=hashlib.sha256()
            with file.open("rb") as f:
                for block in iter(lambda:f.read(1048576),b""):
                    h.update(block)
            if h.hexdigest()!=digest:
                raise ValueError("文件指纹变化 "+key+" "+path)


    if stale:
        print("缺日期或已满30天",len(stale),"项",*(stale if full else stale[:3]),"" if full or len(stale)<=3 else "… --full")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=["resume","sync","health","checkpoint","search","apply","archive"])
    parser.add_argument("term", nargs="?")
    parser.add_argument("--actor")
    parser.add_argument("--rev")
    parser.add_argument("--full",action="store_true",help="展开详情")
    parser.add_argument("--limit",type=int,default=5)
    parser.add_argument("--offset",type=int,default=0)
    args = parser.parse_args()
    if args.limit<1 or args.offset<0:
        parser.error("limit >= 1, offset >= 0")
    if args.action in ("apply","sync","checkpoint"):
        lock=HOME/"write.lock"
        with lock.open("x") as f:
            f.write(args.actor or args.action)
        try:
            execute(args)
        finally:
            lock.unlink()
    else:
        execute(args)


def execute(args):
    if STATE.is_symlink():
        raise ValueError("状态源路径异常")
    source=STATE.read_bytes()
    raw=source.decode("utf-8-sig")
    data = json.loads(raw)
    board = render(data)
    if args.action=="apply":
        if (HOME/"STATUS.md.tmp").exists():
            raise ValueError("发现待核对的摘要临时文件")
        if BOARD.exists() or BOARD.is_symlink():
            previous=read(BOARD)
            checksum=hashlib.sha256(previous.rpartition("<!-- ")[0].encode()).hexdigest()
            if not previous.startswith("<!-- project-governance v1") or not previous.endswith("<!-- "+checksum+" -->\n"):
                raise ValueError("摘要存在手工改动")
        if args.rev!=hashlib.sha256(source).hexdigest():
            raise ValueError("版本冲突，请重新 resume")
        update(data,args)
        board=render(data)
    if args.action in ("archive","search"):
        archive=args.action=="archive"
        if not archive and not args.term:
            raise ValueError("需要关键词")
        term=(args.term or "").casefold()
        rows=[x for x in data["items"] if (not archive or x.get("archived")) and
              term in json.dumps(x,ensure_ascii=False).casefold()]
        if not args.full:
            rows.sort(key=lambda x:x["id"].casefold()!=term)
        end=len(rows) if args.full else args.offset+args.limit
        for item in rows[args.offset:end]:
            if args.full:
                print(json.dumps(item,ensure_ascii=False))
            else:
                print(item["id"],item["status"],item["title"][:65])
        if len(rows)>end:
            print("共",len(rows),"项，继续 --offset",end)
        if not rows:
            print("无匹配")
        return
    if args.action == "checkpoint":
        if not args.term:
            raise ValueError("需要检查点说明")
        if HISTORY.is_symlink() or HISTORY.resolve().parent != HOME:
            raise ValueError("检查点目录异常")
        HISTORY.mkdir(exist_ok=True)
        now = datetime.now(timezone.utc)
        path = HISTORY / (now.strftime("%Y%m%dT%H%M%S%fZ")+".json")
        with path.open("x",encoding="utf-8") as out:
            json.dump(dict(time=now.isoformat(),note=args.term,head=git("rev-parse","HEAD"),state=data),
                      out,ensure_ascii=False,indent=2)
        print(path)
        return
    if args.action == "resume":
        print("rev",hashlib.sha256(source).hexdigest())
        if not args.full:
            from collections import Counter
            counts=Counter(x["status"] for x in data["items"])
            print(data["name"][:50],"基准",data["baseline"][:80],dict(counts))
            for x in data["items"]:
                if x["id"]==data["focus"]:
                    print(x["id"],x["title"][:60],x["next"][:120])
            print("交接",data["handoff"][:120])
            print("HEAD",git("rev-parse","--short","HEAD"),"工作区", "有变动或不可用" if git("status","--short") else "干净")
            print("最近检查点",max((p.name for p in HISTORY.glob("*.json")),default="无"))
            return
        print("profile",json.dumps(data.get("profile",{}),ensure_ascii=False))
        print(board, "HEAD",git("rev-parse","HEAD"),"\n",git("status","--short","-uno")[:1200])
        print("最近检查点",max((p.name for p in HISTORY.glob("*.json")),default="无"))
        return
    old = read(BOARD) if BOARD.exists() or BOARD.is_symlink() else ""
    digest = lambda s: hashlib.sha256(s.encode()).hexdigest()
    output = board+"<!-- "+digest(board)+" -->\n"
    if old != output:
        if args.action == "health":
            raise ValueError("摘要缺失或过期，请运行 sync")
        if BOARD.exists() and (not old.startswith("<!-- project-governance v1") or
                               not old.endswith("<!-- "+digest(old.rpartition("<!-- ")[0])+" -->\n")):
            raise ValueError("摘要有手工改动，请先保留并核对")
        tmp = HOME / "STATUS.md.tmp"
        with tmp.open("x",encoding="utf-8",newline="\n") as out:
            out.write(output)
        tmp.replace(BOARD)
    if args.action == "health":
        report(data,args.full)
        for path in (HOME/"GUIDE.md", ROOT/"AGENTS.md"):
            if ".project/manage.py" not in read(path):
                raise ValueError(f"缺失接手入口 {path}")
    print("管理数据与摘要一致，记录数",len(data["items"]))


if __name__ == "__main__":
    try:
        main()
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as exc:
        sys.exit(f"检查失败 {exc}")