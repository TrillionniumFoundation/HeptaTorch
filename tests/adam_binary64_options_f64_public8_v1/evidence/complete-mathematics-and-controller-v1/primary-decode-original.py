import base64,hashlib,json,zlib
from pathlib import Path
root=Path("/run/heptatorch-optimizer-f64-workbench-v4")
compressed=base64.b64decode((root/"wide8-reference-mathematics.json.gz.b64").read_text().strip(),validate=True)
assert len(compressed)==39899 and hashlib.sha256(compressed).hexdigest()=="a51ee66550b3561be12120ceadbae3dedd88ee5520bc809b9debe56d436ef36a"
decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(compressed)+decoder.flush()
assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
assert len(raw)==1190549 and hashlib.sha256(raw).hexdigest()=="e1ce9aff8448712bd1fd7690b2049d91a1c6423c4baddd84e17efcaf318353eb"
data=json.loads(raw);plan=json.loads((root/"wide8-reference-source-v1/cases.json").read_bytes())
assert data["status"]=="OBSERVED_FIXED_TORCH_ADAM_BINARY64_OPTIONS_F64_PUBLIC8" and data["cases"]==8 and data["cycles"]==64 and data["snapshots"]==1552
assert len(data["rows"])==8 and all(row["spec"]==wanted and row["snapshot_count"]==wanted["expected_snapshot_count"] for row,wanted in zip(data["rows"],plan["cases"],strict=True))
out=root/"wide8-complete-fixed-reference-report.json"
with out.open("xb") as f:f.write(raw)
out.chmod(0o644)
print(json.dumps(dict(status="PASS_FULL_ORIGINAL_WIDE8_REFERENCE_BYTES_AND_FROZEN_PLAN",path=str(out),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),cases=8,cycles=64,snapshots=1552,original_reference_resampled=False)))
