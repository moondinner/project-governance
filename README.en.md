# project-governance

[Download skill · v2.2.0](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip)

[中文](README.md) · [MIT](LICENSE)

A Chinese-language Codex skill for repository-local project handoffs. Track tasks, decisions, evidence, and human reviews across sessions. Python 3.9+ standard library. Git is needed for the complete test suite, commit checks, and quarantine eligibility.

Copy the [skill directory](skills/project-governance/) into `$CODEX_HOME/skills/` (default `~/.codex/skills/`). Preserve any local modifications. In a new chat ask: “Use $project-governance to inspect this project read-only and report its current management setup.”

Try it from the source repository with a new demo directory.

```sh
mkdir demo
python -B -X utf8 skills/project-governance/scripts/probe.py demo
python -B -X utf8 skills/project-governance/scripts/init.py demo --dry-run
python -B -X utf8 skills/project-governance/scripts/init.py demo --goal "Verify export"
cd demo
python -B -X utf8 .project/manage.py resume
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/files.py check
```

Initialization adds an AGENTS.md entry and creates .project/. Use the [handoff example](README.md#一次交接) to claim work. Locks coordinate management commands within one checkout. Run application tests separately. Checkpoints contain project state and the Git revision only. Back up source and assets separately. See [security notes](SECURITY.md) and [contributing](CONTRIBUTING.md).
