"""Preserve both exact coalescing relations and recheck all113 actual source files."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/single-predecessor-regions-v1")
FIXED={
 "source":{"path":"actual-v1/COMPLETE_SOURCE_RELATION.json.zlib","compressed":(1014449,"433cdc9f8e97a16cdbe8c5a9558a7050b16e0922a135ad1d46ef05d7d0df863c"),"decoded":(9294534,"674176ae8f5b5b30abaf0866c5097a864dd92aaab58ba6a878018651d89377d5")},
 "census":{"path":"census-v1/COMPLETE_CENSUS.json.zlib","compressed":(980051,"c996f2fd7a5ba5d66d50bdca98efea7e8040802d9fffbb2ac228aecebc2f7485"),"decoded":(9087562,"0871e9252c0f8da59538a4aa268be98946b46aef767c378ee4bbe6736bdc9305")}}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def simple(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def same(b,p):return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 rr=(ROOT/"actual-v1/REPORT.json").read_bytes()
 assert same(rr,(173263,"c2fcf5a1de1a403ef7170751aeed92512118c6218557ea1c3bf24579e33db121"))
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4539_FINITE_REGION_FUSION_SOURCE_ONLY"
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
 transport={"schema":"heptatorch.fixed06b6545a.complete-source-and-census-transport.v1","status":"PASS",
  "objects":objects,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":sum(len(o["parts"])for o in objects),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
