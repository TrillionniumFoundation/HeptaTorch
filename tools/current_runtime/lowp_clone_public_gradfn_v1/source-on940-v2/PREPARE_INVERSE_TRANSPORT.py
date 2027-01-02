import base64,hashlib,json,resource,signal,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
r=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/lowp-clone-public-gradfn-v1/result-on-940-v1")
out=r/"inverse-transport-v1";out.mkdir()
b=(r/"COMPLETE_SOURCE_INVERSE.json.zlib").read_bytes();raw=(r/"COMPLETE_SOURCE_INVERSE.json").read_bytes()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
assert len(b)==378460 and hashlib.sha256(b).hexdigest()=="8376228ec6615e2eee6aa7a485ceeccd69c724b8f98a4090bb8289e047d69826"
assert len(raw)==2076457 and hashlib.sha256(raw).hexdigest()=="992750c079cf7802275ac86b164b0e80c1455e4ef9e00e1d304f864c1dac2513"
d=zlib.decompressobj();assert d.decompress(b)+d.flush()==raw and d.eof and not d.unused_data and not d.unconsumed_tail
rows=[]
for i,at in enumerate(range(0,len(b),32768)):
 part=b[at:at+32768];text=base64.b64encode(part)+b"\n";name="PART%03d.b64"%i
 (out/name).write_bytes(text);assert(out/name).read_bytes()==text
 rows.append({"path":str(out/name),"decoded":pin(part),"text":pin(text)})
index={"schema":"heptatorch.complete-source-inverse.zlib.base64.v1","source":pin(raw),"zlib":pin(b),"parts":rows,"full_actual_zlib_EOF_equal":True,"native_or_VM_execution":False}
data=(json.dumps(index,sort_keys=True,indent=2)+"\n").encode();(out/"INDEX.json").write_bytes(data)
assert(out/"INDEX.json").read_bytes()==data
print(json.dumps({"status":"PASS_COMPLETE_TRANSPORT","index":pin(data),"parts":len(rows),"source":pin(raw),"zlib":pin(b)}))
