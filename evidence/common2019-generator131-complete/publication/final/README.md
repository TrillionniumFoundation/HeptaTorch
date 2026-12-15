# Complete Generator131 publication proof

`proof.json.gz` is a lossless JSON container for 346 complete files, including both publisher reports, manifests, H requests/launches/terminal authorities, and all 324 Git stdout/stderr files. Each `captured_files` record contains the full base64 bytes plus its exact byte count and SHA-256. It is not a digest-only substitute for the streams.

The producer actually re-read all 69 published source files, verified their whole SHA-256 and Git blob identities, consumed every publisher step and stream, and verified unchanged shared HEAD/index. Its actual H authority is preserved beside this file. `receipt.json` binds the complete compressed and uncompressed bytes. The gzip Git blob is `a9c555e2c5db98f2d5623aa240fd9f6880d49ade`.

To inspect a retained file using Python's standard library:

```python
import base64, gzip, hashlib, json
from pathlib import Path
root = Path("evidence/common2019-generator131-complete/publication/final")
receipt = json.loads((root / "receipt.json").read_bytes())
packed = (root / "proof.json.gz").read_bytes()
assert len(packed) == receipt["gzip"]["bytes"]
assert hashlib.sha256(packed).hexdigest() == receipt["gzip"]["sha256"]
raw = gzip.decompress(packed)
assert len(raw) == receipt["uncompressed"]["bytes"]
assert hashlib.sha256(raw).hexdigest() == receipt["uncompressed"]["sha256"]
proof = json.loads(raw)
for name, item in proof["captured_files"].items():
    data = base64.b64decode(item["base64"], validate=True)
    assert len(data) == item["bytes"]
    assert hashlib.sha256(data).hexdigest() == item["sha256"]
print(proof["commit"], proof["git_commands"], proof["git_streams"])
```

This publication verification does not execute native numerical tests. Their separate complete qualification and all original failures are retained in the surrounding archive and reports.
