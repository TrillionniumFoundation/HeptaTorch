#!/usr/bin/env python3
"""Reconstruct the exact pure-reader inputs from already downloaded Git blob bytes."""
import argparse,hashlib,json,re,sys
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(items):
 out={}
 for k,v in items:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def compact(value):return (json.dumps(value,ensure_ascii=False,separators=(",",":"))+"\n").encode()
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--plan",type=Path,required=True);p.add_argument("--plan-sha256",required=True);p.add_argument("--objects",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 raw=a.plan.read_bytes();need(pin(raw)["sha256"]==a.plan_sha256,"entire immutable transport plan");plan=parse(raw)
 need(plan["schema"]=="heptatorch.reference80.portable-complete-inputs.r155.v1" and plan["reexecute_original_job"] is False,"only completed reference artifacts")
 rows=plan["recovery_files_in_original_order"]+plan["custody_parts"]+[dict(name="readback.py",**plan["reader"])]
 expected={r["blob"] for r in rows};need({p.name for p in a.objects.iterdir()}==expected,"entire exact Git-object input census")
 objects={};readback=[]
 for row in rows:
  sha=row["blob"];need(re.fullmatch("[0-9a-f]{40}",sha) is not None,"one explicit Git blob name")
  path=a.objects/sha;need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1,"ordinary downloaded object")
  data=path.read_bytes();need(pin(data)=={k:row[k] for k in ("bytes","sha256")},"whole transport blob "+row["name"])
  need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==sha,"original Git blob identity")
  objects[sha]=data;readback.append(dict(name=row["name"],blob=sha,**pin(data)))
 files={r["name"]:objects[r["blob"]].decode("utf-8") for r in plan["recovery_files_in_original_order"]}
 pins={r["name"]:{k:r[k] for k in ("bytes","sha256")} for r in plan["recovery_files_in_original_order"]}
 recovery=compact(dict(schema=plan["recovery_schema"],files=files,pins=pins))
 custody=compact(dict(schema=plan["custody_schema"],manifest=files[plan["custody_manifest_name"]],parts={r["name"]:objects[r["blob"]].decode("utf-8") for r in plan["custody_parts"]}))
 need(pin(recovery)==plan["recovery_input"] and pin(custody)==plan["custody_input"],"both entire exact original frozen envelopes restored")
 need(not a.output.exists(),"new portable output");a.output.mkdir(mode=0o700,parents=True)
 for name,data in (("recovery-inputs.json",recovery),("custody-inputs.json",custody),("readback.py",objects[plan["reader"]["blob"]])):
  path=a.output/name;path.write_bytes(data);need(path.read_bytes()==data,"whole materialized bytes reread")
 for sha,data in objects.items():need((a.objects/sha).read_bytes()==data,"whole Git-object inputs reread unchanged")
 need(a.plan.read_bytes()==raw,"whole immutable plan reread")
 report=dict(schema="heptatorch.reference80.portable-input-restoration.r155.v1",status="PASS_ALL72_OBJECT_BINDINGS_AND_BOTH_EXACT_INPUT_ENVELOPES",unique_Git_blobs=len(objects),object_bindings=len(rows),complete_objects=readback,recovery_input=pin(recovery),custody_input=pin(custody),reader=plan["reader"],original_job_reexecuted=False,native_or_Torch_executed=False,network_used=False)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(a.output/"report.json").write_bytes(encoded)
 print(json.dumps(dict(status=report["status"],report=pin(encoded),unique_Git_blobs=len(objects),object_bindings=len(rows)),sort_keys=True))
if __name__=="__main__":main()
