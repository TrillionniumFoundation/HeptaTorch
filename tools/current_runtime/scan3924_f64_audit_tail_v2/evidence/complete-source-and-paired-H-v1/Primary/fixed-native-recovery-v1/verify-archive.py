"""Verify all frozen archive bytes before recovering fixed native build inputs."""
from pathlib import Path
import base64,gzip,hashlib,io,json,tarfile
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
index_raw=(HERE/"archive-index.json").read_bytes()
assert pin(index_raw)==dict(bytes=624246,sha256="12a9b005742ec970d40e727ff82811cf85ca2964344259a67d6673db59cd69f3")
index=json.loads(index_raw); chunks=[]
for p in index["parts"]:
    encoded=(HERE/p["path"]).read_bytes()
    assert pin(encoded)==p["encoded"],"entire encoded part "+p["path"]
    raw=base64.b64decode(encoded.strip(),validate=True)
    assert pin(raw)==p["raw"] and p["offset"]==sum(map(len,chunks)),"complete raw part "+p["path"]
    chunks.append(raw)
archive=b"".join(chunks)
assert pin(archive)==index["archive"],"whole gzip archive"
uncompressed=gzip.decompress(archive)
assert pin(uncompressed)==index["uncompressed"],"whole uncompressed archive"
with (HERE/"archive.gz").open("xb") as stream:stream.write(archive)
with (HERE/"archive.raw").open("xb") as stream:stream.write(uncompressed)
print(json.dumps(dict(status="PASS_ALL57_PARTS_AND_COMPLETE_COMPRESSED_UNCOMPRESSED_ARCHIVE",archive=pin(archive),uncompressed=pin(uncompressed),head=uncompressed[:1400].decode(errors="replace")),sort_keys=True),flush=True)

