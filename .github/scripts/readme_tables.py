"""Write the Skills and Agents tables in the repo's README.md from the folders in skills/ and agents/.

A row's title is the first heading of the folder's own README.md, and its text is the first paragraph under it.
Folders whose name starts with "_" are templates and are skipped. Only the rows of the two tables change; the
rest of the README is left as it is. Uses Python's standard library only.
"""
import re
import sys
from pathlib import Path

KINDS = {"skills": "Skill", "agents": "Agent"}


def cell(text):
    """One line of plain text that cannot break the table: links become their words."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return " ".join(text.split()).replace("|", "\\|")


def row(folder):
    file = folder / "README.md"
    text = file.read_text(encoding="utf-8") if file.is_file() else ""
    heading = re.search(r"^# +(.+)$", text, re.M)
    title = cell(heading.group(1)) if heading else folder.name
    first = text[heading.end():].strip().split("\n\n")[0] if heading else ""
    return f"| [{title}]({folder.as_posix()}/) | {'' if first.startswith('#') else cell(first)} |"


def with_tables(readme):
    for kind, name in KINDS.items():
        base = Path(kind)
        folders = sorted(p for p in base.iterdir() if p.is_dir() and p.name[0] not in "_.") if base.is_dir() else []
        rows = [row(f) for f in folders] or ["| _None yet_ | |"]
        table = re.compile(rf"(^\| {name} \| What it does \|\n\|[-| ]+\|\n)(?:\|.*(?:\n|\Z))*", re.M)
        readme, found = table.subn(lambda m: m.group(1) + "\n".join(rows) + "\n", readme, count=1)
        if not found:
            sys.exit(f'::error::README.md has no table that starts "| {name} | What it does |".')
    return readme


if __name__ == "__main__":
    path = Path("README.md")
    path.write_text(with_tables(path.read_text(encoding="utf-8")), encoding="utf-8")
