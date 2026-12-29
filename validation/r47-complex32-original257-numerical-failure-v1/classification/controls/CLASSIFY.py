#!/usr/bin/env python3
"""Recheck complete existing257 observations and classify every strict difference."""
import ast,collections,hashlib,json,os,pathlib,re,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60);started=time.monotonic()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=pathlib.Path(e["path"]);assert p.is_file()and not p.is_symlink()
 b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
raw=pathlib.Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw);read(q["controller"])
O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(name,v):
 b=v if isinstance(v,bytes)else enc(v);p=O/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return {"path":str(p),**pin(b)}
put("REQUEST.raw.json",raw)
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("records-only")
 if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical fallback")
sys.addaudithook(audit)
cases=json.loads(read(q["cases"]));expected=json.loads(read(q["expected"]));selection=json.loads(read(q["selection"]))
ids=[c["id"]for c in cases];assert len(ids)==257 and ids==selection["ids"]==[r["case_id"]for r in expected]
assert selection["cases"]==q["cases"]and selection["expected"]==q["expected"]
text=read(q["strict_comparer"]).decode();fn=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="diff"];assert len(fn)==1
node=fn[0];whole_diff="".join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno]);ns={};exec(compile(whole_diff,q["strict_comparer"]["path"],"exec"),ns);diff=ns["diff"]
roles={};native_reports={};datasets={}
for role,row in q["roles"].items():
 R=json.loads(read(row["report"]));assert R["client_kind"]==role and R["counts"]["cases"]==R["counts"]["observed"]==257 and R.get("failure")is None
 assert R["Owner_capture_executed"]is False and R["wire_replay_executed"]is False and len(R["batches"])==len(R["actual_children"])==3
 for b in R["batches"]:
  t=b["native_terminal"];assert b["status"]=="PASS_NATIVE_EOF_CAPTURE_ONLY"and t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and not t["cleanup_errors"]
  assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
 got=json.loads(read(R["observations"]));ds=json.loads(read(R["differences"]));assert [v["case_id"]for v in got]==ids
 actual=[]
 for c,e,a in zip(cases,expected,got):
  f=diff(e,a)
  if f:actual.append({"case":c,"fields":f,"expected":e,"actual":a})
 assert actual==ds
 counts={"cases":257,"observed":257,"matched":257-len(actual),"mismatched":len(actual),"fields":sum(len(r["fields"])for r in actual),"values":sum(a["kind"]=="value"for a in got),"errors":sum(a["kind"]=="error"for a in got)}
 assert counts==R["counts"]
 roles[role]={"report":row["report"],"observations":R["observations"],"differences":R["differences"],"counts":counts,"all_original_strict_differences_recomputed_equal":True,"native_elapsed_seconds":R["elapsed_seconds"],"native_status":R["status"]}
 native_reports[role]=R;datasets[role]=(got,ds)
assert datasets["canonical"]==datasets["matching"]
got,ds=datasets["canonical"];by_id={r["case"]["id"]:r for r in ds};rows=[];groups={};first_ids={};field_paths=collections.Counter();warning_rows=[];phase_errors={}
def add(name,key,cid):
 g=groups.setdefault(name,{})
 g.setdefault(str(key),[]).append(cid)
def normalized(path):return re.sub(r"/[0-9]+(?=/|$)","/*",path)
def small_case(c):return {k:c[k]for k in("id","source","target","rank","shape","base_shape","layout","memory_format","requires_grad","copy","no_grad","mutation","as_strided","permutation")}
for index,(c,e,a)in enumerate(zip(cases,expected,got)):
 cid=c["id"];d=by_id.get(cid);fields=[]if d is None else d["fields"]
 nonwarning=[v for v in fields if "warnings"not in v["path"]]
 warning_only=bool(fields)and not nonwarning
 row={"case_id":cid,"original_member_index":index,"case":c,"actual_kind":a["kind"],"actual_stage":a.get("stage"),"actual_error":a.get("error"),"field_count":len(fields),"nonwarning_field_count":len(nonwarning),"warning_only":warning_only,"fields":fields}
 rows.append(row)
 add("rank",c["rank"],cid);add("target",c["target"],cid);add("original_layout",c["layout"],cid);add("memory_format",c["memory_format"],cid);add("group",c["group"],cid)
 add("rank_target_actual_kind",(c["rank"],c["target"],a["kind"]),cid);add("actual_stage_kind",(a["kind"],a.get("stage")),cid)
 add("warning_only",warning_only,cid);add("empty_shape",any(n==0 for n in c["shape"]),cid)
 if warning_only:first_ids.setdefault("warning_only",cid)
 if a["kind"]=="error":
  key=(a.get("stage"),a["error"]["type"],a["error"]["message"]);add("complete_early_error",key,cid);first_ids.setdefault("early_error:"+str(key),cid)
 for f in fields:
  field_paths[(f["reason"],normalized(f["path"]))]+=1
  if "warnings"in f["path"]:warning_rows.append({"case_id":cid,"path":f["path"],"reason":f["reason"],"expected":f["expected"],"actual":f["actual"]})
  elif a["kind"]=="value":
   if f["path"].endswith("/raw_hex"):label="value_raw"
   elif f["path"].endswith("/version"):label="version"
   elif "graph_"in f["path"]:label="graph"
   elif c["memory_format"]in("channels_last","channels_last_3d"):label="format"
   else:label="other_nonwarning_value"
   first_ids.setdefault(label,cid)
  for side in("actual",):
   value=f[side]
   if isinstance(value,dict)and value.get("kind")=="error":
    er=value["error"];key=(normalized(f["path"]),er.get("type"),er.get("message"))
    phase_errors.setdefault(str(key),set()).add(cid)
 add("nonwarning_value_case",a["kind"]=="value"and bool(nonwarning),cid)
