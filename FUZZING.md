# Fuzzing

The Atheris harness exercises SQLite identifier quoting and null/duplicate count invariants against independent Python counts. It operates on synthetic byte inputs and an in-memory database; no external data.

On Linux with Python 3.12: install requirements-fuzz.lock.txt using pip --require-hashes, then run:

```sh
python fuzz/fuzz_sqlite.py -runs=10000 -max_len=256 -seed=17
```

GitHub Actions runs the bounded campaign on changes and weekly. Crashes are failures, not suppressed. This one harness does not establish general security or complete fuzz coverage.
