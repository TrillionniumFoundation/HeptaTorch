"""Preserve the complete d964 nonunit24 chain and recheck all113 actual source files."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/fixed-nonunit24-chain-on-d964-v1")
FIXED={
 "source":{"path":"actual-v2/COMPLETE_SOURCE_RELATION.json.zlib","compressed":(4028800,"8e5c98eee36befbbb579b0a6a882524edc1bfb619f4e72f0e0a114e8f5562c0c"),"decoded":(46754049,"92e2fd05aeb099a774fe8ed0bc49a848b1cd4b0d666c3e324e31063471848e78")}}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def simple(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def same(b,p):return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 rr=(ROOT/"actual-v2/REPORT.json").read_bytes()
 assert same(rr,(190989,"b439fbb0375d30c1586dbb96d208f8dac7bc90321b20e08a2fa21b439b187700"))
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4539_FIXED_NONUNIT24_CHAIN_SOURCE_ONLY"
 rows=r["all113_files"];assert len(rows)==len({q["path"]for q in rows})==113
 package=ROOT/"actual-v2/package"
 assert {str(p.relative_to(package))for p in package.rglob("*")if p.is_file()}=={q["path"]for q in rows}
 for row in rows:
  p=package/row["path"];assert not p.is_symlink();assert simple(p.read_bytes())==row["after"]
 objects=[]
 for role,w in sorted(FIXED.items()):
  z=(ROOT/w["path"]).read_bytes();assert same(z,w["compressed"])
  d=zlib.decompressobj();raw=d.decompress(z,w["decoded"][0]+1)
  assert d.eof and not d.unused_data and not d.unconsumed_tail and same(raw,w["decoded"])
  json.loads(raw);parts=[];folder=out/role;folder.mkdir()
  for i,off in enumerate(range(0,len(z),65536)):
   b=z[off:off+65536];name="part-%03d.json"%i
   carrier=enc({"schema":"heptatorch.exact.binary-part.v1","offset":off,"part_bytes":len(b),"part_sha256":hashlib.sha256(b).hexdigest(),"base64":base64.b64encode(b).decode()})
   (folder/name).write_bytes(carrier);assert(folder/name).read_bytes()==carrier
   parts.append({"name":role+"/"+name,"offset":off,"raw":pin(b),"carrier":pin(carrier)})
  objects.append({"role":role,"original_relative_path":w["path"],"compressed":pin(z),"decoded":pin(raw),
    "parts":parts,"exact_decoded_cap":len(raw),"whole_zlib_EOF":True})
 transport={"schema":"heptatorch.fixedd26d7869.complete-source-transport.v1","status":"PASS",
  "objects":objects,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":sum(len(o["parts"])for o in objects),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
