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
python3 src/main.py photo.exif
```

From code:

```python
from main import run

code = run(["--stop", "sample.exif"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

Edge cases drive this project. Example one: metadata can leak location and device details when images are shared. Example two: the copyright tag is the one field people are asked to fill in, and the one that is most often typed freehand: `(c) 2023`, `COPYRIGHT 2021`, a year with no name, or nothing at all.

dedad reads a text dump of image metadata, finds the copyright tags and tells you which notices are well formed, which can be tidied automatically and which are missing information.

## Setup

```sh
pip install git+https://github.com/tahuq/dedad
```

Zero dependencies; requires Python 3.10 or newer. The tool is the single file `src/main.py`.

## Input

dedad reads a plain-text dump, one `Name: value` per line, such as the output of a metadata tool. Blank lines and lines beginning with `#` are skipped, and each remaining line is a tag, numbered from 1. It does not read image files.

```text
# metadata dump
Artist: Ada Lovelace
Copyright: © 2024 Ada Lovelace
Copyright: (c) 2023  Ada Lovelace
CopyrightNotice: 2019-2022 Ada Lovelace
Rights: COPYRIGHT 2021 Ada
Copyright: © Ada
Copyright:
```

```sh
python3 src/main.py photo.exif
```

```text
[OK] dedad tag=1 Artist: Ada Lovelace
[OK] dedad tag=2 Copyright: © 2024 Ada Lovelace
[FIXABLE] dedad tag=3 Copyright: (c) 2023  Ada Lovelace
[FIXABLE] dedad tag=4 CopyrightNotice: 2019-2022 Ada Lovelace
[FIXABLE] dedad tag=5 Rights: COPYRIGHT 2021 Ada
[WARN] dedad tag=6 Copyright: © Ada
[WARN] dedad tag=7 Copyright:
```

The return value is 1. Text is cut to 70 characters.

## Checks

Only the tags `Copyright`, `CopyrightNotice` and `Rights` are examined (names are matched without regard to case). Everything else is `OK`.

A good notice is a marker, a year or year range, and a holder, separated by single spaces: `© 2024 Ada Lovelace` or `Copyright 2024-2025 Ada Lovelace`.

- `OK`: the value is already in that form.
- `FIXABLE`: it becomes a good notice after one of these changes: `(c)` or `(C)` replaced by the copyright sign, `COPYRIGHT` written as `Copyright`, runs of spaces collapsed, or a `©` added in front of a bare `YEAR Holder`. `--apply` writes the result.
- `WARN`: the value is empty, has no year, or has a year but no holder. dedad will not invent the missing part.

When the dump contains none of the three tags, a final `WARN` line is added, numbered after the last tag, saying that no copyright tag was found. That check is skipped when `--first` limits the input or when `--stop` halted the run, because the answer would not be reliable.

## Command-line options

| Option | Effect |
|---|---|
| `--apply` | write fixes to a new file |
| `--stop` | halt after the first failing check |
| `--json` | emit a JSON array of findings |
| `--first N` | check only the first N tags |

`--first` needs a positive integer. A file name of `-` reads standard input. Unknown `--` options exit with 2.

### Halting at the first failure

```sh
python3 src/main.py --stop photo.exif
```

```text
[OK] dedad tag=1 Artist: Ada Lovelace
[OK] dedad tag=2 Copyright: © 2024 Ada Lovelace
[FIXABLE] dedad tag=3 Copyright: (c) 2023  Ada Lovelace
```

### JSON output

```sh
python3 src/main.py --json --first 3 photo.exif
```

```text
[{"tag": 1, "status": "OK", "text": "Artist: Ada Lovelace"}, {"tag": 2, "status": "OK", "text": "Copyright: \u00a9 2024 Ada Lovelace"}, {"tag": 3, "status": "FIXABLE", "text": "Copyright: (c) 2023  Ada Lovelace"}]
```

The array holds `tag`, `status` and `text` for every finding and is printed on one line.

### Applying fixes

```sh
python3 src/main.py --apply photo.exif > /dev/null
cat photo.exif.fixed
```

```text
Artist: Ada Lovelace
Copyright: © 2024 Ada Lovelace
Copyright: © 2023 Ada Lovelace
CopyrightNotice: © 2019-2022 Ada Lovelace
Rights: Copyright 2021 Ada
Copyright: © Ada
Copyright:
```

Only `FIXABLE` lines change; every other tag line is copied as it is, and comments and blank lines are dropped. The copy is `photo.exif.fixed`; the original is never modified. The missing-tag `WARN` is a report line only and is not written to the copy.

## No copyright tag

```sh
python3 src/main.py nocopy.exif
```

```text
[OK] dedad tag=1 Artist: Bob
[OK] dedad tag=2 Model: X1
[WARN] dedad tag=3 (no copyright tag in input)
```

## Edge cases

Tag names ignore case, year ranges are accepted, and the marker must be followed by a space:

```text
copyright: (C) 1999-2001 Old  Co
COPYRIGHT: 2024 Ada
rights: ©2024 Ada
```

```text
[FIXABLE] dedad tag=1 copyright: (C) 1999-2001 Old  Co
[FIXABLE] dedad tag=2 COPYRIGHT: 2024 Ada
[WARN] dedad tag=3 rights: ©2024 Ada
```

The `©2024` form has no space after the sign, so it does not count as a good notice and cannot be repaired. An empty dump, or one with only comments, produces a single `WARN` for the missing tag, since nothing in it carries a copyright.

## Reading from standard input

```sh
cat pipe.exif | python3 src/main.py -
```

```text
[FIXABLE] dedad tag=1 Copyright: (c) 2025 Cy
```

A dump with a good notice:

```text
[OK] dedad tag=1 Copyright: © 2024 Bob
```

## Using it from code

`check(line)` returns the status and the line after fixing, and `run(argv)` returns the exit status without exiting.

```python
from main import check

print(check("Copyright: (c) 2024  Ada"))
```

```text
('FIXABLE', 'Copyright: © 2024 Ada')
```

## Return codes

| Code | Meaning |
|---|---|
| 0 | nothing was found |
| 1 | at least one finding is `WARN` or `FIXABLE` |
| 2 | the input could not be read, an option is unknown, or `--first` has a bad value |

`--apply` does not change the code.

## In CI

Fail a publishing step when a photo's notice is incomplete, and keep the corrected dump for review:

```sh
python3 src/main.py --apply photo.exif || echo "copyright notice needs attention" >&2
```

Because `--apply` leaves the return code alone, the step fails when anything was fixable, which is usually what you want: the committed dump should already be tidy.

## Not supported

Pathological inputs may be slow; correctness wins. Years in the future or before 1000 are not judged, the holder is not validated beyond being present, and licences or URLs in the notice are treated as part of the holder text.

## Troubleshooting

An unreadable file is reported on standard error:

```text
dedad: cannot read input: [Errno 2] No such file or directory: 'gone.exif'
```

If a notice you consider fine is reported as `WARN`, check that there is a single space between the marker, the year and the holder, and that the year has four digits. `© 2024Ada` has no separating space and is rejected.

## Common questions

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.

**Does it touch the original image metadata?**
Never. Fixes, if requested, go to a new file.

**Large inputs?**
The dump is read in full, which is fine for metadata.

## How it is tested

The file has doctests for each rule and for the command line:

```sh
python3 -m doctest src/main.py
```

## Reporting issues

Open an issue with the smallest tag that shows the problem.

## Principles

Unclear input is flagged rather than interpreted. Fails closed; options open it up. Everything is a command-line option.

## Releases

- 0.1.0 published as a GitHub release.
