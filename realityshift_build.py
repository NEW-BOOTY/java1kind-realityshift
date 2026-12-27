# Copyright © 2026 Devin B. Royal. All Rights Reserved.
"""Minimal, dependency-free PEP 517 backend for REALITYSHIFT.

Implements wheel and source-distribution builds using the Python standard library.
"""
from __future__ import annotations

import base64
import csv
import hashlib
import io
import os
import tarfile
import zipfile
from pathlib import Path

NAME = "java1kind_realityshift"
VERSION = "1.0.1"
DIST_INFO = f"{NAME}-{VERSION}.dist-info"
ROOT = Path(__file__).resolve().parent

def get_requires_for_build_wheel(config_settings=None):
    return []

def get_requires_for_build_sdist(config_settings=None):
    return []

def _record_digest(data: bytes) -> str:
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode("ascii")
    return "sha256=" + digest

def _package_files():
    package = ROOT / "src" / "realityshift"
    return [(p.relative_to(package).as_posix(), p.read_bytes()) for p in sorted(package.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]

def build_wheel(wheel_directory, config_settings=None, metadata_directory=None):
    filename = f"{NAME}-{VERSION}-py3-none-any.whl"
    out = Path(wheel_directory); out.mkdir(parents=True, exist_ok=True)
    rows=[]
    with zipfile.ZipFile(out / filename, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for relative, data in _package_files():
            arc = "realityshift/" + relative
            zf.writestr(arc, data)
            rows.append((arc, _record_digest(data), str(len(data))))
        metadata = ("Metadata-Version: 2.1\nName: java1kind-realityshift\nVersion: 1.0.1\n"
                    "Summary: Local-first interactive software contract laboratory\n"
                    "Requires-Python: >=3.12\nAuthor: Devin Benard Royal\n\n").encode()
        wheel = b"Wheel-Version: 1.0\nGenerator: realityshift_build\nRoot-Is-Purelib: true\nTag: py3-none-any\n"
        entries = {
            f"{DIST_INFO}/METADATA": metadata,
            f"{DIST_INFO}/WHEEL": wheel,
            f"{DIST_INFO}/entry_points.txt": b"[console_scripts]\nrealityshift = realityshift.cli:main\n",
        }
        for name, data in entries.items():
            zf.writestr(name, data); rows.append((name, _record_digest(data), str(len(data))))
        record_path = f"{DIST_INFO}/RECORD"
        buf=io.StringIO(newline="")
        writer=csv.writer(buf,lineterminator="\n")
        writer.writerows(rows); writer.writerow((record_path, "", ""))
        zf.writestr(record_path, buf.getvalue().encode())
    return filename

def build_sdist(sdist_directory, config_settings=None):
    filename = f"{NAME}-{VERSION}.tar.gz"
    out=Path(sdist_directory); out.mkdir(parents=True, exist_ok=True)
    excluded={".git", ".venv", "venv", "dist", "build", "__pycache__", ".realityshift"}
    excluded_files={"deployment-readiness.json", "build-manifest.json"}  # generated; excluded to avoid self-referential hashes
    files=[]
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file(): continue
        rel=path.relative_to(ROOT)
        if any(part in excluded for part in rel.parts) or rel.as_posix() in excluded_files or path.suffix in {".pyc", ".log", ".db"}: continue
        files.append((rel.as_posix(), path.read_bytes()))
    target=out/filename
    with target.open("wb") as raw:
        import gzip
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w|", format=tarfile.PAX_FORMAT) as tf:
                for name,data in files:
                    info=tarfile.TarInfo(f"{NAME}-{VERSION}/{name}")
                    info.size=len(data); info.mode=0o644; info.mtime=0
                    tf.addfile(info, io.BytesIO(data))
    return filename
# Copyright © 2026 Devin B. Royal. All Rights Reserved.