grouped={name:{key:{"count":len(v),"ids":v}for key,v in sorted(values.items())}for name,values in groups.items()}
census=put("COMPLETE257_DIFFERENCE_CENSUS.json",{"schema":"r47.complex32.original257.complete-difference-census.v1","roles":roles,"case_order":ids,"rows":rows,"groups":grouped,"field_paths":[{"reason":k[0],"path_pattern_for_grouping_only":k[1],"count":v}for k,v in sorted(field_paths.items())],"nested_actual_errors":{k:{"count":len(v),"ids":sorted(v)}for k,v in sorted(phase_errors.items())},"all778_original_field_values_preserved":True,"normalization_used_for_comparison":False})
first={}
for label,cid in first_ids.items():
 index=ids.index(cid);first[label]={"case":cases[index],"expected":expected[index],"actual":got[index],"fields":by_id[cid]["fields"],"native_frame_evidence_index":index}
first["case792"]={"case":cases[ids.index(792)],"expected":expected[ids.index(792)],"actual":got[ids.index(792)],"fields":by_id[792]["fields"],"native_frame_evidence_index":ids.index(792)}
fp=put("FIRST_WHOLE_DIFFERENCES.json",first);wp=put("ALL_WARNING_DIFFERENCES.json",{"schema":"r47.complex32.original257.warning-differences.v1","warnings":warning_rows,"strict_warning_comparison_unchanged":True,"warn_always_enabled_by_frozen_native_worker":True})
for role,row in q["roles"].items():
 assert json.loads(read(row["report"]))==native_reports[role]
 for name in("observations","differences"):read(native_reports[role][name])
read(q["cases"]);read(q["expected"]);read(q["selection"]);read(q["strict_comparer"])
report={"schema":"r47.complex32.original257.difference-classification-report.v1","status":"PASS_RECORDS_ONLY_COMPLETE257_STRICT_RECOMPARISON_AND_CLASSIFICATION","native_result":"FAIL_ORIGINAL257_C32_NUMERICAL_DIFFERENCES","controller":q["controller"],"inputs":q,"roles":roles,"counts":roles["canonical"]["counts"],"both_OBS_whole_bytes_equal":roles["canonical"]["observations"]["sha256"]==roles["matching"]["observations"]["sha256"],"both_DIFF_whole_bytes_equal":roles["canonical"]["differences"]["sha256"]==roles["matching"]["differences"]["sha256"],"same_complete_observations_and_differences":True,"groups":{k:v for k,v in grouped.items()if k not in("rank_target_actual_kind",)},"nested_actual_errors":{k:{"count":len(v),"ids":sorted(v)}for k,v in sorted(phase_errors.items())},"field_path_counts":[{"reason":k[0],"path_pattern_for_grouping_only":k[1],"count":v}for k,v in sorted(field_paths.items())],"original_strict_diff_whole_pin":pin(whole_diff.encode()),"census":census,"first_whole_differences":fp,"all_warning_differences":wp,"native_executed":False,"Torch_executed":False,"numeric_results_recomputed":False,"Owner_capture_replay_qualification":False,"reference_or_comparison_normalization":False,"elapsed_seconds":time.monotonic()-started,"budget":{"cpu_seconds":60,"wall_alarm_seconds":60,"address_space_bytes":2147483648,"cgroup_limit_claimed":False}}
rp=put("REPORT.json",report)
print(json.dumps({"status":report["status"],"report":rp,"counts":report["counts"],"warning_only":grouped["warning_only"],"early_errors":grouped.get("complete_early_error",{}),"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
