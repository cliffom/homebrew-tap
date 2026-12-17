"""Prepare the newest stable Turbo Go formula. Homebrew verifies the download."""

import json
from pathlib import Path
import re
import subprocess

REPO = "cliffom/turbo-go"
ARCHIVE = "turbo-go-darwin-arm64.tar.gz"
MANIFEST = "SHA256SUMS"
FORMULA = Path("Formula/turbo-go.rb")
VERSION = r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}"
SHA256 = r"[a-f0-9]{64}"


def numbers(version):
    return tuple(map(int, version.split(".")))


def latest(releases):
    stable = [
        r for r in releases
        if not r["draft"] and not r["prerelease"]
        and re.fullmatch("v" + VERSION, r["tag_name"])
    ]
    return max(stable, key=lambda r: numbers(r["tag_name"][1:]))


def checksum(release):
    assets = {a["name"]: a for a in release["assets"] if a["state"] == "uploaded"}
    if not {ARCHIVE, MANIFEST} <= assets.keys():
        raise ValueError("Incomplete release assets")
    manifest = subprocess.check_output([
        "gh", "release", "download", release["tag_name"], "--repo", REPO,
        "--pattern", MANIFEST, "--output", "-",
    ], text=True)
    matches = re.findall(rf"^({SHA256})  {re.escape(ARCHIVE)}$", manifest, re.M)
    if len(matches) != 1 or assets[ARCHIVE]["digest"] != "sha256:" + matches[0]:
        raise ValueError("Release archive digest and checksum manifest must agree")
    return matches[0]


def update(formula, release):
    tag = release["tag_name"]
    version = tag[1:]
    current, = re.findall(rf'^  version "({VERSION})"$', formula, re.M)
    if numbers(version) < numbers(current):
        raise ValueError("Refusing to downgrade Turbo Go")
    digest = checksum(release)
    url = f"https://github.com/{REPO}/releases/download/{tag}/{ARCHIVE}"
    stanza = f'  url "{url}"\n  version "{version}"\n  sha256 "{digest}"'
    result, count = re.subn(
        rf'^  url "[^"]+"\n  version "{VERSION}"\n  sha256 "{SHA256}"$',
        stanza, formula, flags=re.M,
    )
    if count != 1 or (version == current and result != formula):
        raise ValueError("Unexpected formula or changed assets for an existing version")
    return result


if __name__ == "__main__":
    pages = json.loads(subprocess.check_output([
        "gh", "api", "--paginate", "--slurp", f"repos/{REPO}/releases?per_page=100",
    ]))
    release = latest(r for page in pages for r in page)
    formula = FORMULA.read_text()
    candidate = update(formula, release)
    if formula != candidate:
        FORMULA.write_text(candidate)
    print(release["tag_name"])
