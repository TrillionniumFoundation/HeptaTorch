import base64,gzip,hashlib,json,sys,zlib
from pathlib import Path
p=Path("/dev/shm/heptatorch-ng6-singlelinear3400-r156-v1/h-cold-input/packet.json");raw=p.read_bytes()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
assert len(raw)==1576840 and hashlib.sha256(raw).hexdigest()=="cf22ec2ad781810a429ea2392803afdbb3cd616bf3b92ae7b211f62eb4e6ac8f"
g=gzip.compress(raw,compresslevel=9,mtime=0);d=zlib.decompressobj(31);out=d.decompress(g,len(raw)+1);assert not d.unconsumed_tail;out+=d.flush()
assert d.eof and not d.unused_data and not d.unconsumed_tail and out==raw
q=p.with_suffix(".json.gz")
with q.open("xb") as f:f.write(g)
assert q.read_bytes()==g
print(json.dumps(dict(packet=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),gzip=dict(bytes=len(g),sha256=hashlib.sha256(g).hexdigest()),data_base64=base64.b64encode(g).decode())))
