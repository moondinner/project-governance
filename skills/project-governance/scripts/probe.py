"""Read-only project discovery. Never import or run target code."""
import json
import subprocess
from collections import Counter
from pathlib import Path

MARKERS = {
    "Python": ("pyproject.toml","requirements.txt","setup.py","Pipfile","scripts/*.py","src/*.py","*.py"),
    "Node": ("package.json",), "Rust": ("Cargo.toml",), "Go": ("go.mod",),
    "JVM": ("pom.xml","build.gradle*"), ".NET": ("*.sln","*.csproj"),
    "C/C++": ("CMakeLists.txt","Makefile"), "Ruby": ("Gemfile",), "PHP": ("composer.json",),
    "Game": ("project.godot","ProjectSettings/ProjectVersion.txt","*.uproject"),
    "Research": ("*.ipynb","experiments","notebooks"), "Content": ("docs","*.md","*.tex")}
SKIP = {".git",".project","node_modules","target","build","dist","vendor","venv","cache","output","runtime"}


def local(root,path):
    p = (root/path).resolve()
    if not p.is_relative_to(root):
        raise ValueError("路径越界 "+str(path))
    return p


def load(root,path):
    return json.loads(local(root,path).read_bytes())


def inspect(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("需要目录")
    stacks, tests, modules, repos = {}, [], ["core"], []
    for stack,patterns in MARKERS.items():
        for pattern in patterns:
            if any(True for _ in root.glob(pattern)):
                stacks[stack] = pattern
                break
    for p in root.iterdir():
        if p.name in SKIP or p.name.startswith(".") or p.is_symlink() or not p.is_dir() or p.resolve().parent != root:
            continue
        if (p/".git").exists():
            repos.append(p.name)
        if p.name in ("apps","packages","services","tools"):
            for child in p.iterdir():
                if child.resolve().parent != p or not child.is_dir():
                    continue
                for marker,stack in [("package.json","Node"),("pyproject.toml","Python"),("Cargo.toml","Rust"),("go.mod","Go")]:
                    if (child/marker).is_file():
                        stacks.setdefault(stack, str(child.relative_to(root)/marker))
                        repos.append(child.relative_to(root).as_posix())
                        break
    if "Node" in stacks and (root/"package.json").exists():
        pkg = load(root,"package.json")
        runner = next((x for x,f in [("pnpm","pnpm-lock.yaml"),("yarn","yarn.lock"),("bun","bun.lock")] if (root/f).exists()),"npm")
        tests += [runner+" run "+k for k in ("test","lint","build","check","typecheck") if k in pkg.get("scripts",{})]
    if (root/"pytest.ini").exists() or ((root/"tests").exists() and "Python" in stacks):
        tests.append("python -m pytest")
    for marker,cmd in [("Cargo.toml","cargo test"),("go.mod","go test ./..."),("pom.xml","mvn test"),("gradlew","./gradlew test")]:
        if (root/marker).exists():
            tests.append(cmd)
    git = False
    try:
        head = subprocess.check_output(["git","-C",str(root),"rev-parse","--show-toplevel"],stderr=subprocess.DEVNULL).decode().strip()
        git = Path(head).resolve() == root
    except (OSError,ValueError,subprocess.CalledProcessError):
        git = False
    if git:
        modules.append("git")
    if tests or (root/"tests").exists():
        modules.append("quality")
    if "Research" in stacks:
        modules.append("experiments")
    if any((root/x).exists() for x in ("assets","resources","Assets","media")) or "Game" in stacks:
        modules.append("assets")
    if (root/"CHANGELOG.md").exists() or "Node" in stacks or "Rust" in stacks:
        modules.append("release")
    if repos:
        modules.append("coordination")
    mode = "native" if (root/".project/state.json").exists() else "new"
    if (root/"planning/current.json").exists():
        mode = "external" if mode=="new" else "conflict"
    elif mode=="new" and any((root/p).exists() for p in ["planning","ROADMAP.md","docs/ROADMAP.md",".project","TASKS.md"]):
        mode = "review"
    return dict(mode=mode,scale="multi" if repos else "standard" if tests or len(stacks)>1 else "light",
                stacks=stacks,modules=modules,commands=tests,components=sorted(set(repos)))


def audit(root):
    current = load(root,"planning/current.json")
    sources = current.get("sources",{})
    if not isinstance(sources,dict) or not {"plan","task"} <= sources.keys():
        return {"adapter":"unrecognized","action":"沿用原项目规则，需人工核对"}
    data = {k:load(root,v) for k,v in sources.items()}
    plan = data["plan"]
    tasks = plan["tasks"]
    rows = plan.get("milestones",[])+tasks
    ids = Counter(x["id"] for x in rows)
    issues = ["duplicate "+k for k,n in ids.items() if n>1]
    edges = {}
    for x in rows:
        key = x["id"]
        edges[key] = x.get("depends",[])
        if x.get("status")=="已完成" and not x.get("evidence"):
            issues.append("no evidence "+key)
        if x.get("evidence") and not local(root,x["evidence"].split("#")[0]).exists():
            issues.append("missing evidence "+key)
    seen = set()
    def visit(key,path):
        if key in path or key not in ids:
            issues.append("dependency "+" -> ".join(path+[key]))
        elif key not in seen:
            seen.add(key)
            for dep in edges[key]:
                visit(dep,path+[key])
    for key in edges:
        visit(key,[])
    if current.get("last")!=data["task"].get("id"):
        issues.append("handoff mismatch")
    return dict(phase=current.get("phase"),last=current.get("last"),tasks=len(tasks),
                milestones=len(rows)-len(tasks),statuses=dict(Counter(x["status"] for x in tasks)),
                paused=len(current.get("paused",[])),issues=issues)


if __name__=="__main__":
    import sys
    for arg in sys.argv[1:] or ["."]:
        root = Path(arg).resolve()
        result = inspect(root)
        if result["mode"]=="external":
            result["audit"]=audit(root)
        print(json.dumps({root.name:result},ensure_ascii=False,indent=2))