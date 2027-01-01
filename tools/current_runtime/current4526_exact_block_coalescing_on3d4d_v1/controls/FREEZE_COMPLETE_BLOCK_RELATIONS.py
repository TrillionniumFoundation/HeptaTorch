"""Preserve both exact coalescing relations and recheck all113 actual source files."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/block-coalescing-on3d4d-v1")
FIXED={
 "source":{"path":"actual-v1/COMPLETE_SOURCE_RELATION.json.zlib","compressed":(356155,"cf3b9c122e9dd330bd1a60576503ca3638b75fcce9f4884970dcaccce6c4658f"),"decoded":(2403208,"84f4034bcf8a4b3c8ee67e69aafad47635820b617e22400d4a38720f207830ce")},
 "census":{"path":"census-v1/COMPLETE_CENSUS.json.zlib","compressed":(343689,"4f32bad9f74ef29dd888754721fefb07e17b3b4c0f9620380bd93d6a473a55e2"),"decoded":(2245480,"fb7117af1b8fc559de4d2ee95ffefedb079aaf346fe4a455f8973ad99a3f1dc5")}}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def simple(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def same(b,p):return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 rr=(ROOT/"actual-v1/REPORT.json").read_bytes()
 assert same(rr,(171470,"c4e4d8cc2a71359a83df1340d2d147dfb513db8e1503367fa23aa3a2c1c27f65"))
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4526_EXACT_BLOCK_BISIMULATION_SOURCE_ONLY"
 rows=r["all113_files"];assert len(rows)==len({q["path"]for q in rows})==113
 package=ROOT/"actual-v1/package"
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
 transport={"schema":"heptatorch.fixedfdee6a3e.complete-source-and-census-transport.v1","status":"PASS",
  "objects":objects,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":sum(len(o["parts"])for o in objects),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
