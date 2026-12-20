"""Verify this complete source-only packet and recorded source executions.
A separate --basis/--candidate invocation of verify_source.py rechecks source.
No native execution, strict pair, source33, or global owner admission occurs here.
"""
import argparse,ast,base64,gzip,hashlib,json,stat
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def oid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read_json(p):return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 manifest=read_json(ROOT/"publication-manifest.json");rows=manifest["files"];seen=set();total=0
 for row in rows:
  name=row["path"];q=PurePosixPath(name);assert name not in seen and not q.is_absolute() and ".." not in q.parts;seen.add(name)
  f=ROOT/name;s=f.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
  b=f.read_bytes();assert len(b)==row["bytes"] and sha(b)==row["sha256"] and oid(b)==row["git_blob_sha"]
  assert ("100755" if s.st_mode&0o111 else "100644")==row["git_mode"]
  total+=len(b)
 actual={str(q.relative_to(ROOT))for q in ROOT.rglob("*")if q.is_file()}
 assert actual==seen|{"publication-manifest.json"}
 decoded={}
 for transport in read_json(ROOT/"sdk/manifest.json")["transports"]:
  chunks=[]
  for row in transport["parts"]:
   text=(ROOT/row["path"]).read_bytes();assert len(text)==row["text_bytes"] and sha(text)==row["text_sha256"] and text.endswith(b"\n")
   b=base64.b64decode(text[:-1],validate=True);assert len(b)==row["bytes"] and sha(b)==row["sha256"];chunks.append(b)
  packed=b"".join(chunks);assert len(packed)==transport["gzip_bytes"] and sha(packed)==transport["gzip_sha256"]
  raw=gzip.decompress(packed);assert len(raw)==transport["decoded_json_bytes"] and sha(raw)==transport["decoded_json_sha256"]
  record=json.loads(raw);assert len(record["records"])==transport["records"]
  assert not record.get("absent_keys",record.get("absent",[]));decoded[transport["name"]]=record
 assert len(decoded["controller-records"]["records"])==142 and len(decoded["supplementary-controller"]["records"])==30
 t=read_json(ROOT/"source-readback-transport.json");packed=base64.b64decode((ROOT/t["path"]).read_bytes(),validate=False)
 assert len(packed)==t["gzip_bytes"] and sha(packed)==t["gzip_sha256"]
 raw=gzip.decompress(packed);assert len(raw)==t["decoded_json_bytes"] and sha(raw)==t["decoded_json_sha256"]
 # The transport envelope and original physical pins are retained completely.
 envelope=json.loads(raw)
 pins=read_json(ROOT/"source-readback-pins.json");assert len(envelope["files"])==len(pins)==4
 destinations={"source-request.json":"source/source-request.json","source-materialization.json":"source/source-materialization.json","manifest.json":"source/manifest.json","peer-review.json":"source/peer-review.json"}
 for row,pin in zip(envelope["files"],pins,strict=True):
  b=base64.b64decode(row["data_base64"],validate=True);assert len(b)==row["bytes"] and sha(b)==row["sha256"]
  assert {k:v for k,v in row.items()if k!="data_base64"}==pin and b==(ROOT/destinations[row["name"]]).read_bytes()
 original=(ROOT/"source/executed-generate-v3.py").read_bytes();public=(ROOT/"materialize.py").read_bytes();d=read_json(ROOT/"source/materializer-derivation.json")
 assert len(original)==d["original_bytes"] and sha(original)==d["original_sha256"]
 assert len(public)==d["derived_bytes"] and sha(public)==d["derived_sha256"]
 before=d["before"].encode();after=d["after"].encode();assert original.count(before)==public.count(after)==1
 assert original.replace(before,after,1)==public and public.replace(after,before,1)==original
 for f in ROOT.rglob("*.py"):ast.parse(f.read_bytes(),filename=str(f))
 q=read_json(ROOT/"source/source-request.json");assert q["basis_source_sha256"]=="6faed0e5064b7a96372cc745b0d58bfe45b9413fc06c30be8d1cc1c2552cf4a7"
 assert len(q["changes"])==2 and len(q["helpers"])==7 and len(q["complete_body_moves"])==1 and q["qualified_global_source33"] is False
 for x in q["changes"]:
  for side in("before","after"):assert (ROOT/"source/delta"/side/(x["name"]+".hepta")).read_bytes()==x[side].encode()
 for x in q["helpers"]:assert (ROOT/"source/delta/added"/(x["name"]+".hepta")).read_bytes()==x["body"].encode()
 moved=(ROOT/"source/delta/moved/owned_adam_config.hepta").read_bytes();assert sha(moved)==q["complete_body_moves"][0]["sha256"]
 old=(ROOT/"source/delta/before/native_targeted_grad_commit_error.hepta").read_bytes()
 helper=(ROOT/"source/delta/added/unary57_previous_142_commit_error_v1.hepta").read_bytes()
 assert helper.replace(b"fn unary57_previous_142_commit_error_v1(",b"fn native_targeted_grad_commit_error(",1)==old
 x=(ROOT/"source/delta/before/memory_formats_previous_command.hepta").read_bytes();y=(ROOT/"source/delta/after/memory_formats_previous_command.hepta").read_bytes()
 assert x[x.index(b"\nblock start("):]==y[y.index(b"\nblock start("):]
 entry=read_json(ROOT/"source-entry/report.json");proof=read_json(ROOT/"source-verification/report.json")
 assert entry["status"]=="PASS_PUBLIC_SOURCE_ENTRY_COMPLETE_PRODUCTS" and entry["files"]==len(entry["products"])==47
 assert entry["source_sha256"]=="e09291a55a43f16ae2b3ee6e3a18442c8d3862ded9922267fe41896bcaf4b016"
 assert entry["manifest_sha256"]==sha((ROOT/"source/manifest.json").read_bytes())
 assert proof["status"]=="PASS_COMPLETE_SOURCE_AND_31_UNIT_INVERSES" and len(proof["units"])==31 and len(proof["limits"])==14 and proof["external_calls"]==32640
 for name in("source-entry","source-verification"):
  term=read_json(ROOT/name/"terminal.json");assert term["exit_code"]==0 and term["stdout_eof"] and term["stderr_eof"] and not term["timed_out"] and term["stderr_bytes"]==0
 for k in("source33_qualified","original35_qualified","default_promoted"):assert entry[k] is False and proof[k] is False
 assert proof["global_owner_qualified"] is False and proof["native_executed"] is False and entry["native_process_started"] is False
 assert sha((ROOT/"finite-results/actual-production-build.json").read_bytes())=="8efaa1787023dc6c3475007b7a68d6318562abb1b9c0fb28bb1db94e4c758313"
 result=dict(status="PASS_COMPLETE_SOURCE_ONLY_PACKET",files=len(rows)+1,content_bytes=total,controller_records=172,whole_old142_and_command_inverses=True,complete_native_originals_included=False,native_executed=False,source33_qualified=False,original35_qualified=False,global_owner_qualified=False,default_promoted=False)
 (a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n");print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
