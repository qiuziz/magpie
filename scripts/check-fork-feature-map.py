#!/usr/bin/env python3
"""Verify that patches/*.patch and their modified files stay in sync with docs/fork-feature-map.md."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MAP_PATH = REPO_ROOT / "docs" / "fork-feature-map.md"
PATCHES_DIR = REPO_ROOT / "patches"

FENCE_RE = re.compile(r"```json\s+fork-feature-map\s*\n(.*?)\n```", re.DOTALL)
DIFF_FILE_RE = re.compile(r"^diff --git a/(.+?) b/(.+?)$", re.MULTILINE)


def parse_map() -> dict:
    if not MAP_PATH.exists():
        raise SystemExit(f"ERROR: missing feature map: {MAP_PATH}")
    text = MAP_PATH.read_text(encoding="utf-8")
    match = FENCE_RE.search(text)
    if not match:
        raise SystemExit(
            f"ERROR: {MAP_PATH} must contain a ```json fork-feature-map fenced block"
        )
    return json.loads(match.group(1))


def extract_patch_files(patch_path: Path) -> set[str]:
    text = patch_path.read_text(encoding="utf-8")
    files: set[str] = set()
    for a_path, b_path in DIFF_FILE_RE.findall(text):
        files.add(b_path if b_path != "/dev/null" else a_path)
    return files


def main() -> int:
    manifest = parse_map()
    features = manifest.get("features")
    if not isinstance(features, list) or not features:
        print("ERROR: features list must be non-empty", file=sys.stderr)
        return 1

    errors: list[str] = []
    seen_ids: set[str] = set()
    declared_patches: dict[str, dict] = {}

    for feat in features:
        fid = feat.get("id", "").strip()
        patch_rel = feat.get("patch", "").strip()
        for key in ("id", "title", "patch", "purpose", "conflictPolicy", "verify"):
            if not str(feat.get(key, "")).strip():
                errors.append(f"feature {fid or '<unnamed>'} missing required field '{key}'")
        if fid in seen_ids:
            errors.append(f"duplicate feature id: {fid}")
        seen_ids.add(fid)
        if patch_rel in declared_patches:
            errors.append(f"duplicate patch mapping: {patch_rel}")
        declared_patches[patch_rel] = feat

    actual_patches = sorted(
        p.relative_to(REPO_ROOT).as_posix() for p in PATCHES_DIR.glob("*.patch")
    )

    unregistered = sorted(set(actual_patches) - set(declared_patches))
    stale_patches = sorted(set(declared_patches) - set(actual_patches))

    if unregistered:
        errors.append(
            "unregistered patch file(s) not in docs/fork-feature-map.md: "
            + ", ".join(unregistered)
        )
    if stale_patches:
        errors.append(
            "stale patch entry(s) in docs/fork-feature-map.md not found on disk: "
            + ", ".join(stale_patches)
        )

    for patch_rel in actual_patches:
        if patch_rel not in declared_patches:
            continue
        feat = declared_patches[patch_rel]
        actual_files = extract_patch_files(REPO_ROOT / patch_rel)
        declared_files = set(feat.get("files") or [])
        missing_files = sorted(actual_files - declared_files)
        extra_files = sorted(declared_files - actual_files)
        if missing_files:
            errors.append(
                f"{patch_rel} modifies files not listed in docs/fork-feature-map.md ({feat['id']}): "
                + ", ".join(missing_files)
            )
        if extra_files:
            errors.append(
                f"{patch_rel} no longer modifies files listed in docs/fork-feature-map.md ({feat['id']}): "
                + ", ".join(extra_files)
            )

    if errors:
        print("FORK FEATURE MAP CHECK FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(actual_patches)} patch(es) and "
        f"{sum(len(f['files']) for f in features)} upstream file(s) match docs/fork-feature-map.md."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
