#!/usr/bin/env python3
"""Checks every folder in skills/ against the Agent Skills format (agentskills.io/specification), and that
every skill and agent folder's name starts with this Guild's short name ("hive-workshop-run-of-show").

The same rules as src/lib/data/skill-format.ts in the website repo: change both together.
Folders whose name starts with "_" are templates and are skipped. Needs Python 3 and pyyaml.
"""
import re
import sys
from pathlib import Path

import yaml

SETTINGS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
# Ours, not the format's: the stages the website can list a skill under. A skill may leave the stage out.
STAGES = ["analyze", "design", "generate", "individualize", "evaluate"]
FRONT = re.compile(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", re.S)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def guild():
    """This Guild's short name, as skills/_template/SKILL.md gives it. None until the template is filled in."""
    try:
        front = yaml.safe_load(FRONT.match(Path("skills/_template/SKILL.md").read_text(encoding="utf-8")).group(1))
        name = front["metadata"]["guild"]
    except (OSError, AttributeError, KeyError, TypeError, yaml.YAMLError):
        return None
    return name if isinstance(name, str) and name.isalpha() and name.islower() else None


def prefix_problem(folder, home):
    """Two Guilds may keep a skill with the same short name, so each folder carries its Guild's name in front."""
    if home and not (folder.name.startswith(home + "-") and len(folder.name) > len(home) + 1):
        return f'The folder name starts with the Guild\'s name. Rename it to "{home}-{folder.name}".'
    return None


def problems(folder):
    file = folder / "SKILL.md"
    if not file.is_file():
        return ["There is no SKILL.md."]
    try:
        found = FRONT.match(file.read_text(encoding="utf-8"))
        front = yaml.safe_load(found.group(1)) if found else None
    except (UnicodeDecodeError, yaml.YAMLError) as error:
        return ["The settings at the top cannot be read: " + " ".join(str(error).split())]
    if not isinstance(front, dict):
        return ['The settings must start on line 1, between two "---" lines.']

    out = []
    extra = sorted(str(k) for k in front if k not in SETTINGS)
    if extra:
        out.append(f"These settings are not in the format: {', '.join(extra)}. Put your own under metadata.")
    name = front.get("name")
    if not text(name):
        out.append("The name is missing.")
    else:
        parts = name.split("-")
        if len(name) > 64:
            out.append("The name is longer than 64 characters.")
        if name != name.lower() or not all(p.isalnum() for p in parts):
            out.append("The name takes lowercase letters, digits and single hyphens.")
        if name != folder.name:
            out.append(f'The name is "{name}" and the folder is "{folder.name}". They must match.')
    description = front.get("description")
    if not text(description):
        out.append("The description is missing.")
    elif len(description) > 1024:
        out.append("The description is longer than 1024 characters.")
    if "compatibility" in front and (not text(front["compatibility"]) or len(front["compatibility"]) > 500):
        out.append("Compatibility is text, up to 500 characters.")
    for key in ("license", "allowed-tools"):
        if key in front and not isinstance(front[key], str):
            out.append(f"The setting {key} must be text.")
    if "metadata" in front:
        metadata = front["metadata"]
        if not isinstance(metadata, dict):
            out.append("Metadata is a list of names, each with a text value.")
        else:
            odd = [str(k) for k, v in metadata.items() if not isinstance(v, str)]
            if odd:
                out.append(f"These metadata values must be text: {', '.join(odd)}. Put quotes around them.")
            stage = metadata.get("stage")
            if isinstance(stage, str) and stage and stage not in STAGES:
                out.append(f'The stage "{stage}" is not one the website lists. Use one of: {", ".join(STAGES)}.')
    return out


def main():
    home = guild()
    found = {top: sorted(p for p in Path(top).iterdir() if p.is_dir() and p.name[0] not in "_.") if Path(top).is_dir() else [] for top in ("skills", "agents")}
    folders = found["skills"]
    failed = 0
    for folder in folders + found["agents"]:
        named = prefix_problem(folder, home)
        for problem in ([named] if named else []) + (problems(folder) if folder in folders else []):
            failed += 1
            # GitHub reads "%" and line ends in an annotation as its own marks.
            line = f"{folder.name}: {problem}".replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
            print(f"::error::{line}")
    print(f"Checked {len(folders)} skill folders and {len(found['agents'])} agent folders. Problems found: {failed}.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
