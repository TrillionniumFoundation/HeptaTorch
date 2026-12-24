import sys
if sys.flags.optimize:raise RuntimeError('Python assertions must remain enabled')
"""Recompute every stored fixed qualification with its frozen comparison policy."""
import argparse,ast,hashlib,json,os,subprocess,sys,types
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args();R=Path(a.package).resolve();O=Path(a.output).resolve();assert not O.exists();O.mkdir(parents=True)
 inventory=json.loads((R/"RESTORATION.json").read_bytes())["files"]
 def raw(e):
  p=R/e["path"];assert not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};assert {k:inventory[e["path"]][k]for k in("bytes","sha256")}==pin(b);return b
 def read(e):return json.loads(raw(e))
 I=json.loads((R/"QUALIFICATION_INDEX.json").read_bytes());Q=json.loads((R/"PACKAGE.json").read_bytes());out={}
 def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 projection=json.loads((R/"CONTROL_BINDING_PROJECTION.json").read_bytes());assert len(projection["records"])==17
 seen=set()
 for entry in projection["records"]:
  assert entry["label"]in("elu410","shrink392","tanhshrink200","prelu272","saved32","frac168","conv300","adam96")and entry["record"]in("reference","actual","baseline")and(entry["record"]!="baseline"or entry["label"]=="frac168")and entry["changed_fields"]==["plan_sha256"]
  key=(entry["label"],entry["record"]);assert key not in seen;seen.add(key)
  plan=raw(entry["published_plan"]);assert entry["after_value"]==pin(plan)["sha256"]and entry["before_value"]==entry["original_plan"]["sha256"]
  oldraw=raw(entry["before"]);old=json.loads(oldraw);now=read(entry["after"]);assert now["plan_sha256"]==entry["after_value"]and old["plan_sha256"]==entry["before_value"]
  restored=dict(now);restored["plan_sha256"]=entry["before_value"];assert enc(restored)==oldraw and now["cases"]==old["cases"]and pin(enc(now["cases"]))==entry["cases"]
  assert I[entry["label"]]["files"][entry["record"]]==entry["after"]and I[entry["label"]]["files"]["plan"]==entry["published_plan"]
 assert seen==({(label,kind)for label in("elu410","shrink392","tanhshrink200","prelu272","saved32","frac168","conv300","adam96")for kind in("reference","actual")}|{("frac168","baseline")})

 for label,suite in I.items():
  f=suite["files"];expected=suite["cases"];expected_passed=suite["passed"];assert expected_passed==expected
  if label in("mish152","hard252","root324","normalization494","softplus200","softsign200","elu410","shrink392","tanhshrink200","prelu272","saved32","frac168","conv300","adam96"):
   for name in("plan","reference","actual","comparator"):raw(f[name])
   target=O/(label+"-COMPARISON.json");argv=[sys.executable,"-I","-B","-S",str(R/f["comparator"]["path"]),"--plan",str(R/f["plan"]["path"]),"--reference",str(R/f["reference"]["path"]),"--"+("native"if label=="normalization494"else"actual"),str(R/f["actual"]["path"]),"--output",str(target)]
   process=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=120)
   (O/(label+".stdout")).write_bytes(process.stdout);(O/(label+".stderr")).write_bytes(process.stderr)
   assert process.returncode==0 and not process.stderr
   result=json.loads(target.read_bytes());before=read(f["comparison"]);count=result["count"]if label=="mish152"else result["cases"]
   assert count==expected and result["passed"]==expected_passed
   rowkey="cases"if label=="mish152"else"rows";assert result[rowkey]==before[rowkey]
   out[label]={"cases":count,"passed":result["passed"],"failed":count-result["passed"],"original_comparer":pin(raw(f["comparator"])),"complete_rows_equal":True,"comparer_exit_code":process.returncode}
   if label=="frac168":
    baseline_target=O/"frac168-BASELINE-COMPARISON.json";baseline_argv=list(argv);baseline_argv[baseline_argv.index("--actual")+1]=str(R/f["baseline"]["path"]);baseline_argv[baseline_argv.index("--output")+1]=str(baseline_target)
    bp=subprocess.run(baseline_argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=120)
    (O/"frac168-baseline.stdout").write_bytes(bp.stdout);(O/"frac168-baseline.stderr").write_bytes(bp.stderr);assert bp.returncode==1 and not bp.stderr
    bc=json.loads(baseline_target.read_bytes());stored=read(f["baseline_comparison"]);assert bc["cases"]==168 and bc["passed"]==89 and bc["rows"]==stored["rows"]
    oldcases=read(f["baseline"])["cases"];newcases=read(f["actual"])["cases"];assert len(oldcases)==len(newcases)==168
    assert [x["id"]for x in oldcases]==[x["id"]for x in newcases]
    import copy
    changed=[]
    for old,new in zip(oldcases,newcases):
     if old["semantic"]!=new["semantic"]:
      restored=copy.deepcopy(new["semantic"]);assert old["semantic"]["backward"]["base_gradient"]["version"]==0 and restored["backward"]["base_gradient"]["version"]==1
      restored["backward"]["base_gradient"]["version"]=0;assert restored==old["semantic"];changed.append(old["id"])
    assert changed==[r["id"]for r in bc["rows"]if not r["passed"]]and len(changed)==79
    out[label]["baseline_comparer_recomputed"]=True;out[label]["all79_real_incoming_alias_defects_closed"]=True;out[label]["other_semantics_and89_passes_preserved"]=True;out[label]["new_population"]=True
  elif label.startswith(("hardsigmoid","hardswish")):
   P=read(f["plan"]);E=read(f["reference"]);A=read(f["actual"]);before=read(f["comparison"])
   assert [c["id"]for c in P["cases"]]==[c["id"]for c in E["cases"]]==[c["id"]for c in A["cases"]]
   comp=types.ModuleType("frozen");exec(compile(raw(f["comparator"]),f["comparator"]["path"],"exec"),comp.__dict__);comp.P=P;rows=[]
   for e,n in zip(E["cases"],A["cases"]):
    ds,m,count=comp.compare(e.get("observation"),n.get("observation"))
    ok=n["status"]=="PASS_OBSERVATION"and n.get("audit")is True and n.get("owner",{}).get("only_descriptor_pages_remain")is True and n.get("replay",{}).get("all_wire_bytes_equal")is True
    rows.append(dict(id=n["id"],passed=not ds and ok,differences=ds,owner_and_fresh_replay=ok,numerical_fields=count,maximum_absolute_difference=m,runtime_errors={k:n[k]for k in("stage","error","cleanup_error","replay_error","close_error")if k in n}))
   assert rows==before["rows"]and len(rows)==expected and all(r["passed"]for r in rows)
   out[label]={"cases":expected,"passed":expected,"original_comparer":pin(raw(f["comparator"])),"complete_rows_equal":True,"numerical_fields":sum(r["numerical_fields"]for r in rows)}
  else:
   assert label=="messages42";P=read(f["PLAN.json"]);run=raw(f["run.py"]).decode();tree=ast.parse(run);need=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="need"];assert len(need)==1
   env={"reports":{"native":read(f["native_report"]),"torch":read(f["torch_report"])},"q":{"plan":P}}
   exec(compile(ast.Module(body=need,type_ignores=[]),"original-need","exec"),env)
   start=run.index("import math\nerrors=[];compared=[];checks=0;max_abs=0.0");end=run.index("traces=sorted(",start)
   exec(compile(run[start:end],"original-comparison-body","exec"),env)
   saved=read(f["actual"]);assert not env["errors"]and len(env["compared"])==expected==42 and env["checks"]==saved["numerical_fields"]==5460 and env["max_abs"]==saved["maximum_absolute_difference"]==0
   assert saved["fresh_native_wire_replays"]==42 and saved["owner_audits"]==168
   out[label]={"cases":42,"passed":42,"numerical_fields":5460,"maximum_absolute_difference":0,"stored_owner_audits":168,"stored_fresh_wire_replays":42,"original_comparison_body":pin(run[start:end].encode())}
 assert sum(v["cases"]for v in out.values())==3918 and sum(v["passed"]for v in out.values())==3918 and len(out)==19
 assert sum(v["cases"]for k,v in out.items()if k not in("frac168","conv300","adam96"))==sum(v["passed"]for k,v in out.items()if k not in("frac168","conv300","adam96"))==3354
 assert out["frac168"]["cases"]==168 and out["frac168"]["passed"]==168 and out["frac168"]["failed"]==0
 result={"status":"PASS_STORED_ALL3918_RESULTS_RECOMPUTED","behavior_status":"PASS_FIXED3918_ON_3E37","native":Q["native"],"cases":3918,"passed":3918,"failed":0,"original_population_cases":3354,"original_population_passed":3354,"new_Frac_cases":168,"new_Frac_passed":168,"Conv2d_cases":300,"Conv2d_passed":300,"Adam_cases":96,"Adam_passed":96,"suites":out,"native_or_Torch_executed":False,"original_Owner_and_replay_records_verified":True,"full_pytorch_rewrite_complete":False}
 b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(O/"REPORT.json").write_bytes(b);print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
