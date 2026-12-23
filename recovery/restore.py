#!/usr/bin/env python3
"""Reassemble the complete private Git backup without executing any addon code."""
import hashlib
import os
from pathlib import Path

root = Path(__file__).resolve().parent
out = Path.cwd() / "gunaddon-main.bundle"
if out.exists():
    raise SystemExit(f"Already exists: {out}. Move it or remove it yourself first.")
temp = out.with_name(out.name + ".partial")
whole = hashlib.sha256()
try:
    count = 0
    with temp.open("xb") as dest:
        for line in (root / "PARTS.sha256").read_text(encoding="ascii").splitlines():
            digest, name = line.split("  ", 1)
            if not name.startswith("gunaddon.bundle.") or not name.rsplit(".", 1)[-1].isdigit() or Path(name).name != name:
                raise ValueError("Invalid part name")
            part = hashlib.sha256()
            with (root / name).open("rb") as src:
                for b in iter(lambda: src.read(1024 * 1024), b""):
                    whole.update(b)
                    part.update(b)
                    dest.write(b)
            if part.hexdigest() != digest:
                raise ValueError(f"Checksum failed for {name}")
            count += 1
    if count != 35 or whole.hexdigest() != "717e5de2607ef64fd3f921c5d7f835a510d98858de6789a33f37e5a6aa780d06":
        raise ValueError("Incomplete or damaged bundle")
    os.rename(temp, out)
except Exception:
    print("Failed. If a partial file was written, remove it yourself before retrying.")
    raise
print(f"Verified: {out}\nRestore with: git clone gunaddon-main.bundle gunaddon-restored")
