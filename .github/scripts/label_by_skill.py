"""Label an issue or a pull request with the skills and agents it is about.

An issue gets `skill:<name>` or `agent:<name>` when its text names a folder that exists in this repo:
`skills/<name>` or `agents/<name>` anywhere in it, or a bare name in the form's "Which skill or agent?" field.
A pull request gets one for each `skills/<name>/` or `agents/<name>/` folder it changes.

Labels are only added, never taken away: a lead may add or remove one by hand. Uses Python's standard library
only. The event's text is read as data and never run.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

NAME = r"[a-z0-9]+(?:-[a-z0-9]+)*"
FOLDER = re.compile(rf"(?<![\w-])(skills|agents)/({NAME})(?![\w-])")
FIELD = re.compile(r"^###\s+Which skill or agent\?\s*$\n+(.*?)(?=^###\s|\Z)", re.M | re.S)
LABEL_MAX = 50  # GitHub's longest label name
MOST = 5  # the most labels one issue or pull request gets from here
KIND = {"skills": "skill", "agents": "agent"}


def label(kind, name):
    text = f"{KIND[kind]}:{name}"
    return text if len(text) <= LABEL_MAX else None


def named_in_issue(text):
    """(kind, name) pairs an issue's text points at. A bare name in the form's field may be either kind."""
    text = text or ""
    found = [(m.group(1), m.group(2)) for m in FOLDER.finditer(text.lower())]
    field = FIELD.search(text)
    if field:
        for word in re.split(r"[\s,;]+", field.group(1).strip().lower()):
            bare = word.split("@")[0].strip("`\"'.")
            if re.fullmatch(NAME, bare):
                found += [("skills", bare), ("agents", bare)]
    seen = []
    for pair in found:
        if pair not in seen:
            seen.append(pair)
    return seen


def named_in_paths(paths):
    """(kind, name) pairs for the skill and agent folders these paths are in."""
    seen = []
    for path in paths:
        m = re.match(rf"(skills|agents)/({NAME})/", path or "")
        if m and not m.group(2).startswith("_") and (m.group(1), m.group(2)) not in seen:
            seen.append((m.group(1), m.group(2)))
    return seen


def api(method, path, body=None):
    req = urllib.request.Request(
        f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}{path}",
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"},
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        return json.loads(res.read() or b"null")


def exists(repo, kind, name):
    try:
        api("GET", f"/repos/{repo}/contents/{kind}/{urllib.parse.quote(name)}")
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise


def main():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        event = json.load(f)
    repo = os.environ["GITHUB_REPOSITORY"]
    if "pull_request" in event:
        number = event["pull_request"]["number"]
        paths, page = [], 1
        while page <= 10:
            rows = api("GET", f"/repos/{repo}/pulls/{number}/files?per_page=100&page={page}")
            paths += [p for r in rows for p in (r.get("filename"), r.get("previous_filename")) if p]
            if len(rows) < 100:
                break
            page += 1
        pairs = named_in_paths(paths)
    else:
        issue = event["issue"]
        if "pull_request" in issue:
            return
        number = issue["number"]
        pairs = [p for p in named_in_issue(f"{issue.get('title') or ''}\n{issue.get('body') or ''}")[:20] if exists(repo, *p)]
    labels = [text for text in (label(*p) for p in pairs) if text][:MOST]
    if not labels:
        print("Nothing to label.")
        return
    api("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": labels})
    print("Added: " + ", ".join(labels))


if __name__ == "__main__":
    sys.exit(main())
