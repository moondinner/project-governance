# Contributing

Run from the repository root with Python and Git installed. Keep assertions enabled. Tests use temporary projects.

```sh
python -B -X utf8 skills/project-governance/scripts/smoke.py
python -B -X utf8 skills/project-governance/scripts/test_files.py
python -B -X utf8 tests/test_install.py
```

Use synthetic fixtures. Include the OS, Python version, reproduction steps and expected behavior in bug reports. For changes affecting existing projects, document compatibility, rollback and conflict handling. Preserve existing user files. Keep the runtime dependency-free. Contributions are under the [MIT license](LICENSE).
