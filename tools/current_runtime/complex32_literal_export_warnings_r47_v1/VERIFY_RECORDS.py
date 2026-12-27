#!/usr/bin/env python3
"""Verify lossless source/model records. Never execute native, Torch or the model."""
import ast,base64,hashlib,json,pathlib,zlib
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,e):return pin(b)=={k:e[k]for k in("bytes","sha256")}
def main():
 root=P(__file__).resolve().parent;lock=json.loads((root/"LOCK.json").read_bytes());mb=(root/"MANIFEST.json").read_bytes();assert same(mb,lock["manifest"]);m=json.loads(mb)
 for name,e in m["files"].items():assert same((root/name).read_bytes(),e),name
 ix=json.loads((root/"TRANSPORT_INDEX.json").read_bytes());parts=[]
 for rec in ix["parts"]:
  b=(root/"records"/P(rec["file"]["path"]).name).read_bytes();assert same(b,rec["file"])and b.endswith(b"\n")
  d=base64.b64decode(b[:-1],validate=True);assert same(d,rec["decoded"]);parts.append(d)
 packed=b"".join(parts);assert same(packed,ix["compressed"])
 z=zlib.decompressobj();raw=z.decompress(packed)+z.flush();assert z.eof and not z.unused_data and same(raw,ix["archive"])
 arc=json.loads(raw);assert arc["files"]==ix["original_files"]and len(arc["files"])==ix["original_files_count"]
 pool={k:base64.b64decode(v,validate=True)for k,v in arc["payloads_base64"].items()}
 assert set(pool)=={e["sha256"]for e in arc["files"].values()}
 for path,e in arc["files"].items():assert same(pool[e["sha256"]],e),path
 def get(suffix):
  names=[p for p in arc["files"]if p.endswith(suffix)];assert len(names)==1,(suffix,names)
  return pool[arc["files"][names[0]]["sha256"]]
 h=json.loads(get("/proposal-v2/HANDOFF.json"));r=json.loads(get("/proposal-v2/REPORT.json"));a=json.loads(get("/controls-v2/ACTUAL.json"))
 assert a["exit_code"]==0 and not a["timed_out"]and a["output_complete"]and a["stderr"]["bytes"]==0
 for key in("stdout","stderr"):assert same(get("/controls-v2/"+key+".log"),a[key])
 assert json.loads(get("/controls-v1/ACTUAL.json"))["exit_code"]==1
 revision=json.loads(get("/controls-v2/COMPLETE_MODEL_REVISION.json"))
 b=revision["whole_before_utf8"];n=revision["whole_after_utf8"];e=revision["edit"]
 assert b.count(e["before"])==1 and b.replace(e["before"],e["after"],1)==n
 assert n.replace(e["after"],e["before"],1)==b
 assert b.encode()==get("/controls-v1/APPLY_AND_MODEL.py")and n.encode()==get("/controls-v2/APPLY_AND_MODEL.py")
 spec=json.loads((root/"SOURCE_SPEC.json").read_bytes());assert get("/proposal-v2/PATCH_SPEC.json")== (root/"SOURCE_SPEC.json").read_bytes()
 invr=get("/proposal-v2/COMPLETE_CLIENT28_INVERSE.json.zlib");assert same(invr,h["full_client_inverse"]["file"])
 z=zlib.decompressobj();iv=z.decompress(invr)+z.flush();assert z.eof and not z.unused_data and same(iv,h["full_client_inverse"]["decoded"])
 inv=json.loads(iv);changed=[]
 for key,rows in inv["groups"].items():
  role="canonical-client14"if key=="canonical_client14"else"client14";assert len(rows)==14
  for name,row in rows.items():
   b=row["whole_before_utf8"];n=row["whole_after_utf8"];assert same(b.encode(),row["before"])and same(n.encode(),row["after"])
   if b!=n:
    assert name=="heptatorch/_tensor.py";s=b
    for e in spec["edits"][role]["edits"]:assert s.count(e["before_utf8"])==1;s=s.replace(e["before_utf8"],e["after_utf8"],1)
    assert s==n
    for e in reversed(spec["edits"][role]["edits"]):s=s.replace(e["after_utf8"],e["before_utf8"],1)
    assert s==b;ast.parse(n);changed.append(role+"/"+name)
 assert len(changed)==2 and inv["source82_unchanged"]
 for role in("canonical","matching"):
  f=json.loads(get("/proposal-v2/models/"+role+"/ORIGINAL_WARNING_FIELD_REPLAY.json"))
  boundary=json.loads(get("/proposal-v2/models/"+role+"/BOUNDARY_CONTROLS.json"))
  assert len(f["fields"])==122 and len(boundary)==36 and all(x["candidate_model"]==x["expected"]for x in f["fields"])
  assert sum("/seed/warnings"in x["path"]for x in f["fields"])==74
  assert sum("/output/warnings"in x["path"]for x in f["fields"])==48
  assert h["source_model_roles"][role]["literal_calls"]==1128 and h["source_model_roles"][role]["logical_exports"]==10469
 print(json.dumps({"status":"PASS_SOURCE_MODEL_RECORDS_ONLY","original_files":len(arc["files"]),"client_changes":changed,"warning_fields_per_role":122,"current_native_result":r["current_native_result"],"native_executed":False,"torch_executed":False},sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
