import base64,gzip,hashlib,json,sys,zlib
from pathlib import Path
p=Path("/dev/shm/heptatorch-ng6-singlelinear160-reference-launch-r156-v1/packet.json");raw=p.read_bytes()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(raw)==933757 and hashlib.sha256(raw).hexdigest()=="2ff030d7951fb86839f20f26e359ab8883c4be75caa53c9ebb538763873b492c"
g=gzip.compress(raw,compresslevel=9,mtime=0);d=zlib.decompressobj(31);out=d.decompress(g,len(raw)+1);assert not d.unconsumed_tail;out+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and out==raw
q=p.with_suffix(".json.gz")
with q.open("xb") as f:f.write(g)
assert q.read_bytes()==g
print(json.dumps(dict(packet=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),gzip=dict(bytes=len(g),sha256=hashlib.sha256(g).hexdigest()),data_base64=base64.b64encode(g).decode())))
