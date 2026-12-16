# dedad

dedad validates image metadata for copyright tag and reports problems in a stable, sortable format.

Copyright tag checks for image metadata (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about copyright tag
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/dedad/releases) and [wiki](https://github.com/tahuq/dedad/wiki)

## Quick start

```sh
python -m dedad sample.exif
```

From code:

```python
from main import run

code = run(["--stop", "sample.exif"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

What goes wrong in practice: resizing tools often drop metadata silently; and separately, XMP and IPTC can hold conflicting values for the same field.

## Setup

```sh
pip install git+https://github.com/tahuq/dedad
```

Zero dependencies; requires Python 3.10 or newer.

## Checks

- EXIF orientation means stored pixels may be rotated relative to display.
- GPS coordinates in EXIF are rationals in degrees, minutes and seconds.
- Metadata can leak location and device details when images are shared.
- EXIF date-times have no time zone unless the offset tags are present.

## Command-line options

| Option | Effect |
|---|---|
| `--apply` | write fixes to a new file |
| `--stop` | halt after the first failing check |
| `--json` | emit a JSON array of findings |
| `--first N` | check only the first N tags |

## Not supported

Pathological inputs may be slow; correctness wins.

## Common questions

**Does it touch the original image metadata?**
Never. Fixes, if requested, go to a new file.

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.


## Reporting issues

Please paste the exact input; most bugs are edge cases.

## Reference

Resizing tools often drop metadata silently. XMP and IPTC can hold conflicting values for the same field. EXIF orientation means stored pixels may be rotated relative to display. GPS coordinates in EXIF are rationals in degrees, minutes and seconds. Metadata can leak location and device details when images are shared. EXIF date-times have no time zone unless the offset tags are present.

## Example run

```
[OK] dedad tag=1 resizing tools often drop metadata silently
[WARN] dedad tag=2 XMP and IPTC can hold conflicting values for the same field
[OK] dedad tag=3 EXIF orientation means stored pixels may be rotated relative
[WARN] dedad tag=4 GPS coordinates in EXIF are rationals in degrees, minutes an
[FIXABLE] dedad tag=5 metadata can leak location and device details when images ar
[OK] dedad tag=6 EXIF date-times have no time zone unless the offset tags are
[OK] dedad tag=7 resizing tools often drop metadata silently
[WARN] dedad tag=8 XMP and IPTC can hold conflicting values for the same field
[WARN] dedad tag=9 EXIF orientation means stored pixels may be rotated relative
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Stable ordering of results. Unclear input is flagged rather than interpreted. Fails closed; options open it up.

## Releases

- 0.1.0 published as a GitHub release.
