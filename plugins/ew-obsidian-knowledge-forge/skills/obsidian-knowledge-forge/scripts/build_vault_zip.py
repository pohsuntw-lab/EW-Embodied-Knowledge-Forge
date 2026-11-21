#!/usr/bin/env python3
"""Build a standard, plugin-free Obsidian Vault ZIP."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from validate_source_files import validate_source_files

BLOCKED_PARTS = {".obsidian", "__MACOSX"}
BLOCKED_SUFFIXES = {".exe", ".dll", ".dylib", ".so", ".bat", ".cmd"}

def safe_path(path: Path, root: Path) -> PurePosixPath:
    rel = PurePosixPath(path.relative_to(root).as_posix())
    if rel.is_absolute() or "\\" in rel.as_posix() or ".." in rel.parts or any(part in BLOCKED_PARTS for part in rel.parts):
        raise ValueError(f"Unsafe Vault path: {rel}")
    if path.suffix.lower() in BLOCKED_SUFFIXES:
        raise ValueError(f"Executable files are not allowed: {rel}")
    return rel

def render_guide(template: Path, vault_name: str) -> str:
    return template.read_text(encoding="utf-8").replace("{{VAULT_NAME}}", vault_name)

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("staging", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--vault-name", required=True)
    parser.add_argument("--part", help="Two-digit part number for a resumable project volume")
    parser.add_argument("--assets-dir", type=Path, default=Path(__file__).resolve().parent.parent / "assets")
    args = parser.parse_args()
    source, output = args.staging.resolve(), args.output.resolve()
    vault_name = args.vault_name.strip().strip("/\\")
    if (
        not source.is_dir() or not vault_name or vault_name in {".", ".."}
        or any(character in vault_name for character in "/\\:")
        or output.suffix.lower() != ".zip" or source in output.parents
    ):
        parser.error("Provide a staging directory, a single Vault folder name, and a .zip output outside staging")
    if args.part is not None and not re.fullmatch(r"[0-9]{2}", args.part):
        parser.error("--part must be a two-digit number")
    suffix = f"-Part{args.part}" if args.part is not None else ""
    manifest = Path("00-Home") / f"Source Files{suffix}.json"
    for path in source.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Symbolic links are not allowed in Vaults: {path.relative_to(source)}")
        safe_path(path, source)

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".ew-vault-", dir=output.parent) as temporary:
        vault = Path(temporary) / vault_name
        shutil.copytree(source, vault)
        guides = {
            "README-START-HERE.md": args.assets_dir / "README-START-HERE.md",
            "使用說明-請先閱讀.md": args.assets_dir / "使用說明-請先閱讀.md",
            "分卷ZIP安裝與合併說明.md": args.assets_dir / "分卷ZIP安裝與合併說明-template.md",
        }
        for filename, template in guides.items():
            (vault / filename).write_text(render_guide(template, vault_name), encoding="utf-8")
        validate_source_files(vault, vault / manifest)
        pending = Path(temporary) / "package.zip"
        with zipfile.ZipFile(pending, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(vault.rglob("*")):
                if path.is_file():
                    archive.write(path, PurePosixPath(vault_name) / safe_path(path, vault))
        with zipfile.ZipFile(pending) as archive:
            bad, names = archive.testzip(), archive.namelist()
            if bad:
                raise ValueError(f"ZIP integrity check failed: {bad}")
            for guide in guides:
                if f"{vault_name}/{guide}" not in names:
                    raise ValueError(f"Required ZIP guide is missing: {guide}")
        os.replace(pending, output)
        print(f"Built {output} with {len(names)} files")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
