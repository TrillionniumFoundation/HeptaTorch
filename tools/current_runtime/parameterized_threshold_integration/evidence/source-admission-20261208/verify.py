#!/usr/bin/env python3
"""Read the complete source-only report; this never executes native or Torch."""
import base64,hashlib,json,lzma
from pathlib import Path
P=Path(__file__).resolve().parent
s=json.loads((P/"summary.json").read_bytes());b=s["complete_report"]
raw64=(P/b["encoded_path"]).read_bytes()
assert len(raw64)==b["encoded_bytes"] and hashlib.sha256(raw64).hexdigest()==b["encoded_sha256"]
xz=base64.b64decode(raw64,validate=True)
assert len(xz)==b["xz_bytes"] and hashlib.sha256(xz).hexdigest()==b["xz_sha256"]
dec=lzma.LZMADecompressor();raw=dec.decompress(xz)
assert dec.eof and dec.unused_data==b""
assert len(raw)==b["bytes"] and hashlib.sha256(raw).hexdigest()==b["sha256"]
d=json.loads(raw)
assert d["status"]==s["status"]=="SOURCE_CHECKED_NATIVE_NOT_RUN"
assert d["source_sha256"]==s["source_sha256"] and d["functions"]==s["functions"]==938
assert d["native_execution_performed"] is s["native_execution_performed"] is False
assert d["original32_source_controls_preserved"] is True
assert d["threshold_component_source_controls"]["controls"]==454
assert (len(d["integration_rejections"]),len(d["owner_successor_rejections"]),len(d["source_inverse_rejections"]))==(12,6,8)
t=json.loads((P/"terminal-status.json").read_bytes())
assert t["state"]=="succeeded" and t["exit_code"]==0
assert t["output_complete"] is t["output_durable"] is True and not t["timed_out"]
assert "launch_nonce" not in t
print(json.dumps(dict(status="PASS_SOURCE_EVIDENCE_READBACK",source_sha256=s["source_sha256"],native_execution_performed=False)))
