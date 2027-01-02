import base64,hashlib,json,resource,signal,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1")
out=root/"inverse-transport-v1";out.mkdir()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
raw=(root/"result-v1/COMPLETE_SOURCE_INVERSE.json").read_bytes();packed=(root/"result-v1/COMPLETE_SOURCE_INVERSE.json.zlib").read_bytes()
assert pin(raw)=={"bytes":1699578,"sha256":"a2ba02b77164057d6cccd3ad4d11592715a2dfe1da74d32897d637904aeafe38","git_blob_sha":"7e7c4e69f9fae56c1cbcbabdef15b2b630ecd4ca"}
assert pin(packed)=={"bytes":251068,"sha256":"42f841127d37dc5cb73778732a405cbfb65eeba040d5c569f49e5ba58eeeb98e","git_blob_sha":"593c2b96ba6bff8e9c3b00266f75a95155320af9"}
d=zlib.decompressobj();got=d.decompress(packed)+d.flush();assert got==raw and d.eof and not d.unused_data and not d.unconsumed_tail
rows=[]
for i,off in enumerate(range(0,len(packed),32768)):
 chunk=packed[off:off+32768]
 part={"schema":"heptatorch.exact-zlib-transport-part.v1","index":i,"offset":off,"decoded":pin(chunk),"data_base64":base64.b64encode(chunk).decode()}
 body=(json.dumps(part,sort_keys=True,separators=(",",":"))+"\n").encode();p=out/("part-%04d.json"%i)
 with p.open("xb")as f:assert f.write(body)==len(body)
 assert p.read_bytes()==body
 rows.append({"path":p.name,**pin(body),"index":i,"offset":off,"decoded":pin(chunk)})
index={"schema":"heptatorch.lowp-contiguous.clone-view.complete-source-inverse-transport.v1","whole_decoded_json":pin(raw),"whole_zlib":pin(packed),"parts":rows,"complete_raw_zlib_EOF_inverse":True,"source_relation_schema":json.loads(raw)["schema"]}
b=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode();p=out/"INDEX.json";p.write_bytes(b);assert p.read_bytes()==b
print(json.dumps({"path":str(p),"pin":pin(b),"parts":len(rows),"whole_json":pin(raw),"whole_zlib":pin(packed)}))
