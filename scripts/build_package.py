#!/usr/bin/env python3
"""Build the ebook-typesetting WorkBuddy package (single skill, flat: SKILL.md at the zip root).

Package content (INCLUDE below): SKILL.md, LICENSE, NOTICE.md, and all of references/ and scripts/
(the skill's runtime scripts ship; only scripts/build_package.py itself is excluded).

Usage:
    python3 scripts/build_package.py            # build dist/<name>-<version>.zip and dist/<name>/
    python3 scripts/build_package.py --check    # validate sources and package, write nothing outside dist/

The package content is fixed by the INCLUDE list below (the口径 for this skill).
The zip is deterministic: sorted entries, fixed timestamps (2020-01-01), LF
line endings. dist/ is never committed; the release workflow
(.github/workflows/release.yml) builds it on a v* tag and attaches
dist/<name>-<version>.zip to the GitHub Release.
Rules: docs/workbuddy-rules.md (adapted from Tealun-Dev-PDCA).
"""
from __future__ import annotations

import argparse
import io
import re
import shutil
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DIST = REPO / "dist"
TEXT_SUFFIXES = {".md", ".py", ".yaml", ".yml", ".json", ".txt", ""}
FIXED_TIME = (2020, 1, 1, 0, 0, 0)
WORKBUDDY_TEXT_LIMITS = {"display_name_en": 60, "description_zh": 500, "description_en": 1000}
MAX_EXAMPLES = 3  # per language, examples_zh / examples_en
# category values seen on the WorkBuddy market (third-party schema, see docs/workbuddy-rules.md)
WORKBUDDY_CATEGORIES = {
    "productivity", "education", "media", "design", "data", "writing", "research", "finance",
    "automation", "developer", "business", "marketing", "collaboration", "content-creation",
    "productivity-tools", "image-video", "ecommerce-analytics", "bioinformatics", "legal", "manufacturing",
}
# Repository-maintenance material never ships. "scripts" itself is NOT excluded:
# only this build script is (see BUILD_SCRIPT) — a skill whose package口径 includes
# runtime scripts under scripts/ keeps them.
EXCLUDE_NAMES = {"__pycache__", ".git", ".DS_Store", "node_modules", "dist", "docs", ".github"}
BUILD_SCRIPT = "scripts/build_package.py"

