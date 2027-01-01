"""Bind the exact21209 source candidate and preserve its complete relation."""
import base64,hashlib,json,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/source/dead-forward-parameters-on75f-v1")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 out=ROOT/"fixed-source-transport-v1";out.mkdir(parents=True,exist_ok=False)
 actual=ROOT/"actual-v1";rr=(actual/"REPORT.json").read_bytes()
 assert len(rr)==171391 and hashlib.sha256(rr).hexdigest()=="1301c7cfeaebdf025236ed3e863032601e45fe5b808e3d1418bd6c3adc39a74e"
 r=json.loads(rr);assert r["status"]=="PASS_COMPLETE4525_DEAD_FORWARD_PARAMETERS_SOURCE_ONLY"
 z=(actual/"COMPLETE_SOURCE_RELATION.json.zlib").read_bytes()
 assert len(z)==296806 and hashlib.sha256(z).hexdigest()=="125276bab53cff771fb10b283b5089542bf8cba89c4ed606875eb50ef4abad45"
 d=zlib.decompressobj();raw=d.decompress(z,1704510)
 assert d.eof and not d.unused_data and not d.unconsumed_tail and len(raw)==1704509
 assert hashlib.sha256(raw).hexdigest()=="f3223a2e1ba612e458fafad7b4b1008d1a086b3fc2d7f30f37b4ef0a14a9a7aa"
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
 transport={"schema":"heptatorch.fixed21209.complete-source-relation-transport.v1","status":"PASS",
  "compressed":pin(z),"decoded":pin(raw),"parts":parts,"exact_decoded_cap":1704509,
  "whole_zlib_EOF":True,"all113_candidate_files_rechecked":True,"candidate_profile":r["candidate_profile"],
  "complete_source_report":pin(rr),"raw_native_not_executed":True}
 (out/"TRANSPORT.json").write_bytes(enc(transport))
 print(json.dumps({"status":"PASS","parts":len(parts),"transport":pin(enc(transport))}))
if __name__=="__main__":main()
