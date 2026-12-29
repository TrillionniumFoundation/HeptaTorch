#!/usr/bin/env python3
"""Independently recount prior complete C32 populations against the frozen reference."""
import ast, hashlib, io, json, tarfile, time
from pathlib import Path
BASE = Path("/home/qq/HeptaTorch-work/r47-complex-integer-cast-39d4e389")
OUT = Path("/home/qq/HeptaTorch-work/r47-complex-cast-joint-39d4e389/previous-populations-v1")
EXPECTED = Path("/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/OBSERVATIONS.json")
COMPARE = Path("/home/qq/HeptaTorch-work/r46-remaining-dtype-reference-semantics-precision-v1/final-v1/STRICT_SCALAR_PROTOCOL_COMPARE.py")
PLAN = Path("/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/preparation-v1/PLAN.json")
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(row):
 p=Path(row["path"]);raw=p.read_bytes()
 assert pin(raw)=={k:row[k] for k in ("bytes","sha256")},str(p)
 return raw
def jsonraw(value): return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def put(name,raw):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 assert p.read_bytes()==raw
 return {"path":str(p),**pin(raw)}
def main():
 started=time.monotonic();OUT.mkdir(parents=True,exist_ok=False)
 expected_raw=EXPECTED.read_bytes()
 assert pin(expected_raw)=={"bytes":93185648,"sha256":"368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f"}
 expected=json.loads(expected_raw);del expected_raw
 plan_raw=PLAN.read_bytes()
 assert pin(plan_raw)=={"bytes":4563016,"sha256":"2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"}
 plan=json.loads(plan_raw);ids=[c["id"] for c in plan["cases"] if c["source"]=="complex32"]
 assert len(expected)==len(plan["cases"])==3043 and len(ids)==257
 code=COMPARE.read_bytes();assert hashlib.sha256(code).hexdigest()=="e71ee956c56406a0de899a88205994fb5f4a3714ad4c95182e63d96218160976"
 nodes=[n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=="diff"];assert len(nodes)==1
 node=nodes[0];body="".join(code.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno])
 scope={};exec(compile(body,str(COMPARE),"exec"),scope);diff=scope["diff"]
 result={"schema":"r47.complex32.population-progression.root-review.v1","status":"PASS_COMPLETE_PRIOR_POPULATION_RECOUNT","cases":ids,"strict_comparer":pin(code),"projection_or_normalization":False,"runs":{},"paired_observations":{}}
 members={"RECOUNT.py":Path(__file__).read_bytes(),"STRICT_DIFF.py":body.encode()}
 for version,want_matched,index_sha,native_sha in [
  ("v2",159,"ef9d195342e88e82660d5f38a5d1186bee439e8d28abb7efa41119a1da7a85e7","0aa03aaaf6669e308daab1efa96dfb669ebe0f252c072c5c7e4bf46db5955d83"),
  ("v3",253,"028d4596ad5ff06bad1ca1aaeee69ac0f4f1ca0c469f560039cfae1848d8d3d1","9dd193bab0240bda006542bfc70fbf8c0fc0520fe291879bf599cddb5c998dd4")]:
  pair={}
  for client in ("canonical","matching"):
   label=version+"-"+client;root=BASE/("source257-"+client+"-"+version)
   raw=(root/"REPORT.json").read_bytes();report=json.loads(raw)
   assert report["case_ids"]==ids and report["observed"]==257
   assert report["matched"]==want_matched and report["mismatched"]==257-want_matched
   assert report["status"]=="FAIL_COMPLETE_ORIGINAL_COMPLEX32_DIFFERENCES"
   assert report["source_index"]["sha256"]==index_sha and report["native"]["sha256"]==native_sha
   assert report["native_budget"]["memory_max_bytes"]==4294967296
   assert report["native_budget"]["wall_limit_seconds"]==1200 and report["original_reference_batch_size"]==128
   assert len(report["batches"])==5 and len(report["actual_children"])==10
   for b in report["batches"]:
    t=b["native_terminal"];replay=b["replay"];owner=b["owner_summary"]
    assert b["audit_after_release"] and t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"]
    assert t["error"] is None and t["attempted_frames"]==t["completed_frames"]
    assert replay["all_wire_bytes_equal"] and replay["frames"]==t["completed_frames"]
    assert owner["all_eight_tables_checked"] and owner["only_descriptor_pages_remain"]
    assert replay["owner"]["reads"]==replay["owner"]["expected_reads"]==len(replay["owner"]["records"])
    assert all(x["equal"] for x in replay["owner"]["records"])
   obs_raw=read(report["observations"]);obs=json.loads(obs_raw);stored=json.loads(read(report["differences"]))
   assert [x["case_id"] for x in obs]==ids
   recomputed=[];classification=[]
   for case_id,got in zip(ids,obs):
    ds=diff(expected[case_id],got)
    if ds:
     recomputed.append({"case":plan["cases"][case_id],"fields":ds,"expected":expected[case_id],"actual":got})
     case=plan["cases"][case_id]
     classification.append({k:case[k] for k in ("id","source","target","rank","group")} | {"difference_fields":len(ds),"error":got.get("error"),"stage":got.get("stage"),"field_paths":[x["path"] for x in ds]})
   assert diff(stored,recomputed)==[] and len(recomputed)==257-want_matched
   pair[client]=obs_raw
   members[label+"/REPORT.json"]=raw
   for filename,key in (("OBSERVATIONS.json","observations"),("DIFFERENCES.json","differences"),("EVIDENCE.json","evidence"),("AUTOGRAD_OWNER_CHECKPOINTS.json","checkpoints")):
    members[label+"/"+filename]=read(report[key])
   members[label+"/REQUEST.json"]=(root/"REQUEST.json").read_bytes()
   result["runs"][label]={k:report[k] for k in ("status","source_index","native","observed","matched","mismatched","elapsed_seconds","native_budget","original_reference_batch_size")}
   result["runs"][label].update(report={"path":str(root/"REPORT.json"),**pin(raw)},observations=report["observations"],differences=report["differences"],independent_strict_diff_equal=True,classification=classification,
      batches=[{"label":b["label"],"native_terminal":b["native_terminal"],"owner_summary":b["owner_summary"],"replay_wire_equal":b["replay"]["all_wire_bytes_equal"],"replay_owner_reads":b["replay"]["owner"]["reads"]} for b in report["batches"]])
  result["paired_observations"][version]={"raw_bytes_equal":pair["canonical"]==pair["matching"],"canonical":pin(pair["canonical"]),"matching":pin(pair["matching"])}
 result["elapsed_seconds"]=time.monotonic()-started
 review=put("ROOT_REVIEW.json",jsonraw(result));members["ROOT_REVIEW.json"]=Path(review["path"]).read_bytes()
 archive=OUT/"COMPLETE_PRIOR_POPULATIONS.tar.xz"
 with tarfile.open(archive,"w:xz",format=tarfile.USTAR_FORMAT,preset=6) as tf:
  for name,data in sorted(members.items()):
   info=tarfile.TarInfo(name);info.size=len(data);info.mode=0o644;info.mtime=0
   tf.addfile(info,io.BytesIO(data))
 index={name:pin(raw) for name,raw in sorted(members.items())}
 with tarfile.open(archive,"r:xz") as tf:
  assert tf.getnames()==sorted(members)
  for member in tf:
   assert pin(tf.extractfile(member).read())==index[member.name]
 archive_pin={"path":str(archive),**pin(archive.read_bytes())}
 put("EVIDENCE_INDEX.json",jsonraw({"host":"ai395","archive":archive_pin,"members":index,"whole_native_wire_locations":[str(BASE/("source257-"+c+"-"+v)) for v in ("v2","v3") for c in ("canonical","matching")]}))
 print(json.dumps({"status":result["status"],"review":review,"archive":archive_pin,"members":len(index),"summaries":{k:[v["matched"],v["mismatched"]] for k,v in result["runs"].items()}}),flush=True)
if __name__=="__main__":main()
