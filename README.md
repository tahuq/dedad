# dedad

Use dedad when you want tag order on Git repositories to fail loudly in CI instead of quietly in production.

Tag order checks for Git repositories (python, single file, no dependencies)

## Documentation

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)

## Quick start

```sh
python -m dedad sample.git
```

From code:

```python
from main import run

code = run(["--stop", "sample.git"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

What goes wrong in practice: merged branches are not always deleted on the remote; and separately, branch names can contain slashes, which look like paths.

## Setup

```sh
pip install git+https://github.com/tahuq/dedad
```

Zero dependencies; requires Python 3.10 or newer.

## Checks

- Shallow clones hide history that age checks depend on.
- Tags can be lightweight or annotated, with different metadata.
- Commit dates and author dates differ after a rebase.

## Command-line options

| Option | Effect |
|---|---|
| `--json` | emit a JSON array of findings |
| `--first N` | check only the first N refs |
| `--from-stdin` | take input on standard input |
| `--no-output` | only the exit status matters |

## Not supported

No automatic repair of broken refs; they are listed instead.

## Common questions

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.

**CI friendly?**
Yes; exit status plus optional JSON.

**Same input, same output?**
Yes, byte for byte.

**Does it touch the original Git repositories?**
Never. Fixes, if requested, go to a new file.


## Reporting issues

Pull requests should add a test that fails before the fix.

## Reference

Merged branches are not always deleted on the remote. Branch names can contain slashes, which look like paths. Shallow clones hide history that age checks depend on. Tags can be lightweight or annotated, with different metadata. Commit dates and author dates differ after a rebase. Default branch names vary between main, master and others.

## Example run

```
[WARN] dedad ref=1 merged branches are not always deleted on the remote
[FIXABLE] dedad ref=2 branch names can contain slashes, which look like paths
[FIXABLE] dedad ref=3 shallow clones hide history that age checks depend on
[OK] dedad ref=4 tags can be lightweight or annotated, with different metadat
[OK] dedad ref=5 commit dates and author dates differ after a rebase
[OK] dedad ref=6 default branch names vary between main, master and others
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Stable ordering of results. Fails closed; options open it up. Unclear input is flagged rather than interpreted.

## Releases

- No release yet.
