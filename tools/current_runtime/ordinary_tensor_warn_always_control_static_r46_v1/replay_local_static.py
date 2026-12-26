#!/usr/bin/env python3
"""Offline global-warning transform and complete recorded protocol/Owner validation."""
import argparse,ast,base64,collections,functools,hashlib,json,lzma,pathlib,struct,sys,types,zlib
ROOT=pathlib.Path(__file__).resolve().parent
def require(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def readpath(p):
 p=pathlib.Path(p);s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular exact file");return p.read_bytes()
def raw(rel):return readpath(ROOT/rel)
def js(rel):return json.loads(raw(rel))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(ROOT/rel);sys.modules[name]=m;exec(compile(raw(rel),str(ROOT/rel),"exec"),m.__dict__);return m
@functools.lru_cache(maxsize=3)
def bundle(rel):return js(rel)["files"]
def artifact(group,rel):
 e=INDEX[group][rel];a=bundle(e["bundle"])[rel]
 require(a["encoding"]=="zlib+base64" and all(a[k]==e[k]for k in ("original","published")),"logical bundle index")
 z=base64.b64decode(a["data"],validate=True);d=zlib.decompressobj();b=d.decompress(z)+d.flush()
 require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(b)==e["published"],"whole evidence bytes")
 return b
def obj(group,rel):return json.loads(artifact(group,rel))
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  require(b[at:at+8]==magic and at+16<=len(b),"complete frame header");n=struct.unpack_from("<Q",b,at+8)[0]
  require(32<=n<=1048576 and at+16+n<=len(b),"bounded full frame");out.append(b[at+16:at+16+n]);at+=16+n
 require(at==len(b),"whole frame stream");return out
def inverse(d):
 b=d["whole_before"].encode();a=d["whole_after"].encode();cur=b
 for e in reversed(d["exact_edits"]):
  at=e["before_offset"];v=e["whole_before"].encode();require(cur[at:at+len(v)]==v,"forward exact span");cur=cur[:at]+e["whole_after"].encode()+cur[at+len(v):]
 require(cur==a,"complete forward inverse record")
 for e in reversed(d["exact_edits"]):
  at=e["after_offset"];v=e["whole_after"].encode();require(cur[at:at+len(v)]==v,"reverse exact span");cur=cur[:at]+e["whole_before"].encode()+cur[at+len(v):]
 require(cur==b,"complete reverse inverse record")
def original_dump(n):
 kw={"show_empty":True}if "show_empty"in(ast.dump.__kwdefaults__ or {})else{}
 return ast.dump(n,include_attributes=False,**kw)
def check_terminal(t):
 require(t["exit_code"]==0 and t["clean_eof"] and t["process_stopped"] and not t["cleanup_errors"] and t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"clean original native terminal")
def all_inverses(x):
 count=0
 if isinstance(x,dict):
  if {"whole_before","whole_after","exact_edits"}<=set(x):
   inverse(x);count+=1
  elif {"whole_before_utf8","whole_after_utf8","edits"}<=set(x):
   b=x["whole_before_utf8"].encode();a=x["whole_after_utf8"].encode();cur=b
   for e in reversed(x["edits"]):
    at=e["before_start"];old=e["before"].encode();require(cur[at:at+len(old)]==old,"original inverse forward span");cur=cur[:at]+e["after"].encode()+cur[at+len(old):]
   require(cur==a,"original inverse full forward")
   for e in reversed(x["edits"]):
    at=e["after_start"];old=e["after"].encode();require(cur[at:at+len(old)]==old,"original inverse backward span");cur=cur[:at]+e["before"].encode()+cur[at+len(old):]
   require(cur==b,"original inverse full backward");count+=1
  for v in x.values():count+=all_inverses(v)
 elif isinstance(x,list):
  for v in x:count+=all_inverses(v)
 return count
