import base64,hashlib,json,zlib
from pathlib import Path
R=Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/parent")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
a=(R/"aggregate.hepta.gz.b64").read_bytes();assert pin(a)=={"bytes":2393917,"sha256":"7852ed62f4c07cd42d72a3c4fa40999ba359b9f22779a076596766dadded5eb8"}
g=base64.b64decode(a[:-1],validate=True);assert base64.b64encode(g)+b"\n"==a
p={"bytes":11141987,"sha256":"41f7d49868a11e139b138c82c827042f8264b236e294b5736eea66a0f362850c"}
d=zlib.decompressobj(31);raw=d.decompress(g,p["bytes"]+1);assert d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"" and pin(raw)==p
with (R/"aggregate.hepta").open("xb") as f:f.write(raw)
assert (R/"aggregate.hepta").read_bytes()==raw
print(json.dumps(dict(status="PASS_WHOLE_ORIGINAL_41F7_PARENT_ARCHIVE_RESTORED",archive=pin(a),gzip=pin(g),source=pin(raw))))
