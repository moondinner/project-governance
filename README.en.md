# project-governance

[中文](README.md) · [Download the v2.2.0 skill](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip) · [MIT license](LICENSE)

**Pick up a project in a new Codex chat without reconstructing its history.** This Chinese-language skill keeps tasks, decisions, verification evidence, and next steps in the repository so another developer or AI agent can continue the work.

Suppose the export feature passed its automated tests yesterday, but nobody has reviewed the exported file yet. In a new chat, ask:

> Which tests passed? What still needs my approval? Who is working on the export module?

If the previous session recorded the handoff, Codex can find the test evidence, pending review, and claimed paths even when the original chat is unavailable.

## Install and get started

The scripts use the Python 3.9+ standard library and need no database service. Git is required for the full test suite, commit verification, and file quarantine checks.

1. Unzip the [skill package](https://github.com/moondinner/project-governance/releases/download/v2.2.0/project-governance-2.2.0.zip). Copy the `project-governance` folder containing `SKILL.md` into `$CODEX_HOME/skills/`, which defaults to `~/.codex/skills/`. If installing from source, copy only the [skill directory](skills/project-governance/). Compare existing files first to preserve local changes.
2. Start a new Codex chat in the target project and request a read-only inspection.

   > Use $project-governance to identify existing project management files, suggest a management scale, and list candidate test commands. Do not write any files yet.

3. Once you have reviewed the findings, ask Codex to initialize the project.

   > Use $project-governance to initialize this project. Preserve the existing AGENTS.md content and verify that another session can pick up the work.

The probe looks for languages and frameworks, components, Git, and existing project management files. Verify candidate commands before relying on them. Keep any existing authoritative state source. For conflicts or upgrades, see the [setup guide in Chinese](skills/project-governance/scripts/setup.md).

## How handoffs work

Management, development, and research sessions share `.project/state.json` in one checkout. Each session starts with a summary, looks up relevant records by ID, and leaves evidence and a next step for whoever continues.

| Question | Example request for Codex | Operation |
| --- | --- | --- |
| Where did we stop? | List blocked and paused tasks. | `resume` |
| Why did we choose this approach? | Find the export format decision and what replaced the earlier proposal. | `search` |
| Can I work on this module? | Check for overlapping claims and claim the export module. | `apply` |
| What needs review? | Find technically verified features awaiting user feedback. | Inspect task evidence and review records |
| Which deliverables changed? | Check registered files against their recorded fingerprints. | `files.py check` |
| What uses disk space? | Scan for large and duplicate files without moving anything. | `files.py scan --duplicates` |

### Tasks, decisions, and acceptance

Track requirements, milestones, tasks, decisions, experiments, deliveries, reviews, and releases by ID. Connect related records with `links` and declare dependencies with `depends`. For experiments, capture inputs, parameters, reproduction steps, and counterexamples. For decisions, record their scope and why a newer choice supersedes them.

- Use `verified` for technical checks. Record the commands, results, and gaps in `evidence`.
- Use `accepted` only after explicit human confirmation. Record it in `feedback`. Run application tests separately from the management health check.
- Use `paused` to put work on hold. Resuming it through `apply` requires a recorded reason.

### Working across chats

Use a stable `actor` for each contributor and declare the paths they plan to edit in `scope`. If one session claims `src/export`, another session trying to claim `src/export/pdf` gets a conflict. Even contributors working on separate directories need the latest state revision, `rev`.

The write lock coordinates management commands in one checkout. It cannot lock source files, synchronize chats, merge Git conflicts, or coordinate separate clones. Checkpoints contain management state and Git HEAD only. Back up uncommitted source files, assets, and large artifacts separately.

## Choosing a management scale

| Suggested scale | Typical use | What to track |
| --- | --- | --- |
| Light | Small tools and early prototypes | Current goal, tasks, and next step |
| Standard | Long-running software projects and research | Requirements, decisions, reproducible evidence, and acceptance |
| Multi | Multiple components, teams, or AI agents | Component dependencies, ownership, and separate work scopes |

These scales guide how much detail to keep. Validation depends on the fields present in each record. Game, 3D, video, and documentation projects can also track originals, working versions, and final deliverables.

## Files and assets

Version 2.2 tracks provenance and versions, checks SHA-256 fingerprints, and scans for duplicates within a configurable budget. File levels are conventions and do not change operating system permissions.

| Level | Default use | Handling |
| --- | --- | --- |
| L0 | Originals and unclassified files | Protect originals from automatic replacement |
| L1 | Source, documentation, and deliverables | Track versions and register important files |
| L2 | Experimental data and build output | Separate by experiment or version |
| L3 | Caches | Preview candidates before considering quarantine |
| L4 | Temporary files | Check eligibility and obtain approval |

Scans do not delete files. Quarantine requires explicit approval and is limited to eligible files registered as `disposable` under the Git repository’s top-level `cache/` or `temp/` directory. Quarantine is reversible and does not free disk space. See the [file management guide in Chinese](skills/project-governance/assets/FILES.md).

## Try it in a disposable project

Start at the root of this source repository with no existing `demo` directory. On Windows you can replace `python` with `py -3`.

```sh
mkdir demo
python -B -X utf8 skills/project-governance/scripts/probe.py demo
python -B -X utf8 skills/project-governance/scripts/init.py demo --dry-run
python -B -X utf8 skills/project-governance/scripts/init.py demo --goal "Verify file export"
cd demo
python -B -X utf8 .project/manage.py resume
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/files.py check
```

The health check should report zero records for the new project. Initialization creates the following layout.

```text
demo/
├── AGENTS.md           # Handoff instructions for Codex
└── .project/
    ├── state.json      # Authoritative task and decision records
    ├── STATUS.md       # Generated progress summary
    ├── GUIDE.md        # Collaboration and maintenance guide
    ├── manage.py       # State management commands
    ├── files.json      # File registry
    ├── FILES.md        # File handling rules
    ├── files.py        # File checks and scans
    └── history/        # Created on the first checkpoint or apply
```

### Claim your first task

Stay in `demo`. Save this JSON as a UTF-8 file named `patch.json` in the **parent** directory of `demo`.

```json
{
  "items": [{
    "id": "T-001",
    "kind": "task",
    "title": "Verify file export",
    "status": "active",
    "scope": ["src/export"],
    "next": "Add a fixture and check the exported file"
  }],
  "focus": "T-001"
}
```

Replace `REV` with the revision printed by `resume` above.

```sh
python -B -X utf8 .project/manage.py checkpoint "Before first claim"
python -B -X utf8 .project/manage.py apply ../patch.json --actor dev-a --rev REV
python -B -X utf8 .project/manage.py health
python -B -X utf8 .project/manage.py search T-001 --full
```

The last command should show `dev-a` as the owner and `src/export` as the scope. `apply` refreshes the summary automatically. Run `sync` after manual state edits. On a revision conflict, reload the state, review the other changes, and merge your own edits.

Before sharing a project, review state, snapshots, file records, and paths for private information. Installing the skill does not commit or upload your project.

[Collaboration guide in Chinese](skills/project-governance/assets/GUIDE.md) · [Contributing and tests](CONTRIBUTING.md) · [Security and privacy](SECURITY.md) · [Changelog](CHANGELOG.md)
