# Complete combined Half arithmetic evidence

This directory stores the exact `combined1877-half-actual.tar.xz` as seven ordered parts. The complete archive is 50821640 bytes with SHA-256 `286595cb38f3ca3fe5e5341e35056202cf24ac4685b79d5751f5285059d6c765`. Six parts are 8 MiB; the final part contains 489,992 bytes.

`parts.json` lists every part's byte count, SHA-256, and Git blob identity. The complete original-file manifest is preserved losslessly as `originals.json.xz`; its uncompressed SHA-256 is `a1b92c9ca643abb1a2bf99d885d433e518995a9c7c8243bbce9f32f1884845c0` (18907508 bytes). The archive itself also contains that complete manifest as `originals.json`.

The archive retains 30,913 original files totaling 232,971,810 bytes: both actual 1877-function cold builds, the complete actual Torch Half reference and private file inventories, native matrix, controls, both physical replays, process records, and the first SIGKILL attempt whose cause remains unknown. It does not contain the entire private Python installation. It does not establish a full PyTorch rewrite.

Run the following from this directory to verify every part and create a new complete archive. It refuses to overwrite an existing archive.

```python
import hashlib, json
from pathlib import Path

root = Path(".")
index = json.loads((root / "parts.json").read_text())
whole = hashlib.sha256()
count = 0
with (root / index["archive_name"]).open("xb") as output:
    for part in index["parts"]:
        data = (root / part["name"]).read_bytes()
        assert len(data) == part["bytes"]
        assert hashlib.sha256(data).hexdigest() == part["sha256"]
        assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == part["git_blob_sha1"]
        output.write(data)
        whole.update(data)
        count += len(data)
assert count == index["archive_bytes"]
assert whole.hexdigest() == index["archive_sha256"]
```

Local archive readback rehashed every captured member and checked that the original files did not change during packing. Each uploaded Git blob's returned SHA must equal the locally calculated Git identity. Retained or reconstructed copies are not additional native executions or independent cold builds.

