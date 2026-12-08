# Runs

| Date | Client | Result |
| --- | --- | --- |
| 2026-12-08 | Claude Code 2.1.316, plugin loaded with `--plugin-dir` | Pass. Claude activated `oria-word-to-powerpoint:word-source-inventory` and ran its bundled Python script against the synthetic Word document. The answer matches [the expected inventory](expected.md) except for the final newline. [Raw answer](../../examples/real-run-word-source-inventory.md) |