# Package content for this skill (paths are relative to the repository root;
# a trailing "/" includes the whole directory, sorted, minus the exclusions).
INCLUDE = [
    "SKILL.md",
    "LICENSE",
    "NOTICE.md",
    "references/",
    "scripts/",
]


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise SystemExit(f"{path}: missing YAML frontmatter")
    fields: dict[str, str] = {}
    key = None
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if km:
            key, value = km.group(1), km.group(2).strip()
            fields[key] = value
        elif key and line.startswith("  "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    for k, v in fields.items():
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            fields[k] = v[1:-1]
        elif v.startswith(">"):
            fields[k] = v[1:].strip()
    return fields


def examples_count(path: Path) -> dict[str, int]:
    """Count the list items under examples_zh / examples_en in the frontmatter."""
    counts: dict[str, int] = {}
    key = None
    text = path.read_text(encoding="utf-8").split("\n---", 1)[0]
    for line in text.splitlines():
        km = re.match(r"^([A-Za-z][\w-]*):", line)
        if km:
            key = km.group(1)
        elif key and re.match(r"^\s+- ", line):
            counts[key] = counts.get(key, 0) + 1
    return counts


def validate() -> tuple[str, str]:
    errors: list[str] = []
    skill_md = REPO / "SKILL.md"
    if not skill_md.is_file():
        raise SystemExit("validation failed:\n  missing SKILL.md at repository root")
    fm = frontmatter(skill_md)
    for field in ("name", "description", "version"):
        if not fm.get(field):
            errors.append(f"frontmatter is missing {field}")
    name = fm.get("name", "")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", name):
        errors.append("name must match ^[a-z0-9][a-z0-9-]{0,39}$")
    if name.startswith("workbuddy-"):
        errors.append("name must not start with workbuddy- (reserved on WorkBuddy)")
    version = fm.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        errors.append(f"version must be MAJOR.MINOR.PATCH (x.y.z), got {version!r}")
    # WorkBuddy refuses a package whose SKILL.md lacks these.
    for field in ("display_name", "display_name_en", "description_zh", "description_en"):
        if not fm.get(field):
            errors.append(f"frontmatter is missing {field}")
    for field, limit in WORKBUDDY_TEXT_LIMITS.items():
        if len(fm.get(field, "")) > limit:
            errors.append(f"{field} is {len(fm[field])} chars, WorkBuddy allows {limit}")
    examples = examples_count(skill_md)
    for field in ("examples_zh", "examples_en"):
        if not 1 <= examples.get(field, 0) <= MAX_EXAMPLES:
            errors.append(f"{field} has {examples.get(field, 0)} items, WorkBuddy allows 1-{MAX_EXAMPLES}")
    if fm.get("category") and fm["category"] not in WORKBUDDY_CATEGORIES:
        errors.append(f"category {fm['category']!r} is not a known WorkBuddy category")
    if errors:
        raise SystemExit("validation failed:\n  " + "\n  ".join(errors))
    print(f"ok: {name} {version}, display_name_en {len(fm.get('display_name_en', ''))}/{WORKBUDDY_TEXT_LIMITS['display_name_en']} chars, "
          f"description_zh {len(fm.get('description_zh', ''))}/{WORKBUDDY_TEXT_LIMITS['description_zh']}, "
          f"description_en {len(fm.get('description_en', ''))}/{WORKBUDDY_TEXT_LIMITS['description_en']}")
    return name, version


def excluded(rel: str) -> bool:
    if rel == BUILD_SCRIPT:
        return True
    parts = rel.split("/")
    return any(p in EXCLUDE_NAMES or p.endswith(".pyc") for p in parts)


def package_files() -> list[tuple[str, Path]]:
    """(path inside the package, source file), sorted, from the INCLUDE list."""
    entries: list[tuple[str, Path]] = []
    for item in INCLUDE:
        if item.endswith("/"):
            root = REPO / item.rstrip("/")
            if not root.is_dir():
                raise SystemExit(f"INCLUDE directory missing: {item}")
            for f in sorted(root.rglob("*")):
                if f.is_file():
                    rel = f.relative_to(REPO).as_posix()
                    if not excluded(rel):
                        entries.append((rel, f))
        else:
            src = REPO / item
            if not src.is_file():
                raise SystemExit(f"INCLUDE file missing: {item}")
            if not excluded(item):
                entries.append((item, src))
    for rel, _ in entries:
        if len(rel.split("/")) > 2:
            raise SystemExit(f"{rel}: deeper than root/second-level/file (WorkBuddy allows at most three levels)")
    return sorted(entries)


def read_normalized(src: Path) -> bytes:
    data = src.read_bytes()
    if src.suffix in TEXT_SUFFIXES:
        data = data.replace(b"\r\n", b"\n")
    return data


def validate_package(entries: list[tuple[str, Path]]) -> None:
    """The package must read as exactly one skill: one SKILL.md, at the root."""
    errors = []
    files = {rel: read_normalized(src) for rel, src in entries}
    if len(files) != len(entries):
        errors.append("package has duplicate paths")
    for rel in files:
        if rel.startswith("/") or ".." in rel.split("/") or "\\" in rel or len(rel.split("/")) > 2:
            errors.append(f"invalid package path: {rel}")
    skill_files = [rel for rel, _ in entries if rel.rsplit("/", 1)[-1].lower() == "skill.md"]
    if skill_files != ["SKILL.md"]:
        errors.append(f"package must hold exactly one SKILL.md at its root, found {skill_files}")
    for rel, src in entries:
        if src.read_bytes().startswith(b"\xef\xbb\xbf"):
            errors.append(f"{rel} starts with a UTF-8 BOM")
        if src.suffix in TEXT_SUFFIXES and b"\r" in files[rel]:
            errors.append(f"{rel} has CR line endings; WorkBuddy expects LF")
        if rel != "SKILL.md" and rel.endswith(".md"):
            if re.match(r"\A---\n(?:.*\n)*?name:", files[rel].decode("utf-8")):
                errors.append(f"{rel} still carries skill frontmatter")
    if errors:
        raise SystemExit("package check failed:\n  " + "\n  ".join(errors))


def make_zip(entries: list[tuple[str, Path]]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, src in entries:
            info = zipfile.ZipInfo(rel, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, read_normalized(src))
    return buf.getvalue()


def check_builds(name: str, entries: list[tuple[str, Path]]) -> None:
    """Build the package in memory and confirm it opens and holds exactly the entries."""
    data = make_zip(entries)
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        names = zf.namelist()
        if zf.testzip() is not None or names != [rel for rel, _ in entries]:
            raise SystemExit(f"{name} package did not build cleanly")
    print(f"ok: {name} package builds ({len(data) // 1024} KB, {len(names)} files)")


def build(name: str, version: str, entries: list[tuple[str, Path]]) -> None:
    DIST.mkdir(exist_ok=True)
    zip_path = DIST / f"{name}-{version}.zip"
    zip_path.write_bytes(make_zip(entries))
    print(f"wrote dist/{zip_path.name} ({zip_path.stat().st_size // 1024} KB, {len(entries)} files, version {version})")
    out = DIST / name
    if out.exists():
        shutil.rmtree(out)
    for rel, src in entries:
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(read_normalized(src))
    print(f"wrote dist/{name}/")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="validate only")
    args = ap.parse_args()
    name, version = validate()
    entries = package_files()
    validate_package(entries)
    if args.check:
        check_builds(name, entries)
    else:
        build(name, version, entries)
    return 0


if __name__ == "__main__":
    sys.exit(main())
