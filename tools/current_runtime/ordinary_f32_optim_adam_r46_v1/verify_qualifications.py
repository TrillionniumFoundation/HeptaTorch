import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Recompare the frozen Adam 96 records and reread complete Owner/replay evidence."""
import argparse,hashlib,json,os,stat,struct,subprocess
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args();R=Path(a.package).absolute();O=Path(a.output).absolute();assert not O.exists();O.mkdir(parents=True)
 inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
 def raw(e):
  p=R/e["path"];assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}and pin(b)=={k:inventory[e["path"]][k]for k in("bytes","sha256")};return b
 def obj(e):return json.loads(raw(e))
 Q=json.loads((R/"PACKAGE.json").read_bytes());I=json.loads((R/"QUALIFICATION_INDEX.json").read_bytes());assert Q["cases"]==Q["passed"]==96 and Q["prior_image_qualifications_inherited"]is False
 P=obj(I["plan"]);E=obj(I["reference"]);A=obj(I["actual"]);C=obj(I["comparison"]);assert len(P["cases"])==96
 assert [r["id"]for r in P["cases"]]==[r["id"]for r in E["cases"]]==[r["id"]for r in A["cases"]]
 for key in("worker","comparator"):
  assert pin(raw(I[key]))==I["original_controls"][key]
 assert P["cases"]==obj(I["control_semantic_lock"])["cases"]and P["comparison_policy"]==obj(I["control_semantic_lock"])["comparison_policy"]
 target=O/"COMPARISON.json";argv=[sys.executable,"-I","-B","-S",str(R/I["comparator"]["path"]),"--plan",str(R/I["plan"]["path"]),"--reference",str(R/I["reference"]["path"]),"--actual",str(R/I["actual"]["path"]),"--output",str(target)]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=120)
 (O/"comparer.stdout").write_bytes(p.stdout);(O/"comparer.stderr").write_bytes(p.stderr);assert p.returncode==0 and not p.stderr
 got=json.loads(target.read_bytes());assert got["cases"]==got["passed"]==got["owner"]==got["replay"]==96 and got["rows"]==C["rows"]and got["policy"]==C["policy"]
 evidence=obj(I["evidence_index"]);assert len(evidence)==3175
 for e in evidence.values():raw(e)
 total=0;rows=[]
 for n,e in zip(A["cases"],E["cases"]):
  cid=n["id"];assert obj(evidence["actual/"+cid+"/RESULT.json"])==n and obj(evidence["reference/"+cid+"/RESULT.json"])==e
  assert n["status"]==e["status"]=="CAPTURED"and n["semantic"]==e["semantic"]
  assert n["owner"]["all_eight_tables_checked"]and n["owner"]["only_descriptor_pages_remain"]and n["replay"]["all_wire_bytes_equal"]
  for filename in("requests.frames.bin","responses.frames.bin"):assert raw(evidence["actual/"+cid+"/native/"+filename])==raw(evidence["actual/"+cid+"/replay/"+filename])
  replay=obj(evidence["actual/"+cid+"/replay/full-owner-replay.json"]);assert replay["status"]=="PASS"and replay["reads"]==n["replay"]["owner_reads"]
  b=raw(evidence["actual/"+cid+"/native/requests.frames.bin"]);pos=0;count=0
  while pos<len(b):
   assert pos+16<=len(b);magic,size=struct.unpack_from("<8sQ",b,pos);assert magic==b"HTOWNR01"and pos+16+size<=len(b);pos+=16+size;count+=1
  assert count==n["replay"]["frames"];total+=count;rows.append(dict(id=cid,frames=count,owner=True,replay=True))
 assert total==124368
 history=obj(I["history"]);assert sorted(x["passed"]for x in history)==[0,20,69,74,96]and all(x["cases"]==x["owner"]==x["replay"]==96 for x in history)
 auth=obj(I["authority_index"])
 for entry in auth:
  status=obj(entry["authority"]);assert status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]and not status.get("cancelled")and not status.get("timed_out")
  for stream in("stdout","stderr"):
   raw(entry[stream]);original=entry["original_streams"][stream];assert original["bytes"]==status["log_bytes"][stream]["stored"]==status["log_bytes"][stream]["seen"]and not status["log_truncated"][stream]
 report=dict(status="PASS_FROZEN_ADAM96_STORED_COMPARISON_AND_WIRE",native=Q["native"],cases=96,passed=96,owner=96,replay=96,wire_frames=total,evidence_files=len(evidence),all_original_comparison_rows_equal=True,original_worker_comparer_bytes_unchanged=True,original_case_policy_unchanged=True,prior_qualifications_not_inherited=True,original_history_pass_counts=[0,20,69,74,96],native_or_Torch_executed=False,full_optimizer_subsystem_qualified=False,full_pytorch_rewrite_complete=False)
 (O/"REPORT.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
