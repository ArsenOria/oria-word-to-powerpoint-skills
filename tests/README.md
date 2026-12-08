# Checks

Run the offline checks from the repository root with Python 3.9 or newer.

```sh
python3 -B -m unittest discover -s tests
python3 -B .github/scripts/validate_repo.py
```

The unit suite covers exact output, source positions and references, and invalid input. The validator runs four exact-output evals. The triggers list three requests for each skill and three requests outside its scope.

- [Word source inventory run](word-source-inventory/runs.md)
- [Word slide outline run](word-slide-outline/runs.md)
