"""Preserve all three complete census/source relations and recheck exact new113 files."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/control-flow-compression-on502-v1")
FIXED={
 "source": {
  "path": "actual-v1/COMPLETE_SOURCE_RELATION.json.zlib",
  "compressed": [
   442384,
   "897eba25bb0e49ab1bd1bcd3297015aaaf70c2e73ad7c9ee16662949a5b29b5c"
  ],
  "decoded": [
   3897983,
   "b11d092625e136f3749e65ad107d8c7c754182030c3452ac88cfbb8dc4bcf5cd"
  ]
 },
 "census": {
  "path": "census-v1/COMPLETE_CENSUS.json.zlib",
  "compressed": [
   420231,
   "8fe32347f37464f59c4495c79b7f866efff959abff838500f5b7e021df9a72f3"
  ],
  "decoded": [
   3719446,
   "a633571b1a1f75ea4ed870aab6436c3c7a9c358c326edc6d19a9bf0df4dbcb10"
  ]
 },
 "preliminary_branch_census": {
  "path": "/workspace/library-files/heptatorch-execution-cp175/source/identical-branch-edges-v1/census-v1/COMPLETE_CENSUS.json.zlib",
  "compressed": [
   351023,
   "213cef86b798cafb0658dfcba88a708effa3aaa9fd53163e6765175e024dfe93"
  ],
  "decoded": [
   2622550,
   "cc18f713f6d3b2795aa0cbaf974379c025749f22cbdcbd9e603ccec4731801bd"
  ]
 }
}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def simple(b):return {k:pin(b)[k]for k in("bytes","sha256")}
def same(b,p):return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 rr=(ROOT/"actual-v1/REPORT.json").read_bytes()
 assert same(rr,(182209,"e1f41990c0e7e03d51e134e6b21aedb25d3660546ae3a40ee5c8f54c4604a58c"))
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4540_CONTROL_FLOW_COMPRESSION_SOURCE_ONLY"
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
  objects.append({"role":role,"original_path":str(ROOT/w["path"]),"compressed":pin(z),"decoded":pin(raw),
    "parts":parts,"exact_decoded_cap":len(raw),"whole_zlib_EOF":True})
 transport={"schema":"heptatorch.fixed17e5f647.complete-source-and-census-transport.v1","status":"PASS",
  "objects":objects,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":sum(len(o["parts"])for o in objects),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
