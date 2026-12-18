#!/usr/bin/env python3
"""Restore the complete pinned capture and original source report for review."""
import gzip,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={"source-preflight.json.gz":{"bytes":38461,"sha256":"e89300a5a815c8d5ecf2881c7ea2baf76335e51b702d74ff5a73259ff1a65fb4","raw_bytes":782340,"raw_sha256":"c9a18e35cd6c19c04155d16641d48363cb462f98044e3ab0ebed61a6818bd257"},"captured-constructor-closure.json.gz":{"bytes":53156,"sha256":"7ddaa4f78fb21243b7c05e2347a29d1c8410dcee664ddd3d190899d23e00a226","raw_bytes":310308,"raw_sha256":"ce35c2627bf2e3787085a9cbc6aea71ba59acf0aa540d51ea619634dbe5cdc97"}}
for name,pin in PINS.items():
    packed=(HERE/name).read_bytes()
    assert len(packed)==pin["bytes"] and hashlib.sha256(packed).hexdigest()==pin["sha256"]
    raw=gzip.decompress(packed)
    assert len(raw)==pin["raw_bytes"] and hashlib.sha256(raw).hexdigest()==pin["raw_sha256"]
    if name=="source-preflight.json.gz":
        continue  # The original full report remains preserved in its pinned gzip.
    target=HERE/name[:-3]
    if target.exists():
        assert target.read_bytes()==raw
    else:
        with target.open("xb") as stream:stream.write(raw)
print("PASS complete two pinned gzip payloads; capture restored, original report retained")
