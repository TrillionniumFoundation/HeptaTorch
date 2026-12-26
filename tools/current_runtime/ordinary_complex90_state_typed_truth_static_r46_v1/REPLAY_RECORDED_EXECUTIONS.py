"""Replay existing complete records without executing tools, Torch or native."""
import ast,hashlib,json,lzma,pathlib,struct,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  need(at+16<=len(b)and b[at:at+8]==magic,"entire original frame header")
  n=struct.unpack_from("<Q",b,at+8)[0];need(32<=n<=1048576 and at+16+n<=len(b),"entire bounded frame")
  out.append(b[at+16:at+16+n]);at+=16+n
 need(at==len(b),"whole original stream");return out
def ast_dump(n):
 kw={"show_empty":True}if"show_empty"in(ast.dump.__kwdefaults__ or{})else{}
 return ast.dump(n,include_attributes=False,**kw)
def whole_inverse(d,bkey="whole_before",akey="whole_after",ekey="exact_edits"):
 b=d[bkey].encode();a=d[akey].encode();edits=d[ekey];cur=b
 offsets=all("before_offset"in x and"after_offset"in x for x in edits)
 for e in reversed(edits)if offsets else edits:
  old=e.get("whole_before",e.get("before",e.get("old"))).encode();new=e.get("whole_after",e.get("after",e.get("new"))).encode()
  if offsets:
   at=e["before_offset"];need(cur[at:at+len(old)]==old,"exact forward offset");cur=cur[:at]+new+cur[at+len(old):]
  else:need(cur.count(old)==1,"unique original forward edit");cur=cur.replace(old,new,1)
 need(cur==a,"complete forward original control")
 for e in reversed(edits):
  old=e.get("whole_before",e.get("before",e.get("old"))).encode();new=e.get("whole_after",e.get("after",e.get("new"))).encode()
  if offsets:
   at=e["after_offset"];need(cur[at:at+len(new)]==new,"exact reverse offset");cur=cur[:at]+old+cur[at+len(new):]
  else:need(cur.count(new)==1,"unique original inverse edit");cur=cur.replace(new,old,1)
 need(cur==b,"complete reverse original control")
