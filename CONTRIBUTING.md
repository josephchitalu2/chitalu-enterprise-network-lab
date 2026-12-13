# Contributing

1. State the user requirement and acceptance criteria in an issue or PR.
2. Create a task branch from the latest main; do not commit directly to main.
3. Keep changes focused and include tests for new behaviour.
4. Use synthetic addresses and traffic labels. Do not commit credentials, customer networks or private packet captures.
5. Run:

```bash
python -m compileall -q network_lab tests
python -m unittest discover -s tests -v
git diff --check
```

6. Describe risks, limitations and rollback considerations in the PR.
