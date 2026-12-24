import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Recompare frozen CrossEntropy records and reread complete Owner and wire replay evidence."""
import argparse,hashlib,json,os,stat,struct,subprocess
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args();R=Path(a.package).absolute();O=Path(a.output).absolute();assert not O.exists();O.mkdir(parents=True)
 inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"];watched={}
 def raw(e):
  p=R/e["path"];assert not any(x.is_symlink()for x in(p,*p.parents));fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
  with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
   st=os.fstat(f.fileno());s=tuple(getattr(st,k)for k in fields);assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;b=f.read();assert s==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
  assert s==tuple(getattr(p.stat(),k)for k in fields)and stat.S_IMODE(st.st_mode)==inventory[e["path"]]["mode"]
  assert pin(b)=={k:e[k]for k in("bytes","sha256")}and pin(b)=={k:inventory[e["path"]][k]for k in("bytes","sha256")};assert e["path"]not in watched or watched[e["path"]]==s;watched[e["path"]]=s;return b
 def obj(e):return json.loads(raw(e))
 Q=obj(dict(path="PACKAGE.json",**inventory["PACKAGE.json"]));I=obj(dict(path="QUALIFICATION_INDEX.json",**inventory["QUALIFICATION_INDEX.json"]))
 assert Q["cases"]==Q["passed"]==Q["owner"]==Q["replay"]==674 and Q["prior_image_qualifications_inherited"]is False
 P=obj(I["plan"]);E=obj(I["reference"]);A=obj(I["actual"]);C=obj(I["comparison"])
 assert len(P["cases"])==674 and [r["id"]for r in P["cases"]]==[r["id"]for r in E["cases"]]==[r["id"]for r in A["cases"]]
 assert E["plan_sha256"]==A["plan_sha256"]==I["plan"]["sha256"]
 for key in("worker","comparator"):assert pin(raw(I[key]))==I["original_controls"][key]
 lock=obj(I["control_semantic_lock"]);assert P["cases"]==lock["cases"]and P["comparison_policy"]==lock["comparison_policy"]
 evidence=obj(I["evidence_index"]);assert len(evidence)==Q["evidence_files"]
 for e in evidence.values():raw(e)
 previous=set();history=[];transitions=[];previous_label=None
 for label in I["history_order"]:
  item=I["history_qualifications"][label]
  r=obj(item["reference"]);actual=obj(item["actual"]);expected=obj(item["comparison"]);assert actual["plan_sha256"]==r["plan_sha256"]==I["plan"]["sha256"]
  target=O/(label+".COMPARISON.json");argv=[sys.executable,"-I","-B","-S",str(R/I["comparator"]["path"]),"--plan",str(R/I["plan"]["path"]),"--reference",str(R/item["reference"]["path"]),"--actual",str(R/item["actual"]["path"]),"--output",str(target)]
  p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=300)
  (O/(label+".stdout")).write_bytes(p.stdout);(O/(label+".stderr")).write_bytes(p.stderr);assert p.returncode==0 and not p.stderr
  got=json.loads(target.read_bytes());assert got==expected and got["passed"]==item["expected_passed"]and got["owner_passed"]==got["replay_passed"]==674
  current={x["id"]for x in got["results"]if x["status"]=="PASS"}
  if previous_label is not None:transitions.append(dict(before=previous_label,after=label,newly_passing=sorted(current-previous),regressions=sorted(previous-current),retained_passes=len(previous&current)))
  history.append(got["passed"]);previous=current;previous_label=label
  for n in actual["cases"]:
   key=item["result_prefix"]+"/"+n["id"]+"/RESULT.json";assert obj(evidence[key])==n
 assert history==Q["history_pass_counts"]==[0,346,440,476,666,674] and transitions==Q["history_transitions"]
 assert C["cases"]==C["passed"]==C["owner_passed"]==C["replay_passed"]==674 and C["failed"]==0 and C["raw_word_differences"]==Q["raw_word_differences"] and C["f32_fields_compared"]==Q["f32_fields_compared"]
 assert got==C and all(row["status"]=="PASS"for row in C["results"])
 total=owner_reads=0
 for n,e in zip(A["cases"],E["cases"]):
  cid=n["id"];assert obj(evidence["actual/"+cid+"/RESULT.json"])==n and obj(evidence["reference/"+cid+"/RESULT.json"])==e
  assert n["status"]==e["status"]=="CAPTURED"
  assert n["owner"]["all_eight_tables_checked"]and n["owner"]["only_descriptor_pages_remain"]and n["replay"]["all_wire_bytes_equal"]
  for filename in("requests.frames.bin","responses.frames.bin"):assert raw(evidence["actual/"+cid+"/native/"+filename])==raw(evidence["actual/"+cid+"/replay/"+filename])
  replay=obj(evidence["actual/"+cid+"/replay/full-owner-replay.json"]);assert replay["status"]=="PASS"and replay["reads"]==n["replay"]["owner_reads"];owner_reads+=replay["reads"]
  b=raw(evidence["actual/"+cid+"/native/requests.frames.bin"]);pos=count=0
  while pos<len(b):
   assert pos+16<=len(b);magic,size=struct.unpack_from("<8sQ",b,pos);assert magic==b"HTOWNR01"and pos+16+size<=len(b);pos+=16+size;count+=1
  assert count==n["replay"]["frames"];total+=count
 assert total==Q["wire_frames"]and owner_reads==Q["owner_reads"]
 auth=obj(I["authority_index"]);assert len(auth)==Q["authority_count"]
 for entry in auth:
  status=obj(entry["authority"]);assert status["launch_nonce"]and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]and not status.get("cancelled")and not status.get("timed_out")
  for stream in("stdout","stderr"):
   raw(entry[stream]);original=entry["original_streams"][stream];assert original["bytes"]==status["log_bytes"][stream]["stored"]==status["log_bytes"][stream]["seen"]and not status["log_truncated"][stream]and status["log_synced"][stream]
 for relative in list(watched):raw(dict(path=relative,**inventory[relative]))
 report=dict(status="PASS_FROZEN_CROSSENTROPY674_STORED_COMPARISON_AND_WIRE",native=Q["native"],cases=674,passed=674,owner=674,replay=674,wire_frames=total,owner_reads=owner_reads,evidence_files=len(evidence),all_original_comparison_rows_equal=True,original_worker_comparer_bytes_unchanged=True,original_case_policy_unchanged=True,only_top_level_plan_sha256_rebound_to_projected_PLAN=True,prior_qualifications_not_inherited=True,original_history_pass_counts=history,original_history_transitions=transitions,raw_word_differences_retained=C["raw_word_differences"],native_or_Torch_executed=False,full_pytorch_rewrite_complete=False)
 (O/"REPORT.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