def main():
 global INDEX
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args();out=pathlib.Path(a.output).resolve()
 require(not out.exists() and out!=ROOT and ROOT not in out.parents,"fresh output outside package")
 files=js("LOCK.json")["files"];actual={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}
 require(actual==set(files)|{"LOCK.json","MANIFEST.json"},"complete package membership")
 for rel,e in files.items():
  b=raw(rel);require(pin(b)=={k:e[k]for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"whole public member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"complete manifest")
 def audit(event,args):
  if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no process or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
 T=load("warning_original_T","code/TRANSFORM.py");V=load("warning_original_V","code/INDEPENDENT_VERIFIER.py")
 bt=raw("client/before/heptatorch/_tensor.py");at=raw("client/after/heptatorch/_tensor.py")
 bi=raw("client/before/heptatorch/__init__.py");ai=raw("client/after/heptatorch/__init__.py")
 require(T.transform(bt,bi)==(at,ai) and T.inverse(at,ai)==(bt,bi),"original complete T forward and inverse")
 contract=js("upstream/FIXED_IMPLEMENTATION_CONTRACT.json");S=js("static/REPORT.json")
 require(V.verify(bt,at,bi,ai,contract)==S["facts"],"original independent whole-client verifier")
 manifest=js("static/CLIENT14_MANIFEST.json")
 require(len(manifest["before"])==len(manifest["after"])==14 and manifest["other12_exact"] and manifest["only_changed_clients"]==["heptatorch/__init__.py","heptatorch/_tensor.py"],"exact14 two-client overlay")
 for rel,e in manifest["before"].items():
  b=raw("client/before/"+rel);v=at if rel=="heptatorch/_tensor.py"else(ai if rel=="heptatorch/__init__.py"else b)
  require(pin(b)=={k:e[k]for k in ("bytes","sha256")} and pin(v)=={k:manifest["after"][rel][k]for k in ("bytes","sha256")},"every complete client identity")
 negative=[]
 mutations=[
 ("flag-default-true",at.replace(b"_WARN_ALWAYS = False",b"_WARN_ALWAYS = True",1),ai),
 ("scalar-bypass-false",at.replace(b"if is_warn_always_enabled():\n        return True",b"if is_warn_always_enabled():\n        return False",1),ai),
 ("setter-loose-bool",at.replace(b"if type(b) is not bool:",b"if not isinstance(b, bool):",1),ai),
 ("transpose-once-inverted",at.replace(b"if key in _TRANSPOSE_WARNED:",b"if key not in _TRANSPOSE_WARNED:",1),ai),
 ("lost-export",at,bi),
 ("scalar-body-edited",at.replace(b"only one element tensors can be converted to Python scalars",b"changed count error",1),ai)]
 for label,mt,mi in mutations:
  require((mt,mi)!=(at,ai),"same original negative mutation")
  try:V.verify(bt,mt,bi,mi,contract)
  except ValueError as exc:negative.append(dict(label=label,rejected=True,error=str(exc)))
  else:raise ValueError("negative accepted "+label)
 require(negative==S["negative_controls"],"all six original rejection predicates")
 ni=0
 for rel in ("static/COMPLETE14_WARNING_FORWARD_INVERSE.json","static/CONTROL_AND_PARENT_REPAIR.json","static/ALL_CONTROL_AND_REQUEST_EXACT_INVERSES.json"):
  ni+=all_inverses(js(rel))
 require(ni>=7,"original complete inverses present")
 projection=js("IDENTITY_PROJECTION.json")
 require(projection["raw_JSON_numbers_reformatted"]is False and projection["raw_owner_uint64_projected"]is False and projection["binary_frames_projected"]is False,"no numerical projection")
 for group,entries in INDEX.items():
  for rel,e in entries.items():
   require(pin(artifact(group,rel))==e["published"],"entire indexed evidence")
   if rel.endswith((".frames.bin",".owner.xz")):require(e["original"]==e["published"],"original binary evidence unchanged")
 sys.path.insert(0,str(ROOT/"code"))
 common=load("ITEM_COMMON","code/ITEM_COMMON.py");wc=load("WARNING_COMMON","code/WARNING_COMMON.py")
 ext=load("WARNING_EXTENDED_META","code/WARNING_EXTENDED_META.py");pr=load("WARNING_PROJECT_META","code/WARNING_PROJECT_META.py")
 native=load("warning_recorded_native","client/before/heptatorch/_native.py");owner=load("warning_original_owner","code/owner/owner_observer.py")
 cp=raw("upstream/common_utils.py");cu=ast.parse(cp);tc=[x for x in cu.body if isinstance(x,ast.ClassDef)and x.name=="TestCase"];require(len(tc)==1,"original TestCase")
 require(len([n for n in tc[0].body if isinstance(n,ast.FunctionDef)and n.name=="assertEqual"])==1,"original whole assertEqual")
 test=raw("upstream/FIXED_test_torch.py");methods=[n for n in ast.walk(ast.parse(test))if isinstance(n,ast.FunctionDef)and n.name=="test_tensor_with_grad_to_scalar_warning"]
 contexts=[n for n in cu.body if isinstance(n,ast.FunctionDef)and n.name=="set_warn_always_context"]
 require(len(methods)==len(contexts)==1 and methods[0].decorator_list==[],"whole original method and context")
 method=methods[0];method_text=ast.get_source_segment(test.decode(),method);ctx=ast.get_source_segment(cp.decode(),contexts[0])
 require(len([n for n in ast.walk(method)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr in("assertEqual","assertTrue","assertIn")])==3,"all original three assertions")
 cmp=obj("comparison","REPORT.json")
 require(cmp["status"]=="PASS_GLOBAL_WARNING_ORIGINAL_COMPARISON" and cmp["original_assertEqual_comparisons"]==484 and cmp["reference_observations"]==242 and cmp["candidate_failed"]==0 and cmp["baseline_failures_preserved"]==145,"actual original484 comparison")
 require(cmp["unchanged_original_math_pow_executions"]==7 and cmp["unchanged_original_math_pow_assertions"]==21,"exact original method count")
 for rel in ("code/REFERENCE_META.py","code/COMPARE_WARNING_FINAL.py"):
  src=raw(rel);calls=[n for n in ast.walk(ast.parse(src))if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="assertEqual"]
  require(calls and all(not n.keywords for n in calls),"original default comparison arguments")
  require(b"case.precision==0 and case.rel_tol==0"in src,"original comparator tolerances")
 require(pin(cp)=={k:cmp["inputs"]["common_utils"][k]for k in("bytes","sha256")},"original comparer complete source")
 scenarios=list(wc.SCENARIOS)+list(ext.EXTENDED_SCENARIOS);counts={};evidence={};total=0;matches={"baseline":0,"candidate":0};math_executions=0
 for sc in scenarios:
  ref=obj("reference/"+sc,"REPORT.json");steps=ext.get_steps(sc);counts[sc]=len(steps)
  require(ref["status"]=="PASS_WARNING_REFERENCE_EXECUTION" and ref["scenario"]==sc and ref["count"]==len(steps),"complete selected fresh reference")
  require([x["spec"]for x in ref["records"]]==steps and len({x["id"]for x in steps})==len(steps),"original action order")
  require(len(ref["original_eleven_checks"])==11 and all(ref["original_eleven_checks"].values()),"all original11 oracle predicates")
  om=ref["original_method"]
  require(om["method"]==method_text and om["context"]==ctx and om["assertions"]==3 and om["decorators"]==[] and om["method_ast_sha256"]==hashlib.sha256(original_dump(method).encode()).hexdigest(),"exact full original method and context")
  require(ref["original_method_executed"]==(sc!="api_threads"),"original scope");math_executions+=int(ref["original_method_executed"])
  for label in ("baseline","candidate"):
   group=label+"/"+sc;r=obj(group,"REPORT.json");expected_status="PASS_WARNING_NATIVE"if label=="candidate"else"FAIL_WARNING_CONTRACT"
   require(r["status"]==expected_status and r["test_execution_complete"] and r["count"]==len(steps) and len(r["records"])==len(r["owner_checks"])==len(steps),"full native scenario")
   require(r["scenario"]==sc and r["client_version"]==label and r["Torch_framework_loaded"] and not r["Torch_product_kernels_permitted"] and not r["full_suite_qualification"],"accurate native scope")
   require({k:r["capture_report"][k]for k in("bytes","sha256")}==INDEX["reference/"+sc]["REPORT.json"]["original"],"same original selected reference")
   require(r["native"]["sha256"]==js("RESULTS_AND_BOUNDARY.json")["native"]["sha256"],"same actual5a image")
   check_terminal(r["native_terminal"]);check_terminal(r["replay_terminal"])
   req=artifact(group,"native/transport/requests.frames.bin");res=artifact(group,"native/transport/responses.frames.bin")
   require(req==artifact(group,"replay/requests.frames.bin") and res==artifact(group,"replay/responses.frames.bin"),"all original/replay raw frames equal")
   rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");require(len(rf)==len(sf)==r["frames"],"whole paired frames")
   decoded=[native._parse_response(v)for v in sf]
   entries=cmp["comparisons"][sc]["comparisons"][label]["entries"];npass=0
   for rr,row,cc,oc,ce in zip(ref["records"],r["records"],r["command_checks"],r["owner_checks"],entries):
    require(rr["spec"]==row["spec"] and row["spec"]["id"]==cc["id"]==oc["id"]==ce["id"],"complete native action identity")
    actual_obs=pr.project_observation(row["observation"]);expected_obs=pr.project_observation(rr["observation"]);equal=actual_obs==expected_obs
    require(actual_obs==row["projected_observation"] and row["matches_reference"]==equal and ce["status"]==("PASS"if equal else"FAIL"),"recorded exact original comparator outcome")
    npass+=int(equal);total+=1
    commands=[c for frame in rf[row["frame_start"]:row["frame_end"]]for c in common.commands(frame)]
    require([c[0]for c in commands]==cc["codes"],"all complete original command spans")
    step=row["spec"]
    if step["operation"]in("get","set","arity","thread_set_get","thread_get")or(step["operation"]=="invalid"and step["label"]!="tensor"):require(not commands,"client-only API controls")
    require(oc["frame_start"]==row["frame_start"] and oc["frame_end"]==row["frame_end"] and oc["full84_and_all8_tables_captured"]==(oc["after"]is not None),"complete actual Owner capture index")
   require(npass==r["matched"] and len(steps)-npass==r["failed"],"actual native counts");matches[label]+=npass
   rows=obj(group,"native/owners/index.json");replay=r["owner_replay"]
   require(len(rows)==replay["reads"]==replay["expected_reads"]==r["owner_summary"]["full_owner_reads"] and replay["status"]=="PASS" and len(replay["records"])==len(rows),"every original Owner read")
   @functools.lru_cache(maxsize=4)
   def owner_bytes(rel):
    d=lzma.LZMADecompressor();b=d.decompress(artifact(group,"native/owners/"+rel));require(d.eof and not d.unused_data,"whole Owner xz");return b
   for row,rr in zip(rows,replay["records"]):
    b=owner_bytes(row["raw"]);require(len(b)==row["length"]==rr["bytes"] and hashlib.sha256(b).hexdigest()==row["sha256"]==rr["sha256"] and rr["equal"],"entire original and replay Owner equality")
    mem=owner.Memory(b);census=obj(group,"native/owners/"+row["census"]["path"])
    tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
    nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
    require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all8/all84 exact original census")
   for oc in r["owner_checks"]:
    for side in ("before","after"):
     if oc[side]is not None:require(oc[side]in rows,"exact before/after capture membership")
   first=owner.Memory(owner_bytes(rows[0]["raw"]));roots=owner.live_rows(first,1);require(len(roots)==1,"first original root")
   token,row=next(iter(roots.items()));node=first.node(token)
   owner.descriptor_only_contract(owner_bytes(rows[-1]["raw"]),row[6],node[27],node[28]);owner_bytes.cache_clear()
   evidence[group]=dict(frames=len(rf),owner_reads=len(rows),matched=r["matched"],failed=r["failed"],native_exit=0,replay_exit=0)
 require(total==484 and sum(counts.values())==242 and matches=={"baseline":97,"candidate":242} and math_executions==7,"complete original counts")
 authorities=js("ACTUAL_AUTHORITIES.json")
 for role,e in authorities.items():
  g="authority/"+role;ex=obj(g,"exit.json");req=obj(g,"request.json");w=obj(g,"exit.witness.json")
  require(ex["exit_code"]==e["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["cancelled"] and not ex["timed_out"],"actual terminal")
  require(all(x["job_id"]==e["job_id"] and x["launch_nonce"]==e["nonce"]for x in(ex,req,w)),"exact alias identity")
  require(w["exit_sha256"]==INDEX[g]["exit.json"]["original"]["sha256"],"original exit witness hash")
  require(("stdin.bin"not in INDEX[g])==e["no_stdin_supplied"]==(req.get("stdin_path")is None),"exact original stdin absence or presence")
  for stream in("stdout","stderr"):
   b=artifact(g,stream+".log");require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(b) and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream]is None,"complete actual durable logs")
  if e["status"]is not None:
   require(not artifact(g,"stderr.log") and json.loads(artifact(g,"stdout.log"))["status"]==e["status"],"original complete terminal status")
  else:
   require(e["kind"]=="packaging_failure" and e["expected_exit"]==1 and not artifact(g,"stdout.log") and e["failure_signature"].encode()in artifact(g,"stderr.log"),"complete original packaging failure")
 out.mkdir(parents=True,exist_ok=False)
 report=dict(status="PASS_PORTABLE_GLOBAL_WARNING_STATIC_REPLAY",package_files=len(actual),client_members=14,changed_clients=2,reference_observations=242,recorded_actual=evidence,original_assertEqual_comparisons=484,baseline_failures_preserved=145,candidate_failures=0,original_math_pow=dict(executions=7,assertions=21),original_control_inverses=ni,actual_authorities=len(authorities),original_negative_controls=negative,raw_owner_uint64_preserved=True,canonical_overlay_not_SOURCE_client=True,full_SOURCE_qualification=False,executed_now=dict(native=False,Torch=False,source=False,compiler=False,cold=False))
 b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"complete report")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
