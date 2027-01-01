"""Bind the exact49ca source candidate and preserve its complete relation."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/guarded-fixed-scalar-combination-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 actual=ROOT/"actual-v2";rr=(actual/"REPORT.json").read_bytes()
 assert len(rr)==176005 and hashlib.sha256(rr).hexdigest()=="048aaebc14aa563588ed056befe86c09cb7144adce39a9980151780061bb45eb"
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4525_GUARDED_FIXED89_SOURCE_ONLY"
 z=(actual/"COMPLETE_SOURCE_RELATION.json.zlib").read_bytes()
 assert len(z)==983173 and hashlib.sha256(z).hexdigest()=="e9c9f9b40a5da193fab0d143f604af1afd66f25fbffabd4f3a04ff535316434d"
 d=zlib.decompressobj();raw=d.decompress(z,9489435)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==9489434
 assert hashlib.sha256(raw).hexdigest()=="3358258157421b2c90a8540c475ff0ae3b8c411f3b30742f737738914f40d1b7"
 rows=r["all113_files"];assert len(rows)==113 and len({q["path"]for q in rows})==113
 assert {str(p.relative_to(actual/"package"))for p in(actual/"package").rglob("*")if p.is_file()}=={q["path"]for q in rows}
 for row in rows:
  p=actual/"package"/row["path"];assert not p.is_symlink();b=p.read_bytes()
  assert {k:pin(b)[k]for k in("bytes","sha256")}==row["after"]
 parts=[]
 for i,off in enumerate(range(0,len(z),65536)):
  b=z[off:off+65536];name="part-%03d.json"%i
  carrier=enc({"schema":"heptatorch.exact.binary-part.v1","offset":off,"part_bytes":len(b),"part_sha256":hashlib.sha256(b).hexdigest(),"base64":base64.b64encode(b).decode()})
  (out/name).write_bytes(carrier);assert(out/name).read_bytes()==carrier
  parts.append({"name":name,"offset":off,"raw":pin(b),"carrier":pin(carrier)})
 transport={"schema":"heptatorch.fixed49ca.complete-source-relation-transport.v1","status":"PASS",
  "compressed":pin(z),"decoded":pin(raw),"parts":parts,"exact_decoded_cap":9489434,
  "whole_zlib_EOF":True,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"raw_native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":len(parts),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
