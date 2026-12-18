"""dedad: copyright tag.

Reads a text dump of image metadata (``Name: value`` per line) and checks the
Copyright, CopyrightNotice and Rights tags. OK: ``(c|Copyright) YEAR Holder``.
FIXABLE: valid after normalising ``(c)`` to the copyright sign, upper-case
COPYRIGHT, repeated spaces, or a missing marker before ``YEAR Holder``.
WARN: empty, no year or no holder. If the dump has no copyright tag at all, a
final WARN is added.

>>> check("Copyright: © 2024 Ada Lovelace")
('OK', 'Copyright: © 2024 Ada Lovelace')
>>> check("Copyright: (c) 2024  Ada")
('FIXABLE', 'Copyright: © 2024 Ada')
>>> check("Copyright: 2020-2024 Ada")
('FIXABLE', 'Copyright: © 2020-2024 Ada')
>>> check("Copyright: COPYRIGHT 2024 Ada")
('FIXABLE', 'Copyright: Copyright 2024 Ada')
>>> check("Copyright: ")[0], check("Copyright: © Ada")[0], check("Copyright: 2024")[0]
('WARN', 'WARN', 'WARN')
>>> check("Artist: Ada")
('OK', 'Artist: Ada')
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "c.exif")
>>> _ = open(p, "w").write("Artist: Ada\\nCopyright: (c) 2024 Ada\\nRights: all\\n")
>>> run([p])
[OK] dedad tag=1 Artist: Ada
[FIXABLE] dedad tag=2 Copyright: (c) 2024 Ada
[WARN] dedad tag=3 Rights: all
1
>>> _ = open(p, "w").write("Artist: Ada\\n")
>>> run([p])
[OK] dedad tag=1 Artist: Ada
[WARN] dedad tag=2 (no copyright tag in input)
1
>>> run(["--json", "--first", "1", p])
[{"tag": 1, "status": "OK", "text": "Artist: Ada"}]
0
>>> _ = open(p, "w").write("Copyright: (c) 2024 Ada\\nCopyright: \\n")
>>> run(["--stop", "--apply", p])
[FIXABLE] dedad tag=1 Copyright: (c) 2024 Ada
1
>>> open(p + ".fixed").read()
'Copyright: © 2024 Ada\\n'
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: dedad [--apply] [--stop] [--json] [--first N] FILE|-"
TAGS = {"copyright", "copyrightnotice", "rights"}
GOOD = re.compile(r"^(©|Copyright)\s(\d{4}(?:-\d{4})?)\s\S.*$")


def check(line):
    """Return (status, line_after_fix) for one 'Name: value' tag."""
    name, sep, raw = line.partition(":")
    if name.strip().lower() not in TAGS:
        return "OK", line
    value = " ".join(raw.split())
    if GOOD.match(value):
        return ("OK", line) if value == raw.strip() and sep else ("FIXABLE", "%s: %s" % (name.strip(), value))
    fixed = re.sub(r"\(c\)", "©", value, flags=re.I)
    fixed = re.sub(r"^COPYRIGHT\b", "Copyright", fixed)
    if re.match(r"^\d{4}(-\d{4})?\s\S", fixed):
        fixed = "© " + fixed
    if GOOD.match(fixed):
        return "FIXABLE", "%s: %s" % (name.strip(), fixed)
    return "WARN", line


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    apply = stop = as_json = False
    first, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a == "--apply":
            apply = True
        elif a == "--stop":
            stop = True
        elif a == "--json":
            as_json = True
        elif a == "--first":
            try:
                first = int(args.pop(0))
                assert first > 0
            except (IndexError, ValueError, AssertionError):
                print("dedad: --first needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("dedad: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if paths[0] == "-" else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("dedad: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    findings, fixed, failed, halted = [], [], 0, False
    for n, line in enumerate(lines[:first], 1):
        status, new = check(line)
        fixed.append(new)
        failed += status != "OK"
        findings.append((n, status, line[:70]))
        if stop and status != "OK":
            halted = True
            break
    seen = any(l.partition(":")[0].strip().lower() in TAGS for l in lines)
    if not halted and first is None and not seen:
        findings.append((len(findings) + 1, "WARN", "(no copyright tag in input)"))
        failed += 1
    if as_json:
        print(json.dumps([{"tag": n, "status": s, "text": t} for n, s, t in findings]))
    else:
        for n, s, t in findings:
            print("[%s] dedad tag=%d %s" % (s, n, t))
    if apply and paths[0] != "-":
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in fixed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
