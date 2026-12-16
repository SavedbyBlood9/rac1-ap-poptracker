"""Add a released pack zip to versions.json, the file PopTracker reads (manifest "versions_url")
to offer an update.

usage: python3 -I tools/update_versions.py <pack zip> <download url> [<release notes.md>] [--tag vX.Y.Z]

The version comes from the zip's own manifest.json; with --tag it must match the tag (a leading
"v" is ignored). The changelog is taken from the "## Changes" list of the release notes.
Run by .github/workflows/versions.yml when a release is published.
"""
import hashlib
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSIONS = os.path.join(ROOT, "versions.json")


def version_key(v):
    return tuple(int(p) if p.isdigit() else 0 for p in re.split(r"[.\-+]", v))


def changelog(notes):
    lines, inside = [], False
    for line in notes.splitlines():
        if line.startswith("## "):
            inside = line[3:].strip().lower() == "changes"
            continue
        if inside and line.startswith("- "):
            lines.append(re.sub(r"\*\*|`", "", line[2:]).strip())
    return lines


def main():
    args = sys.argv[1:]
    tag = None
    if "--tag" in args:
        i = args.index("--tag")
        tag = args[i + 1]
        del args[i:i + 2]
    zip_path, url = args[0], args[1]
    notes = open(args[2], encoding="utf-8").read() if len(args) > 2 else ""

    with zipfile.ZipFile(zip_path) as z:
        manifest = json.loads(z.read("manifest.json").decode("utf-8-sig"))
    version = manifest["package_version"]
    if tag is not None and tag.removeprefix("v") != version:
        sys.exit(f"tag {tag} does not match the zip's package_version {version}")
    sha256 = hashlib.sha256(open(zip_path, "rb").read()).hexdigest()

    data = json.load(open(VERSIONS, encoding="utf-8")) if os.path.exists(VERSIONS) else {"versions": []}
    entry = {"package_version": version, "download_url": url, "sha256": sha256}
    log = changelog(notes)
    if log:
        entry["changelog"] = log
    data["versions"] = [v for v in data["versions"] if v["package_version"] != version] + [entry]
    # PopTracker offers the first entry newer than the installed version: newest first.
    data["versions"].sort(key=lambda v: version_key(v["package_version"]), reverse=True)
    with open(VERSIONS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"versions.json: {version} {sha256}")


if __name__ == "__main__":
    main()