def replay_records(D,source,bridge,application,workspace):
 boundary=D.obj("PACKAGE_BOUNDARY.json");nativepin=boundary["native"];checks=[]
 for n in("truth/product_repair.json","truth/verifier_repair.json","truth/controller_repair.json"):
  d=D.obj(n);whole_inverse(d,ekey="exact_edits"if"exact_edits"in d else"edits");checks.append(n)
 need(D.obj("truth/product_repair.json")["all149_original_cases_retained"],"all original cases retained")
 control_inverse_count=0;json_inverse_count=0
 def json_inverse(before,after,fields):
  nonlocal json_inverse_count
  before=json.loads(before)if isinstance(before,str)else before;after=json.loads(after)if isinstance(after,str)else after
  cur=dict(before);keys=[]
  for e in fields:
   key=e["key"];keys.append(key);exists=e.get("before_exists",e.get("before_present",key in before));next_exists=e.get("after_exists",True)
   need((key in cur)==exists and(not exists or cur[key]==e["before"]),"original JSON field")
   if next_exists:cur[key]=e["after"]
   else:cur.pop(key)
  need(cur==after and len(keys)==len(set(keys)),"complete JSON forward")
  for e in reversed(fields):
   key=e["key"];exists=e.get("before_exists",e.get("before_present",key in before));next_exists=e.get("after_exists",True)
   need((key in cur)==next_exists and(not next_exists or cur[key]==e["after"]),"new JSON field")
   if exists:cur[key]=e["before"]
   else:cur.pop(key)
  need(cur==before,"complete JSON inverse");json_inverse_count+=1
 def visit(v):
  nonlocal control_inverse_count
  if isinstance(v,dict):
   if all(k in v for k in("whole_controller_before","whole_controller_after","controller_edits")):
    whole_inverse(v,"whole_controller_before","whole_controller_after","controller_edits");control_inverse_count+=1
   elif all(k in v for k in("whole_before","whole_after"))and isinstance(v["whole_before"],str)and isinstance(v["whole_after"],str):
    key="exact_edits"if"exact_edits"in v else"edits"if"edits"in v else None
    if key:whole_inverse(v,ekey=key);control_inverse_count+=1
   for bk,ak,fk in(("whole_request_before","whole_request_after","request_changed_fields"),("whole_request_before_utf8","whole_request_after_utf8","request_fields"),("whole_before_utf8","whole_after_utf8","fields"),("whole_launch_before","whole_launch_after","launch_fields")):
    if all(k in v for k in(bk,ak,fk)):json_inverse(v[bk],v[ak],v[fk])
   if all(k in v for k in("whole_before","whole_after","fields"))and isinstance(v["whole_before"],dict):json_inverse(v["whole_before"],v["whole_after"],v["fields"])
   if"whole_launch_before"in v and"whole_launch_after"in v:
    old,new=v["whole_launch_before"],v["whole_launch_after"]
    for k in("host","executable","env","nice","timeout_seconds","memory_max_bytes","cpu_quota_percent"):need(old.get(k)==new.get(k),"original launch resource "+k)
   for x in v.values():visit(x)
  elif isinstance(v,list):
   for x in v:visit(x)
 per_control={}
 for n,expected in(("combined/control_request_launch_inverse.json",1),("cold/full_controller_request_launch_inverse.json",1),("behavior/full_two_controller_request_launch_inverse.json",2),("controls/combined-truth-controller-inverse.json",1)):
  oldc,oldj=control_inverse_count,json_inverse_count;visit(D.obj(n))
  need(control_inverse_count-oldc==expected,"every named whole control inverse")
  per_control[n]=dict(controllers=control_inverse_count-oldc,JSON_requests_and_launches=json_inverse_count-oldj)
 need(control_inverse_count==5 and json_inverse_count==7,"all five complete controls and seven original request/launch inverses")
 packaging_repairs=[]
 for n in sorted(D.index):
  if n.startswith("packaging/")and n.endswith((".json",)):
   v=D.obj(n)
   if isinstance(v,dict)and isinstance(v.get("repairs"),list):
    for repair in v["repairs"]:whole_inverse(repair)
    packaging_repairs.append(dict(logical=n,whole_code_repairs=len(v["repairs"])))
 need(len(packaging_repairs)>=4,"all original packaging failures and complete repairs retained")
 authority_results={}
 for label,spec in D.obj("AUTHORITIES.json").items():
  pre=spec["prefix"];req=D.obj(pre+"/request.json");ex=D.obj(pre+"/exit.json");w=D.obj(pre+"/exit.witness.json")
  need(req["job_id"]==ex["job_id"]==w["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"],"same original job and nonce")
  need(ex["exit_code"]==spec["expected_exit"]and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"],"actual complete terminal")
  need(w["exit_sha256"]==D.index[pre+"/exit.json"]["original"]["sha256"],"actual unmodified exit witness")
  need(spec["stdin_present"]==(pre+"/stdin.bin"in D.index)==(req.get("stdin_path")is not None),"original actual stdin presence")
  for stream in("stdout","stderr"):
   raw=D.raw(pre+"/"+stream+".log")
   need(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(raw)and ex["log_synced"][stream]and not ex["log_truncated"][stream]and ex["log_errors"][stream]is None,"complete original durable streams")
  need({k:req.get(k)for k in spec["resources"]}==spec["resources"],"all actual resource fields")
  if spec.get("report"):
   R=D.obj(spec["report"]);tail=json.loads(D.raw(pre+"/stdout.log").decode().rstrip().splitlines()[-1])
   need(tail["status"]==R["status"],"actual stdout/report status")
   if"report"in tail and isinstance(tail["report"],dict):D.original(spec["report"],tail["report"])
  authority_results[label]=dict(exit_code=ex["exit_code"],stdout=len(D.raw(pre+"/stdout.log")),stderr=len(D.raw(pre+"/stderr.log")),files=6 if spec["stdin_present"]else 5)
 groups=D.obj("EXECUTION_GROUPS.json")
 common=D.load("ITEM_COMMON","controls/canonical149/common.py")
 workspace=pathlib.Path(workspace);workspace.mkdir(parents=True,exist_ok=False)
 for name in("owner_client.py","owner_observer.py"):
  b=D.raw("controls/canonical149/"+name);p=workspace/name
  with p.open("xb")as f:f.write(b)
  need(p.read_bytes()==b and p.stat().st_nlink==1,"original Owner reader file")
 owner=types.ModuleType("complex_truth_original_owner");owner.__file__=str(workspace/"owner_observer.py");sys.modules[owner.__name__]=owner
 exec(compile(D.raw("controls/canonical149/owner_observer.py"),owner.__file__,"exec"),owner.__dict__)
 native=types.ModuleType("complex_truth_original_native");native.__file__="matching_bridge/heptatorch/_native.py";sys.modules[native.__name__]=native;exec(compile(bridge["heptatorch/_native.py"],native.__file__,"exec"),native.__dict__)
 def outcome(body):
  try:return("RETURN",native._parse_response(body))
  except native.NativeError as e:return("NATIVE_ERROR",e.status)
 wire={}
 for label,items in groups.items():
  prefix="execution/"+label+"/";R=D.obj(prefix+"REPORT.json")
  need(set(items)==set(R["artifacts"]),"all original output members")
  for n,e in R["artifacts"].items():D.original(prefix+n,e)
  traces=[];owners=[]
  for rel in items:
   if not rel.endswith("/requests.frames.bin"):continue
   p=rel[:-len("requests.frames.bin")];qr=D.raw(prefix+rel);rs=D.raw(prefix+p+"responses.frames.bin")
   rf,sf=frames(qr,b"HTOWNR01"),frames(rs,b"HTOWNS01");need(len(rf)==len(sf),"paired complete original frames")
   term=D.obj(prefix+p+"transport.json")
   need(term["exit_code"]==0 and term["clean_eof"]and term["process_stopped"]and not term["cleanup_errors"]and term["stderr"]["bytes"]==term["stdout_after_responses"]["bytes"]==0,"native and replay clean EOF")
   need(term["requests.frames.bin"]==pin(qr)and term["responses.frames.bin"]==pin(rs),"whole stream hashes")
   need(term["binary_before"]==term["binary_after"],"same image throughout actual child")
   if label in("state12","fresh12","canonical149","bridge149"):need(term["binary_before"]==nativepin,"exact combined image")
   for a,b in zip(rf,sf):
    commands=common.commands(a);z=outcome(b)
    if z[0]=="RETURN":need(len(commands)==len(z[1])and all(c[0]==v.opcode for c,v in zip(commands,z[1])),"all actual response opcodes")
    else:need(isinstance(z[1],int)and z[1]!=0,"exact actual native refusal")
   traces.append((p,qr,rs,len(rf)))
  need(len(traces)==2,"one original and one complete replay child")
  orig=[x for x in traces if"replay"not in pathlib.PurePosixPath(x[0]).parts];rep=[x for x in traces if"replay"in pathlib.PurePosixPath(x[0]).parts]
  need(len(orig)==len(rep)==1 and orig[0][1:]==rep[0][1:],"all original frames reread exactly")
  need(R["frames"]==orig[0][3]and len(R["actual_children"])==2,"actual frame and child population")
  for rel in items:
   if not rel.endswith("/owners/index.json"):continue
   p=rel[:-len("index.json")];index=D.obj(prefix+rel);rawmap={}
   for row in index:
    packed=D.raw(prefix+p+row["raw"]);z=lzma.LZMADecompressor();b=z.decompress(packed,max_length=row["length"]+1)
    need(z.eof and not z.unused_data and len(b)==row["length"]and pin(b)["sha256"]==row["sha256"],"complete original Owner bytes")
    mem=owner.Memory(b);cp=p+row["census"]["path"];D.original(prefix+cp,row["census"]);c=D.obj(prefix+cp)
    tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
    nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
    need(c["all_eight_live_tables"]==tables and c["all_live_descriptors84"]==nodes and c["live_counts"]==mem.live_counts(),"all eight live tables and84 descriptor words")
    rawmap[row["raw"]]=b
   summaries=[D.obj(prefix+n)for n in items if n.endswith("/full-owner-replay.json")]
   matches=[v for v in summaries if v.get("status")=="PASS"and v.get("reads")==len(index)and[z["sha256"]for z in v["records"]]==[z["sha256"]for z in index]]
   need(matches,"all original Owner replay records")
   for rr,row in zip(matches[0]["records"],index):need(rr["equal"]and rr["bytes"]==row["length"]and rr["frame"]==row["frame"],"whole Owner replay equality")
   first=owner.Memory(rawmap[index[0]["raw"]]);roots=owner.live_rows(first,1);need(len(roots)==1,"one initial root")
   token,row=next(iter(roots.items()));node=first.node(token);owner.descriptor_only_contract(rawmap[index[-1]["raw"]],row[6],node[27],node[28])
   owners.append(len(index))
  need(len(owners)==1,"one complete Owner stream")
  wire[label]=dict(frames=orig[0][3],owner_reads=sum(owners),complete_eight_tables_and84_words=True,actual_children=2)
 for label in("state12","fresh12"):
  R=D.obj("execution/"+label+"/REPORT.json");ref=D.obj("reference/"+label+"/REPORT.json")
  checks11=ref["eleven_checks"];need(len(checks11)==11 and all(v is True for v in checks11.values())and ref["provenance"]["status"]=="PASS","eleven original reference predicates")
  need(len(R["events"])==len(ref["events"])==len(R["reference_comparison"])==12,"whole twelve cases")
  fields=("dtype","mode","steps")if label=="state12"else("label","dtype","shape","mode","constructor_status","metadata","readback","item")
  for a,z,c in zip(R["events"],ref["events"],R["reference_comparison"]):
   av={k:a.get(k)for k in fields};zv={k:z.get(k)for k in fields};need(av==zv and c["all_fields_equal"],"complete original observed fields")
   if label=="state12":need(c["actual"]==av and c["expected"]==zv,"original state comparison")
   else:need(c["keys"]==list(fields)and a["constructor_status"]=="RETURN","all twelve original fresh returns")
  need(wire[label]["frames"]==(880 if label=="state12"else 148)and wire[label]["owner_reads"]==26,"exact finite complex populations")
 if "state12-prior-failed"in groups:
  old=D.obj("execution/state12-prior-failed/REPORT.json");ref=D.obj("reference/state12/REPORT.json");matches=0
  need(len(old["events"])==len(old["reference_comparison"])==12,"all twelve prior failed state cases")
  for a,z,c in zip(old["events"],ref["events"],old["reference_comparison"]):
   av={k:a[k]for k in("dtype","mode","steps")};zv={k:z[k]for k in("dtype","mode","steps")};equal=av==zv
   need(c["all_fields_equal"]==equal,"original failed state comparison");matches+=equal
  need(matches==old["matched_cases"]==6 and old["mismatched_cases"]==6,"six original state failures retained")
 reference=D.obj("reference/canonical149/REPORT.json");need(reference==D.obj("reference/bridge149/REPORT.json"),"same fixed actual truth reference")
 need(len(reference["eleven_checks"])==11 and all(v is True for v in reference["eleven_checks"].values())and reference["provenance"]["status"]=="PASS","eleven original truth predicates")
 cases=D.obj("truth/CASES.json");D.original("truth/CASES.json",reference["cases"]);need(cases["count"]==len(cases["cases"])==149,"all149 cases")
 whole=D.raw("controls/canonical149/original_method.py");D.original("controls/canonical149/original_method.py",reference["whole_original_method"])
 fn=ast.parse("class Original:\n"+whole.decode()).body[0].body[0]
 need(fn.name=="test_is_nonzero"and len(fn.body)==15 and not fn.decorator_list and ast_dump(fn)==reference["suite"]["original"]["whole_original_method_AST"],"whole original method and15 clauses")
 cu=ast.parse(D.raw("controls/canonical149/common_utils.py"));cl=next(n for n in cu.body if isinstance(n,ast.ClassDef)and n.name=="TestCase")
 assertion=next(n for n in cl.body if isinstance(n,ast.FunctionDef)and n.name=="assertRaisesRegex")
 lines=D.raw("controls/canonical149/common_utils.py").decode().splitlines(keepends=True);ab="".join(lines[assertion.lineno-1:assertion.end_lineno]).encode()
 need(pin(ab)==reference["assertion_contract"]["whole_method"]and hashlib.sha256(ast_dump(assertion).encode()).hexdigest()==reference["assertion_contract"]["method_ast_sha256"],"whole original assertion implementation")
 truth={}
 for label in("canonical149","bridge149","truth-v2-failed-canonical","truth-v2-failed-bridge"):
  R=D.obj("execution/"+label+"/REPORT.json");suite=R["suite"]
  need(R["assertion_contract"]==reference["assertion_contract"]and suite["original"]==reference["suite"]["original"]and R["original_full_fields_equal"],"whole original15 actual fields")
  need(suite["case_count"]==149 and suite["actual_entry_point_observations"]==suite["expected_entry_point_observations"]==447,"original three entry points")
  need(len(suite["cases"])==len(reference["suite"]["cases"])==len(R["comparison"])==149,"exact149 observations")
  different=[]
  for a,z,c in zip(suite["cases"],reference["suite"]["cases"],R["comparison"]):
   equal=a==z;need(c["all_fields_equal"]==equal and c["label"]==a["case"]["label"],"original full field truth comparison")
   if not equal:different.append(c["label"])
  expected=["float64-raw-scalar-1"]if label.startswith("truth-v2-failed")else[]
  need(different==expected and R["suite_full_fields_equal"]==(not different),"corrected and prior failed cases retained")
  need(wire[label]["owner_reads"]==16,"six dtype and original Owner groups")
  truth[label]=dict(cases=149,passed=149-len(different),original_clauses=15,entry_point_observations=447,differences=different,wire=wire[label])
 # Recompute every object, stack path and the exact original linker payload.
 B=types.ModuleType("complex_original_recorded_builder");B.__file__="tools/current_runtime/build.py";exec(compile(source[B.__file__],B.__file__,"exec"),B.__dict__)
 S=types.ModuleType("complex_original_stack_inspector");S.__file__="tools/stack_budget/inspect_stack.py";exec(compile(source[S.__file__],S.__file__,"exec"),S.__dict__)
 build=D.obj("cold/original_build_report.json");cold=D.obj("cold/report.json")
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==application["original14_limits"]==cold["original14_limits"]and not build["objects_reused"]and build["all_inputs_unchanged"],"original complete cold limits")
 need(build["compiler_sha256"]==B.COMPILER and build["linker_sha256"]==B.LINKER and pin(source[S.__file__])["sha256"]==B.INSPECTOR==build["stack_inspector_sha256"],"original full tool identities")
 manifest=json.loads(source["tools/current_runtime/source/manifest.json"]);entries=manifest["units"];views=[];objects=[]
 need(len(entries)==len(build["units"])==64 and len(build["processes"])==65,"all original64+1")
 for e,u,pr in zip(entries,build["units"],build["processes"][:64]):
  name=e["name"];src=source["tools/current_runtime/source/"+e["path"]];obj=D.raw("cold/objects/"+name+".o");parsed=B.parse_source(src,unit=True)
  need(name==u["name"]==pr["name"]and u["source_sha256"]==pr["input_sha256"]==pin(src)["sha256"]and pr["input_bytes"]==len(src),"every compiled whole source")
  need(pin(obj)==dict(bytes=u["object_bytes"],sha256=u["object_sha256"])==dict(bytes=pr["stdout_bytes"],sha256=pr["stdout_sha256"]),"every actual complete ELF")
  need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62 and len(obj)<=B.LIMITS["object_bytes"],"every ELF type and size")
  need({k:u[k]for k in("functions","blocks","instructions")}=={k:parsed[k]for k in("functions","blocks","instructions")},"each original unit counts")
  views.append(S.inspect(src,obj));objects.append(obj)
 for pr in build["processes"]:need(pr["started"]and pr["exit_code"]==0 and pr["stdout_EOF"]and pr["stderr_EOF"]and pr["stderr_bytes"]==0 and pr["stderr_sha256"]==pin(b"")["sha256"],"all65 original complete success")
 budget=S.longest(views);need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==build["stack"]==cold["stack"]and budget["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"],"original stack analysis recomputed")
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 lp=build["processes"][-1];need(lp["name"]=="link"and lp["input_bytes"]==len(request)and lp["input_sha256"]==pin(request)["sha256"]and len(request)<=B.LIMITS["link_bytes"],"exact original64-object linker frame")
 image=D.raw("cold/native.bin");need(pin(image)==nativepin==dict(bytes=build["native_bytes"],sha256=build["native_sha256"])==dict(bytes=lp["stdout_bytes"],sha256=lp["stdout_sha256"]),"complete actual linked image")
 need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62 and len(image)<=B.LIMITS["image_bytes"],"original image limits")
 return dict(status="PASS_EXISTING_COMPLETE_RECORDS_RECOMPUTED",authorities=authority_results,complete_control_inverses=control_inverse_count,complete_request_launch_inverses=json_inverse_count,per_control_inverses=per_control,packaging_failure_repairs=packaging_repairs,truth_dtype_repair=checks,wire=wire,complex_state_cases=12,complex_fresh_cases=12,truth=truth,cold=dict(actual_compilers=64,actual_linkers=1,objects_reused=False,objects_and_stack_recomputed=True,link_payload=pin(request),native=nativepin,stack=build["stack"],all14_limits=B.LIMITS),this_replay_executes_native_compiler_Torch_SOURCE_or_cold=False,full_pytorch_rewrite_complete=False)
