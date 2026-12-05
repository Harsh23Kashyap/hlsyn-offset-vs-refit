# validate

- validate_eval.py <run-name> [<out.json>]: recounts designs from the tarball and rechecks every summary value, the sign test and the verdict, then runs 7 planted corruptions. Standard library only, imports nothing from src/ or scripts/. Writes its output with exclusive create, so pass a new path.
- compare_rerun.py <main> <rerun>: compares the two runs field by field and by file hash; prints JSON, writes nothing.
