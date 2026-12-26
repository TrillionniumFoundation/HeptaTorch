import ast,copy,difflib,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
Q=json.loads(sys.stdin.buffer.read())
O=Path(Q["output"])
assert O.is_absolute() and O.as_posix().startswith("/recorded-workspace-0001/HeptaTorch-work/r46-f32-mean-owned-query-fixed-trip-capacity-precision-v1/")
O.mkdir(parents=True,exist_ok=False)
INPUTS={};OUTPUTS={};LOCAL_INPUTS={}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","socket.__new__","socket.connect"):
  raise PermissionError("local static preparation cannot execute external programs or use network")
 if event=="open":
  path,mode,flags=args
  write=(isinstance(mode,str)and any(c in mode for c in "wax+"))or(isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
  if write:
   assert isinstance(path,(str,bytes,os.PathLike))
   p=Path(os.fsdecode(path)).absolute();assert p==O or O in p.parents,("isolated output write",str(p))
 if event in("os.remove","os.rmdir","os.rename","os.replace","os.link","os.symlink"):
  raise PermissionError("no mutation of existing files")
 if event=="os.mkdir":
  p=Path(os.fsdecode(args[0])).absolute();assert p==O or O in p.parents
sys.addaudithook(audit)
def content_pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read_pin(p):
 assert p["path"]in LOCAL_INPUTS,("missing exact transferred input",p["path"])
 local=LOCAL_INPUTS[p["path"]];assert local["original_pin"]==p
 path=Path(local["local_copy"]["path"]);s1=path.lstat();assert stat.S_ISREG(s1.st_mode)and s1.st_nlink==1
 b=path.read_bytes();s2=path.lstat()
 assert(s1.st_dev,s1.st_ino,s1.st_size,s1.st_mtime_ns,s1.st_ctime_ns)==(s2.st_dev,s2.st_ino,s2.st_size,s2.st_mtime_ns,s2.st_ctime_ns)
 assert content_pin(b)=={"bytes":p["bytes"],"sha256":p["sha256"]},str(path)
 INPUTS[p["path"]]=dict(local);return b
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 q=dict(path=str(p),**content_pin(b));OUTPUTS[name]=q;return q
def mod(name,raw):
 m=types.ModuleType(name);m.__file__=str(O/(name+".py"));exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def typed_functions(owner):
 out={}
 for m in re.finditer(rb"^fn (\w+)\([^\n]* entry\([^\n]*\)\n.*?^end\n",owner,re.M|re.S):
  name=m[1].decode();assert name not in out;out[name]=m[0]
 return out
def counts(raw):
 return dict(source_bytes=len(raw),signatures=len(re.findall(rb"^fn ",raw,re.M)),
  definitions=len(typed_functions(raw)),blocks=len(re.findall(rb"^block ",raw,re.M)),
  instructions=len(re.findall(rb"^  \w+:\w+ = ",raw,re.M)))
def assert_limit_counts(before,after,L):
 assert set(L)=={"blocks","blocks_per_function","functions","image_bytes","instructions","link_bytes","object_bytes","objects","parameters","results","source_bytes","stack_bytes","stack_path_bytes","stack_reserve_bytes"}
 assert L==Q["limits"]
 for raw in(before,after):
  co=counts(raw)
  assert co["source_bytes"]<=L["source_bytes"]and co["signatures"]<=L["functions"]and co["blocks"]<=L["blocks"]and co["instructions"]<=L["instructions"]
  for name,fn in typed_functions(raw).items():
   assert len(re.findall(rb"^block ",fn,re.M))<=L["blocks_per_function"]
   for params in re.findall(rb"^block \w+\(([^()]*)\)",fn,re.M):
    assert (len(params.split(b","))if params else 0)<=L["parameters"]
   h=re.match(rb"fn \w+\(([^()]*)\) -> \(([^()]*)\)",fn);assert h
   assert(len(h[1].split(b","))if h[1]else 0)<=L["parameters"]
   assert(len(h[2].split(b","))if h[2]else 0)<=L["results"]
try:
 for row in Q["transferred_inputs"]:
  p=row["original_pin"];raw=row["raw_utf8"].encode()
  assert content_pin(raw)=={"bytes":p["bytes"],"sha256":p["sha256"]}
  assert p["path"]not in LOCAL_INPUTS
  local=put("inputs/"+row["relative"],raw)
  LOCAL_INPUTS[p["path"]]=dict(original_pin=p,local_copy=local,transport="complete cached H read, exact original bytes, destination-only copy")
 prior=Q["prior_attempt"];prior_records={}
 for name,p in prior["six_files"].items():
  path=Path(p["path"]);s1=path.lstat();assert stat.S_ISREG(s1.st_mode)and s1.st_nlink==1
  raw=path.read_bytes();s2=path.lstat()
  assert tuple(getattr(s1,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))==tuple(getattr(s2,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
  assert content_pin(raw)=={k:p[k]for k in("bytes","sha256")}
  prior_records[name]=dict(pin=p,raw_utf8=raw.decode())
  put("original-failed-preparation/"+name,raw)
 oldQ=json.loads(prior_records["stdin.bin"]["raw_utf8"])
 oldR=json.loads(prior_records["request.json"]["raw_utf8"])
 oldE=json.loads(prior_records["exit.json"]["raw_utf8"])
 oldW=json.loads(prior_records["exit.witness.json"]["raw_utf8"])
 assert oldE["job_id"]==oldR["job_id"]==oldW["job_id"]==prior["job_id"]
 assert oldE["launch_nonce"]==oldR["launch_nonce"]==oldW["launch_nonce"]==prior["launch_nonce"]
 assert oldE["exit_code"]==1 and oldE["output_complete"]and oldE["output_durable"]
 assert oldW["exit_sha256"]==prior["six_files"]["exit.json"]["sha256"]
 assert prior_records["stdout.log"]["raw_utf8"]==""and prior_records["stderr.log"]["raw_utf8"]==prior["read"]["stderr"]["text"]
 assert oldR["args"]==["-I","-S","-B","-c",oldQ["controller"]]
 assert oldQ["transform"]==Q["transform"]and oldQ["verifier"]==Q["verifier"]
 def complete_text_inverse(before,after):
  prefix=0
  while prefix<min(len(before),len(after))and before[prefix]==after[prefix]:prefix+=1
  suffix=0
  while suffix<min(len(before),len(after))-prefix and before[len(before)-1-suffix]==after[len(after)-1-suffix]:suffix+=1
  old=before[prefix:len(before)-suffix if suffix else len(before)]
  new=after[prefix:len(after)-suffix if suffix else len(after)]
  edits=[]if before==after else[dict(offset=prefix,before=old,after=new)]
  working=before
  for e in edits:
   offset=e["offset"];assert working[offset:offset+len(e["before"])]==e["before"]
   working=working[:offset]+e["after"]+working[offset+len(e["before"]):]
  assert working==after
  for e in reversed(edits):
   offset=e["offset"];assert working[offset:offset+len(e["after"])]==e["after"]
   working=working[:offset]+e["before"]+working[offset+len(e["after"]):]
  assert working==before
  return dict(whole_before=before,whole_after=after,edits=edits,forward_and_reverse_equal=True)
 prior_repair=put("ORIGINAL_FAILED_PREPARATION_AND_WHOLE_REPAIR.json",dict(
  status="ORIGINAL_FULL1_PRESERVED_ONLY_EXTERNAL_CALL_CENSUS_CORRECTED",
  reason="Original controller counted all 1576 call sites as 958 external call relocations; fixed by exact membership in the complete113 definition set. Candidate T/V/HIA unchanged.",
  original_job=prior,complete_six_records=prior_records,
  controller_inverse=complete_text_inverse(oldQ["controller"],Q["controller"]),
  request_inverse=complete_text_inverse(enc(oldQ).decode(),enc(Q).decode()),
  original_runtime_stdin=prior_records["stdin.bin"]["raw_utf8"],
  corrected_all_call_counts=[1576,1590],corrected_external_call_counts=[958,967],
  corrected_internal_call_counts=[618,623]))
 baseline_raw=read_pin(Q["baseline_handoff"]);baseline=json.loads(baseline_raw)
 source_index_raw=read_pin(Q["baseline_source_index"]);source_index=json.loads(source_index_raw)
 assert source_index["functions"]==4410 and source_index["external_calls"]==24231
 owner=read_pin(Q["owner_before"])
 body=read_pin(Q["function_before"])
 parser_raw=read_pin(Q["parser"])
 measurement_raw=read_pin(Q["existing_measurement_report"]);measurement=json.loads(measurement_raw)
 assert baseline["static_source_index"]==Q["baseline_source_index"]
 assert source_index["source82"]["tools/current_runtime/source/units/scan3920v1_27.hepta"]==Q["owner_before"]
 assert measurement["owner"]=="scan3920v1_27"and measurement["status"]=="PASS_REAL_MEAN_CHANGED_OWNER_ABI_COMPILE_ONLY"
 assert content_pin(owner)=={k:measurement["products"]["after"]["source"][k]for k in("bytes","sha256")}
 assert measurement["text_bytes_delta"]==77126
 P=mod("READBUF_TYPED_PARSER",parser_raw)
 T=mod("TRANSFORM",Q["transform"].encode())
 V=mod("INDEPENDENT_VERIFIER",Q["verifier"].encode())
 after=T.transform(body.decode()).encode()
 assert T.reverse(after.decode()).encode()==body
 effect=V.verify(P,body.decode(),after.decode())
 assert owner.count(body)==1
 changed=owner.replace(body,after,1)
 assert changed.count(after)==1 and changed.replace(after,body,1)==owner
 old_functions=typed_functions(owner);new_functions=typed_functions(changed)
 assert len(old_functions)==len(new_functions)==113 and old_functions.keys()==new_functions.keys()
 assert old_functions[T.TARGET]==body and new_functions[T.TARGET]==after
 for n,f in old_functions.items():
  if n!=T.TARGET:assert new_functions[n]==f,(n,"whole function changed")
 assert [x for x in owner.splitlines()if x.startswith(b"fn ")]==[x for x in changed.splitlines()if x.startswith(b"fn ")]
 assert owner.splitlines()[:2]==changed.splitlines()[:2]
 old_calls=set(re.findall(rb'\{"function":"(\w+)"\}',owner));new_calls=set(re.findall(rb'\{"function":"(\w+)"\}',changed))
 assert old_calls==new_calls
 assert_limit_counts(owner,changed,baseline["all14_original_limits"])
 bc,ac=counts(owner),counts(changed)
 assert bc["signatures"]==ac["signatures"]==241
 assert bc["definitions"]==ac["definitions"]==113
 assert ac["blocks"]==bc["blocks"]-4
 old_all_call_targets=re.findall(rb'\{"function":"(\w+)"\}',owner)
 new_all_call_targets=re.findall(rb'\{"function":"(\w+)"\}',changed)
 old_static_calls=sum(n.decode()not in old_functions for n in old_all_call_targets)
 new_static_calls=sum(n.decode()not in new_functions for n in new_all_call_targets)
 assert len(old_all_call_targets)==1576 and len(new_all_call_targets)==1590
 assert old_static_calls==958 and new_static_calls==967
 assert effect["original_dynamic_read_count"]==6 and effect["original_dynamic_write_count"]==10
 before_symbols={r["name"]:r["bytes"]for r in measurement["products"]["before"]["elf"]["symbols"]if r["section"]!=0}
 deltas=[dict(name=r["name"],before=before_symbols.get(r["name"],0),after=r["bytes"],delta=r["bytes"]-before_symbols.get(r["name"],0))for r in measurement["products"]["after"]["elf"]["symbols"]if r["section"]!=0 and r["bytes"]!=before_symbols.get(r["name"],0)]
 assert sum(r["delta"]for r in deltas)==77126
 assert next(r for r in deltas if r["name"]==T.TARGET)["after"]==52376
 controller=put("CONTROLLER.py",Q["controller"].encode())
 request=put("REQUEST.json",enc(Q))
 tr=put("TRANSFORM.py",Q["transform"].encode())
 vr=put("INDEPENDENT_VERIFIER.py",Q["verifier"].encode())
 pp=put("READBUF_TYPED_PARSER.py",parser_raw)
 fb=put("functions/before/"+T.TARGET+".hepta",body)
 fa=put("functions/after/"+T.TARGET+".hepta",after)
 ub=put("owner/before/scan3920v1_27.hepta",owner)
 ua=put("owner/after/scan3920v1_27.hepta",changed)
 effects=put("COMPLETE_ALL_U64_FIXED_TRIP_EFFECT_PROOF.json",effect)
 put("INDEPENDENT_JS_REVIEW.js",Q["independent_js"].encode())
 js_result=put("INDEPENDENT_JS_RESULT.json",Q["independent_js_result"])
 edits=[];working=body.decode()
 for e in T.EDITS:
  pos=working.index(e["before"]);newworking=working[:pos]+e["after"]+working[pos+len(e["before"]):]
  assert newworking[:pos]+e["before"]+newworking[pos+len(e["after"]):]==working
  edits.append(dict(start=pos,before_end=pos+len(e["before"]),after_end=pos+len(e["after"]),before=e["before"],after=e["after"],blocks=e["blocks"],whole_before=working,whole_after=newworking))
  working=newworking
 assert working==after.decode()
 inverse=put("COMPLETE_FUNCTION_AND_OWNER_FORWARD_INVERSE.json",dict(
  function_before=fb,function_after=fa,owner_before=ub,owner_after=ua,
  whole_before_function_utf8=body.decode(),whole_after_function_utf8=after.decode(),
  whole_before_owner_utf8=owner.decode(),whole_after_owner_utf8=changed.decode(),
  function_edits=edits,owner_replacement_start=owner.index(body),
  reverse_reconstructed_original_function_and_owner=True))
 put("PATCH.diff","".join(difflib.unified_diff(owner.decode().splitlines(True),changed.decode().splitlines(True),fromfile="scan3920v1_27.before.hepta",tofile="scan3920v1_27.after.hepta")).encode())
 outside={n:content_pin(f)for n,f in old_functions.items()if n!=T.TARGET}
 scope=put("COMPLETE_LOCAL_SCOPE_AND_ABI.json",dict(
  baseline=Q["baseline_handoff"],static_source_index=Q["baseline_source_index"],
  owner="scan3920v1_27",target=T.TARGET,before_counts=bc,after_counts=ac,
  unchanged_other112_whole_definitions=outside,
  same_all241_declarations_headers_exports_imports=True,same_all_calls_target_set=True,
  no_new_helper_or_owner_or_ABI=True,static_call_sites_before=old_static_calls,
  static_call_sites_after=new_static_calls,additional_static_relocations_expected=9,
  all_call_sites_before=len(old_all_call_targets),all_call_sites_after=len(new_all_call_targets),
  internal_call_sites_before=len(old_all_call_targets)-old_static_calls,
  internal_call_sites_after=len(new_all_call_targets)-new_static_calls,
  dynamic_calls_in_changed_regions_unchanged=True,
  all14_original_limits=baseline["all14_original_limits"],
  all_other_source_owners_and_client_files_unmodified=True,
  changed_regions=[dict(entry=r[0],exit=r[1],before_blocks=list(r[2]))for r in V.REGIONS],
  untouched_outer_query_blocks=effect["whole_unchanged_outer_blocks"]))
 put("EXISTING_MEAN_SYMBOL_SIZE_OBSERVATIONS.json",dict(
  original_measurement_report=Q["existing_measurement_report"],
  original_after_object=measurement["products"]["after"]["object"],
  owner27_addition_text_bytes=77126,query_original_text_bytes=52376,
  changed_symbols=deltas,observations_only_no_new_compile=True,
  whole_image_capacity_closed=False))
 allinputs=put("ALL_INPUTS.json",INPUTS)
 report=put("REPORT.json",dict(
  status="PASS_ISOLATED_MEAN_GRAPH_QUERY_FIXED_TRIP_STATIC_EQUIVALENCE",
  controller=controller,request=request,transform=tr,verifier=vr,parser=pp,
  before_function=fb,after_function=fa,before_owner=ub,after_owner=ua,
  before_counts=bc,after_counts=ac,effects=effects,scope=scope,inverse=inverse,
  independent_js=js_result,all_inputs=allinputs,original_preparation_failure_and_repair=prior_repair,
  fixed_loop_dynamic_reads=6,fixed_loop_dynamic_writes=10,
  original_error_prefixes_and_lifecycle_blocks_unchanged=True,
  source_admission=False,cold=False,native=False,Torch=False,compiler=False,
  actual_compilation=None,whole_image_capacity_closed=False,
  root_reported_whole4392_image_bytes=16863232,root_reported_16MiB_gap_bytes=86016))
 index=put("OUTPUT_INDEX.json",dict(OUTPUTS))
 handoff=put("HANDOFF.json",dict(status="FINITE_STATIC_CANDIDATE_READY_FOR_OWNER27_COMPILE",
  report=report,controller=controller,request=request,transform=tr,verifier=vr,
  parser=pp,before_function=fb,after_function=fa,before_owner=ub,after_owner=ua,
  effects=effects,scope=scope,inverse=inverse,output_index=index,all_inputs=allinputs,original_preparation_failure_and_repair=prior_repair,
  existing_measurement_report=Q["existing_measurement_report"],
  actual_compile=None,source_cold_native_Torch=None,
  no_new_seal_or_deep82_parent_copy=True,whole_image_capacity_closed=False))
 print(json.dumps(dict(status="PASS",handoff=handoff,report=report,before=bc,after=ac)))
except BaseException as exc:
 try:put("FAILURE.json",dict(status="FAIL_LOCAL_STATIC_PREPARATION",error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc(),all_inputs=INPUTS))
 except BaseException:pass
 raise
