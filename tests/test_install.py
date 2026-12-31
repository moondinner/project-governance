"""Test the public quick start in disposable directories."""
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

skill = Path(__file__).resolve().parents[1] / "skills/project-governance"
scripts = skill / "scripts"


def run(*args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", *args], check=True)


with TemporaryDirectory() as tmp:
    root = Path(tmp) / "demo 示例"
    root.mkdir()
    run(scripts / "probe.py", root)
    run(scripts / "init.py", root, "--dry-run")
    assert not list(root.iterdir())
    run(scripts / "init.py", root, "--goal", "Test handoff")
    project = root / ".project"
    state = project / "state.json"
    assert json.loads(state.read_bytes())["goal"] == "Test handoff"
    before = state.read_bytes()
    run(scripts / "upgrade.py", root)
    run(scripts / "install_files.py", root)
    run(project / "manage.py", "resume")
    run(project / "manage.py", "health")
    run(project / "files.py", "check")
    assert state.read_bytes() == before
    assert not (project / "backup-v1").exists()
    assert not json.loads((project / "files.json").read_bytes())["records"]
    print("Quick start PASS")
