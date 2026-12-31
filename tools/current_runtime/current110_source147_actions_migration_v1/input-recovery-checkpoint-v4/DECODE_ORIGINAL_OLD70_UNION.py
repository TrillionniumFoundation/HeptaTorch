import base64,hashlib,json,resource,signal,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
r=Path("/tmp/heptatorch-source147-archive-recovery-v4");b=(r/"ORIGINAL_OLD70_UNION_CARRIER.json").read_bytes()
assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()=="4590402ed577e3ab071f018facc93a06bfe8c2c5"
e=json.loads(b);c=base64.b64decode(e["data_base64"],validate=True);assert base64.b64encode(c).decode()==e["data_base64"]
assert len(c)==e["compressed"]["bytes"]and hashlib.sha256(c).hexdigest()==e["compressed"]["sha256"]
z=zlib.decompressobj();d=z.decompress(c,e["decoded"]["bytes"]+1);assert z.eof and not z.unused_data and not z.unconsumed_tail and len(d)==e["decoded"]["bytes"]and hashlib.sha256(d).hexdigest()==e["decoded"]["sha256"]
out=r/"old70-union-carrier-decoded-v1";out.mkdir(exist_ok=False);(out/"COMPLETE_DECODED.json").write_bytes(d);(out/"COMPLETE_ORIGINAL.zlib").write_bytes(c)
v=json.loads(d);report={"schema":"heptatorch.source147.original-old70-union-carrier-read.v1","status":"PASS","carrier":{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":"4590402ed577e3ab071f018facc93a06bfe8c2c5"},"compressed":e["compressed"],"decoded":e["decoded"],"strict_zlib_EOF":True,"complete_keys":list(v),"top_types":{k:{"kind":type(x).__name__,"length":len(x)if isinstance(x,(dict,list,str))else None}for k,x in v.items()},"SOURCE_executed":False,"full_SOURCE_admission":None};(out/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True))
