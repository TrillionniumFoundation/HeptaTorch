import base64,hashlib,json,resource,signal,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1");OUT=R/"postbackward-complete-proof-carrier-v1";OUT.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def put(p,b):
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
started=time.monotonic();cpu=time.process_time();rows=[]
for label,folder in(("edff","postbackward-audit-repair-v1"),("d29","postbackward-audit-on-dc48-v1")):
 root=R/folder/"result-v1";rp=(root/"REPORT.json").read_bytes();report=json.loads(rp)
 assert report["status"]=="PASS_COMPLETE113_CONSTRUCTION_AND_ORIGINAL64_SOURCE"
 raw=(root/"COMPLETE_SOURCE_INVERSE.json").read_bytes();packed=(root/"COMPLETE_SOURCE_INVERSE.json.zlib").read_bytes()
 assert pin(raw)==report["complete_relation"]and pin(packed)==report["complete_relation_zlib"]
 d=zlib.decompressobj();decoded=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and decoded==raw
 parts=[]
 for serial,at in enumerate(range(0,len(packed),32768)):
  b=packed[at:at+32768];name="%s-PART-%03d.b64"%(label,serial);text=base64.b64encode(b)+b"\n"
  parts.append(dict(serial=serial,offset=at,decoded=pin(b),transport=put(OUT/name,text)))
 index=(root/"INDEX113.json").read_bytes();indexrow=put(OUT/(label+"-INDEX113.json"),index)
 rows.append(dict(label=label,source=str(root/"COMPLETE_SOURCE_INVERSE.json"),complete=pin(raw),compressed=pin(packed),all_original_parts_reassembled_equal=True,parts=parts,index113=indexrow,source_REPORT=dict(path=str(root/"REPORT.json"),content=pin(rp))))
 index=json.loads(index);assert len(index["files"])==113
result=dict(schema="heptatorch.lowp-contiguous.complete-source-proof-carrier.v1",status="PASS_TWO_COMPLETE_ORIGINAL_INVERSES_AND113_INDEXES",sources=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,no_native_or_VM_execution=True)
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();p=put(OUT/"INDEX.json",b)
print(json.dumps(dict(index=p,parts=sum(len(x["parts"])for x in rows),source_json_bytes=sum(x["complete"]["bytes"]for x in rows),compressed_bytes=sum(x["compressed"]["bytes"]for x in rows),CPU_seconds=result["CPU_seconds"],wall_seconds=result["wall_seconds"])))
