# Security and privacy

Use trusted repositories. Inspect project-local scripts before running them. Actor labels and revision checks coordinate writes within one checkout and provide no user authentication. Isolate untrusted code separately.

Review state, file manifests, checkpoints, backups and command output before sharing them. They can contain sensitive paths, private decisions or project data. Never put secrets in records. Checkpoint files do not back up the working tree.

Run scans read-only first. Only quarantine explicitly approved disposable files. Back up important data separately. Report security issues privately to the maintainer through the hosting service if available. Do not post private files or secrets in public issues.
