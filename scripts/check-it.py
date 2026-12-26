"""Check Italian UI literals, format arguments, shortcuts and static table keys."""
from pathlib import Path
import re
import runpy

shared = runpy.run_path(str(Path(__file__).with_name("check-zh-tw.py")))
root = shared["ROOT"]
errors = []
total = 0
for folder in ("src", "common/src", "plugins", "ReShell"):
    for path in (root / folder).rglob("*.rs"):
        if "target" in path.parts:
            continue
        source = path.read_text(encoding="utf-8")
        for match in shared["CALL"].finditer(source):
            prefix = source[source.rfind("\n", 0, match.start()) + 1:match.start()]
            if prefix.lstrip().startswith("//"):
                continue
            total += 1
            en = match[2]
            it = dict(shared["ARM"].findall(match[3])).get("it")
            if (not it or it == '""' or shared["placeholders"](it) != shared["placeholders"](en)
                    or it.split(r"\t")[1:] != en.split(r"\t")[1:]):
                errors.append(f"{path.relative_to(root)}: {en}")

source = (root / "common/src/tables.rs").read_text(encoding="utf-8")
def keys(lang):
    section = source.split(f"Lang::{lang} => match en {{", 1)[1].split("_ =>", 1)[0]
    return set(re.findall(r"^\s*(" + shared["STRING"] + r") => ", section, re.M))

assert keys("Uk") and keys("It"), "empty static language table"
errors.extend(sorted(keys("Uk") - keys("It")))
catalog = (root / "common/src/shortcuts/catalog.rs").read_text(encoding="utf-8")
rows = catalog.split("actions! {", 1)[1].split("\n}", 1)[0].splitlines()
shortcuts = [re.findall(shared["STRING"], row) for row in rows if row.strip() and not row.strip().startswith("//")]
for fields in shortcuts:
    if len(fields) != 10 or fields[-1] == '""':
        errors.append(f"Incomplete shortcut row: {fields[:1]}")

print(f"{total} Italian UI calls, {len(shortcuts)} shortcut labels, {len(keys('It'))} static keys, {len(errors)} errors")
for error in errors:
    print(error)
raise SystemExit(bool(errors))
