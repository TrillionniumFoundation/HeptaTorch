"""Recompute the unchanged original comparator and census all3043 identities; never execute native."""
import ast,collections,hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watched={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};watched[str(p)]=e;return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def guard(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("classification cannot execute processes or network")
sys.addaudithook(guard)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==3
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
assert q["schema"]=="r47.getw32.original3043.census-inputs.v1"and q["ready"]is True
assert set(q["new_reports"])=={"canonical","matching"}and all(q["new_reports"].values())
out=Path(q["output"]);assert not out.exists();out.mkdir(parents=True)
started=time.monotonic();R=dict(schema="r47.getw32.original3043.census-report.v1",status="RUNNING",native_executed=False,Torch_executed=False,comparer_unchanged=True,normalization=False,full_owner_wire_payload_read=False,new_native_qualification=None)
try:
 source=read(q["strict_comparer"]).decode();tree=ast.parse(source)
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="diff"];assert len(nodes)==1
 node=nodes[0];diff_body="".join(source.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
 scope={};exec(compile(diff_body,q["strict_comparer"]["path"],"exec"),scope);diff=scope["diff"]
 plan=json.loads(read(q["plan"]));expected=json.loads(read(q["reference_observations"]))
 assert len(plan["cases"])==len(expected)==3043
 assert [c["id"]for c in plan["cases"]]==[r["case_id"]for r in expected]==list(range(3043))
 prior=json.loads(read(q["prior544_observations"]));priorR=json.loads(read(q["prior544_report"]))
 prior179=json.loads(read(q["prior179_observations"]))
 assert [r["case_id"]for r in prior]==[r["case_id"]for r in prior179]==list(range(3043))
 assert priorR["observations"]==q["prior544_observations"]and priorR["counts"]["observed"]==3043
 prior_matches={c["id"]for c,w,x in zip(plan["cases"],expected,prior)if not diff(w,x)}
 older_matches={c["id"]for c,w,x in zip(plan["cases"],expected,prior179)if not diff(w,x)}
 assert len(prior_matches)==priorR["counts"]["matched"]==544 and len(older_matches)==179
 assert older_matches<=prior_matches
 old_matches={"old179":older_matches,"prior544":prior_matches}
 current_by_role={};products={};summaries={}
 for role in("canonical","matching"):
  report=json.loads(read(q["new_reports"][role]))
  assert report["source_index"]==q["source_index"]and report["native"]==q["native"]and report["client_kind"]==role
  assert report["plan"]==q["plan"]and report["strict_comparer"]==q["strict_comparer"]and report["batch_size"]==128
  assert report["expected_native_sessions"]==24 and report["Python_numerical_fallback"]is False and report["Torch_executed"]is False
  assert report["static_binding"]["status"]=="PASS_CURRENT_C8FD_COMPLETE_SOURCE_COLD_CLIENT_BINDING_ONLY"
  assert report["static_binding"]["all65_record_bytes_checked"]and report["static_binding"]["all_stack_paths_recomputed"]
  observed=json.loads(read(report["observations"]));recorded_diff=json.loads(read(report["differences"]))
  evidence=json.loads(read(report["evidence"]));checkpoints=json.loads(read(report["autograd_owner_checkpoints"]))
  assert [r["case_id"]for r in observed]==list(range(len(observed)))and len(observed)<=3043
  assert [r["case_id"]for r in evidence]==list(range(len(observed)))
  by_id={r["case_id"]:r for r in observed};current_by_role[role]=by_id
  wanted_diff=[];rows=[];hist={k:collections.Counter()for k in("source","target","rank","group","stage","field_path","field_reason","error")}
  first={};matched=set();field_count=0
  for case,want in zip(plan["cases"],expected):
   case_id=case["id"]
   if case_id not in by_id:
    rows.append(dict(case_id=case_id,case=case,status="UNOBSERVED",prior544_matched=case_id in prior_matches,old179_matched=case_id in older_matches));continue
   got=by_id[case_id];ds=diff(want,got);field_count+=len(ds)
   if ds:wanted_diff.append(dict(case=case,fields=ds,expected=want,actual=got))
   else:matched.add(case_id)
   assert evidence[case_id]["matched"]==(not ds)
   batch=case_id//128
   base="batches/"+format(batch,"04d")+"/native/"
   wire={name:report["artifacts"].get(base+name)for name in("frames.jsonl","requests.frames.bin","responses.frames.bin")}
   stage=got.get("stage","postforward"if got.get("kind")=="value"else"unknown")
   row=dict(case_id=case_id,case=case,status="MATCHED"if not ds else"DIFFERENT",stage=stage,actual_kind=got.get("kind"),fields=ds,prior544_matched=case_id in prior_matches,old179_matched=case_id in older_matches,evidence=evidence[case_id],wire=wire)
   rows.append(row)
   if ds:
    for name in("source","target","rank","group"):hist[name][str(case.get(name))]+=1
    hist["stage"][stage]+=1
    for d in ds:hist["field_path"][d["path"]]+=1;hist["field_reason"][d["reason"]]+=1
    error=got.get("error");error_key=json.dumps(error,sort_keys=True,separators=(",",":"))
    if error is not None:hist["error"][error_key]+=1
    category=json.dumps([case.get("source"),case.get("target"),case.get("rank"),case.get("group"),stage,got.get("kind")],separators=(",",":"))
    if category not in first:first[category]=dict(case=case,expected=want,actual=got,fields=ds,evidence=evidence[case_id],wire=wire)
  assert recorded_diff==wanted_diff
  counts=report["counts"];assert counts["observed"]==len(observed)and counts["matched"]==len(matched)and counts["mismatched"]==len(wanted_diff)and counts["fields"]==field_count
  assert counts["values"]==sum(r["kind"]=="value"for r in observed)and counts["errors"]==sum(r["kind"]=="error"for r in observed)
  complete=len(observed)==3043
  if complete:
   assert len(report["batches"])==24 and len(report["actual_children"])==48
   assert all(x["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"for x in report["batches"])
   assert report["status"]==("PASS_NATIVE_CAST_AUTOGRAD_3043"if not wanted_diff else"FAIL_NATIVE_CAST_AUTOGRAD_DIFFERENCES")
  else:assert report["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION"
  delta={name:dict(retained=sorted(ids&matched),newly_matched=sorted(matched-ids),regressions=sorted((ids&set(range(len(observed))))-matched),unobserved_previous_matches=sorted(ids-set(range(len(observed)))),observed_regressions=sorted((ids&set(range(len(observed))))-matched))for name,ids in old_matches.items()}
  # Unobserved prior matches are separate from actual observed regressions.
  rp=put(out/(role+"-COMPLETE3043_CENSUS.json"),dict(schema="r47.getw32.original3043.complete-case-census.v1",role=role,source_index=q["source_index"],native=q["native"],full_population=3043,observed=len(observed),rows=rows))
  fp=put(out/(role+"-FIRST_COMPLETE_DIFFERENCES.json"),first)
  dp=put(out/(role+"-COMPLETE_BASELINE_DELTA.json"),delta)
  products[role]=dict(census=rp,first_differences=fp,baseline_delta=dp)
  summaries[role]=dict(native_status=report["status"],complete_population=complete,counts=counts,actual_children=len(report["actual_children"]),recorded_batches=len(report["batches"]),complete_original_difference_list_equal=True,histograms={k:dict(v)for k,v in hist.items()},delta_counts={k:{n:len(ids)for n,ids in d.items()}for k,d in delta.items()},operator_and_full_raw_owner_read_by_this_classifier=False)
 overlap=sorted(set(current_by_role["canonical"])&set(current_by_role["matching"]))
 pair=[]
 for case_id in overlap:
  ds=diff(current_by_role["canonical"][case_id],current_by_role["matching"][case_id])
  if ds:pair.append(dict(case_id=case_id,fields=ds))
 products["role_comparison"]=put(out/"COMPLETE_CANONICAL_MATCHING_DIFFERENCES.json",dict(compared_case_ids=overlap,differences=pair,qualification_transferred_between_roles=False))
 for e in list(watched.values()):read(e)
 R.update(status="PASS_COMPLETE_ORIGINAL3043_CENSUS_VERIFICATION_ONLY",population=3043,reference=q["reference_observations"],prior544_matched=544,old179_matched=179,roles=summaries,products=products,strict_diff_body=pin(diff_body.encode()),watched_inputs=watched)
except BaseException as e:R.update(status="FAIL_ORIGINAL3043_CENSUS",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-started
rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,native_executed=False))
print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_COMPLETE_ORIGINAL3043_CENSUS_VERIFICATION_ONLY"else 1)
