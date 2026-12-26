"""Re-read complete recorded processes, frames, Owners and ELF products; execute no gates."""
import ast,base64,copy,hashlib,json,lzma,pathlib,struct,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ast_dump(n):
 kw={"show_empty":True}if"show_empty"in(ast.dump.__kwdefaults__ or{})else{}
 return ast.dump(n,include_attributes=False,**kw)
def original_ast_boundary(module,*args):
 # Original source selection is unchanged. CPython 3.13+ otherwise omits empty
 # AST fields that were present in the original CPython 3.12 record.
 original=module.ast
 class CompleteAst:
  def __getattr__(self,name):return getattr(original,name)
  def dump(self,node,**kwargs):
   need(kwargs==dict(include_attributes=False),"original complete AST formatting only")
   return ast_dump(node)
 module.ast=CompleteAst()
 try:return module.original_test_boundary(*args)
 finally:module.ast=original
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  need(at+16<=len(b)and b[at:at+8]==magic,"original complete frame header")
  n=struct.unpack_from("<Q",b,at+8)[0];need(32<=n<=1048576 and at+16+n<=len(b),"bounded complete frame")
  out.append(b[at+16:at+16+n]);at+=16+n
 need(at==len(b),"entire original frame stream");return out
def whole_inverse(d,bkey="whole_before",akey="whole_after",ekey="exact_edits"):
 b=d[bkey].encode();a=d[akey].encode();edits=d[ekey];cur=b
 original_offsets=all("before_offset"in e and"after_offset"in e for e in edits)
 sequential_positions=all("before_position"in e and"after_position"in e for e in edits)
 forward=sorted(edits,key=lambda e:e["before_offset"],reverse=True)if original_offsets else edits
 reverse=sorted(edits,key=lambda e:e["after_offset"],reverse=True)if original_offsets else list(reversed(edits))
 for side,sequence,target in(("before",forward,a),("after",reverse,b)):
  for e in sequence:
   left,right=("before","after")if side=="before"else("after","before")
   old=e.get("whole_"+left,e.get(left,e.get("old"if side=="before"else"new"))).encode()
   new=e.get("whole_"+right,e.get(right,e.get("new"if side=="before"else"old"))).encode()
   if original_offsets:at=e[side+"_offset"]
   elif sequential_positions:at=e[side+"_position"]
   else:
    need(cur.count(old)==e.get("count",1)==1,"unique exact control edit");at=cur.index(old)
   need(cur[at:at+len(old)]==old,"original explicit edit location")
   cur=cur[:at]+new+cur[at+len(old):]
  need(cur==target,"complete original control "+side+" direction")
def json_inverse(d,bkey,akey,ekey):
 before=d[bkey];after=d[akey]
 before=json.loads(before)if isinstance(before,str)else before
 after=json.loads(after)if isinstance(after,str)else after
 edits=d[ekey]
 if all(isinstance(e,str)for e in edits):
  need(isinstance(before,dict)and isinstance(after,dict),"original whole JSON object")
  actual=sorted(k for k in set(before)|set(after)if(k in before)!=(k in after)or before.get(k)!=after.get(k))
  need(actual==sorted(edits)and len(edits)==len(set(edits)),"exact explicit original changed fields")
  edits=[dict(path=[k],before_exists=k in before,after_exists=k in after,before=before.get(k),after=after.get(k))for k in edits]
 def apply(value,reverse):
  value=copy.deepcopy(value)
  for e in reversed(edits)if reverse else edits:
   path=e.get("path",[e.get("key")]);need(isinstance(path,list)and path,"explicit JSON field path")
   parent=value
   for key in path[:-1]:parent=parent[key]
   key=path[-1];left,right=("after","before")if reverse else("before","after")
   operation=e.get("operation")
   need(operation in(None,"add","remove","replace"),"known exact JSON edit operation")
   present={"before":operation!="add","after":operation!="remove"}
   lex=e.get(left+"_exists",e.get(left+"_present",present[left]));rex=e.get(right+"_exists",e.get(right+"_present",present[right]))
   if isinstance(parent,list):
    need(type(key)is int and 0<=key<len(parent)and lex and rex,"explicit existing JSON list index")
    exists=True
   else:need(isinstance(parent,dict),"JSON object or indexed list");exists=key in parent
   need(exists==lex and(not lex or parent[key]==e[left]),"exact JSON field before replacement")
   if rex:parent[key]=e[right]
   else:del parent[key]
  return value
 need(apply(before,False)==after and apply(after,True)==before,"complete nested JSON forward/inverse")
def authorities(D):
 result={}
 for label,spec in D.obj("AUTHORITIES.json").items():
  p=spec["prefix"];req=D.obj(p+"/request.json");ex=D.obj(p+"/exit.json");w=D.obj(p+"/exit.witness.json")
  need(req["job_id"]==ex["job_id"]==w["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==w["launch_nonce"],"same original process and nonce")
  if"job_id"in spec:need(req["job_id"]==spec["job_id"]and req["launch_nonce"]==spec["nonce"],"same explicitly bound actual process")
  need(ex["exit_code"]==spec["expected_exit"]and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"],"complete genuine terminal")
  need(w["exit_sha256"]==D.index[p+"/exit.json"]["original"]["sha256"],"raw original exit witness")
  need(spec["stdin_present"]==(p+"/stdin.bin"in D.index)==(req.get("stdin_path")is not None),"actual stdin presence")
  for stream in("stdout","stderr"):
   raw=D.raw(p+"/"+stream+".log");need(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==len(raw)and ex["log_synced"][stream]and not ex["log_truncated"][stream]and ex["log_errors"][stream]is None,"full original durable stream")
  need({k:req.get(k)for k in spec["resources"]}==spec["resources"],"all original resource fields")
  if spec.get("report"):
   R=D.obj(spec["report"]);tail=json.loads(D.raw(p+"/stdout.log").decode().rstrip().splitlines()[-1])
   if label=="frozen-working-producer-v5":
    need(spec["report"]=="working-v5/PRODUCER_REPORT.json"and ex["exit_code"]==0,"fixed original producer record")
    need(tail["status"]=="PREPARED_SCALAR_REQUIRES_UINT8_PORTABLE"and R["status"]=="PREPARED_SCALAR_REQUIRES_UINT8_PORTABLE_AWAITING_CLI","original distinct producer stdout and report statuses")
    need(tail["package_files"]==R["package_files"],"same complete original producer file set")
    D.original("working-v5/PACKAGE_FILES.json",tail["package_files"])
   elif label=="source12-completion":
    need(spec["report"]=="source12/COMPLETION_REPORT.json"and ex["exit_code"]==0,"fixed actual SOURCE completion record")
    need(tail["status"]=="PASS_ACTUAL_CURRENT_DIRECT_SOURCE_COMPLETION_READBACK"and"status"not in R and R["terminal_record"]["status"]=="PASS_SOURCE_ONLY","original completion outer status and nested source terminal")
    D.original("source12/COMPLETION_REPORT.json",tail["completion"]);D.original("source12/SOURCE_PROOF.json",tail["source"])
   elif"status"in tail:need(tail["status"]==R["status"],"actual final stdout status")
   if isinstance(tail.get("report"),dict):D.original(spec["report"],tail["report"])
  result[label]=dict(exit_code=ex["exit_code"],stdout=len(D.raw(p+"/stdout.log")),stderr=len(D.raw(p+"/stderr.log")),raw_files=6 if spec["stdin_present"]else 5)
 return result
def controls(D):
 result={}
 for name,spec in D.obj("CONTROL_INVERSES.json").items():
  v=D.obj(name);counts=dict(code=0,json=0)
  for row in spec:
   x=v
   for key in row["path"]:x=x[key]
   if row["kind"]=="code":whole_inverse(x,row["before"],row["after"],row["edits"]);counts["code"]+=1
   else:json_inverse(x,row["before"],row["after"],row["edits"]);counts["json"]+=1
   if row.get("after_member"):
    raw=D.raw(row["after_member"]);after=x[row["after"]]
    need(raw==after.encode()if isinstance(after,str)else json.loads(raw)==after,"complete final control content")
    if isinstance(x.get("after"),dict)and"sha256"in x["after"]:D.original(row["after_member"],x["after"])
  result[name]=counts
 for row in D.obj("preflight/COMPLETE_JOINT_ENDPOINT_FORWARD_INVERSE.json")["revisions"]:whole_inverse(row)
 evolution=D.obj("preparation/COMPLETE_CODE_EVOLUTION.json")
 for row in evolution["repairs"]:whole_inverse(row)
 for name in D.index:
  if name.startswith("packaging/")and name.endswith("/COMPLETE_CODE_REPAIR.json"):
   for row in D.obj(name)["repairs"]:whole_inverse(row)
 result["package_code_evolution"]=dict(repairs=len(evolution["repairs"]),original_product_T_V_not_modified=evolution["original_product_T_V_not_modified"])
 for label,spec in D.obj("ACTUAL_CONTROL_BINDINGS.json").items():
  runtime=D.obj("authority/"+label+"/request.json");launch=D.obj(spec["launch"]);raw=D.raw(spec["request"])
  need(D.raw("authority/"+label+"/stdin.bin")==raw==launch["stdin"].encode(),"full actual prepared stdin")
  for key in("executable","args","env","nice","timeout_seconds","memory_max_bytes"):
   need(runtime[key]==launch[key],"same actual launch "+label+"/"+key)
  need(runtime.get("cwd")==launch.get("cwd")and runtime.get("cpu_quota_percent")==launch.get("cpu_quota_percent"),"same original cwd and CPU allocation")
  if spec["controller_in_argv"]:
   need(runtime["args"][-1]==D.raw(spec["controller"]).decode(),"actual complete inline controller")
  else:
   need(runtime["args"][-1]==spec["controller_path"],"actual pinned controller pathname")
  result[label+"_actual_launch"]=dict(executable=runtime["executable"],timeout_seconds=runtime["timeout_seconds"],memory_max_bytes=runtime["memory_max_bytes"],cpu_quota_percent=runtime.get("cpu_quota_percent"),stdin_bytes=len(raw))
 for label in("uint8-index52","index101","truth149"):
  pre="controls/"+label+"/";runtime=D.obj("authority/"+label+"/request.json")
  need(D.raw("authority/"+label+"/stdin.bin")==D.raw(pre+"root_control_2"),"root actual full stdin")
  CI=D.obj(pre+"root_control_1");D.original(pre+"root_control_0",CI["new_controller"])
  need(runtime["args"][-1]==CI["new_controller"]["path"],"actual fixed root controller")
  need(runtime["timeout_seconds"]==300 and runtime["memory_max_bytes"]==4294967296,"root actual original300s and4GiB")
  result[label+"_root_original_full_control"]=True

 return result
def wire_groups(D,clients,workspace):
 common=D.load("ITEM_COMMON","controls/common.py");workspace=pathlib.Path(workspace);workspace.mkdir(parents=True,exist_ok=False)
 for n in("owner_client.py","owner_observer.py"):
  p=workspace/n;p.write_bytes(D.raw("controls/"+n));need(p.read_bytes()==D.raw("controls/"+n),"original Owner reader bytes")
 owner=types.ModuleType("sixth_original_owner");owner.__file__=str(workspace/"owner_observer.py");sys.modules[owner.__name__]=owner
 exec(compile(D.raw("controls/owner_observer.py"),owner.__file__,"exec"),owner.__dict__)
 native=types.ModuleType("sixth_original_native_parser");native.__file__="matching-client/heptatorch/_native.py";sys.modules[native.__name__]=native
 exec(compile(clients["heptatorch/_native.py"],native.__file__,"exec"),native.__dict__)
 def outcome(raw):
  try:return("RETURN",native._parse_response(raw))
  except native.NativeError as error:return("NATIVE_ERROR",error.status)
 result={}
 for label,spec in D.obj("EXECUTION_GROUPS.json").items():
  prefix="execution/"+label+"/";R=D.obj(prefix+"REPORT.json");items=spec["artifacts"]
  field=spec.get("artifacts_field","artifacts");need(field in("artifacts","actual_artifacts"),"explicit report artifact field")
  need(set(items)==set(R[field]),"all actual artifact members "+label)
  for rel,p in R[field].items():D.original(prefix+rel,p)
  trace=[];owner_counts=[]
  for rel in items:
   if not rel.endswith("/requests.frames.bin"):continue
   path=rel[:-len("requests.frames.bin")];qb=D.raw(prefix+rel);rb=D.raw(prefix+path+"responses.frames.bin")
   q,s=frames(qb,b"HTOWNR01"),frames(rb,b"HTOWNS01");need(len(q)==len(s),"all original request/response frames paired")
   term=D.obj(prefix+path+"transport.json")
   need(term["exit_code"]==0 and term["clean_eof"]and term["process_stopped"]and not term["cleanup_errors"]and term["stderr"]["bytes"]==term["stdout_after_responses"]["bytes"]==0,"native actual complete clean EOF")
   need(term["requests.frames.bin"]==pin(qb)and term["responses.frames.bin"]==pin(rb),"whole original frame pins")
   need(term["binary_before"]==term["binary_after"]==spec["native"],"same actual complete image")
   for a,b in zip(q,s):
    commands=common.commands(a);status,value=outcome(b)
    if status=="RETURN":need(len(commands)==len(value)and all(c[0]==x.opcode for c,x in zip(commands,value)),"all original opcodes")
    else:need(isinstance(value,int)and value!=0,"original explicit native rejection")
   trace.append(dict(path=path,request=qb,response=rb,frames=len(q)))
  originals=[x for x in trace if"replay"not in pathlib.PurePosixPath(x["path"]).parts]
  replays=[x for x in trace if"replay"in pathlib.PurePosixPath(x["path"]).parts]
  need(len(originals)==len(replays)==spec["process_pairs"],"all original and replay processes")
  unused=list(replays)
  for row in originals:
   matches=[z for z in unused if z["request"]==row["request"]and z["response"]==row["response"]]
   need(matches,"every full original stream exactly replayed");unused.remove(matches[0])
  need(not unused and sum(x["frames"]for x in originals)==spec["frames"],"complete original frame population")
  for rel in items:
   if not rel.endswith("/owners/index.json"):continue
   path=rel[:-len("index.json")];index=D.obj(prefix+rel);raws=[]
   for row in index:
    decoder=lzma.LZMADecompressor();raw=decoder.decompress(D.raw(prefix+path+row["raw"]),max_length=row["length"]+1)
    need(decoder.eof and not decoder.unused_data and len(raw)==row["length"]and pin(raw)["sha256"]==row["sha256"],"complete lossless original Owner memory")
    mem=owner.Memory(raw);cname=path+row["census"]["path"];D.original(prefix+cname,row["census"]);census=D.obj(prefix+cname)
    tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
    nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
    need(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all eight tables and descriptor84 words")
    raws.append(raw)
   summaries=[D.obj(prefix+n)for n in items if n.endswith("/full-owner-replay.json")]
   matches=[x for x in summaries if x.get("status")=="PASS"and x.get("reads")==len(index)and[z["sha256"]for z in x["records"]]==[z["sha256"]for z in index]]
   need(matches,"actual complete Owner replay record")
   for a,b in zip(matches[0]["records"],index):need(a["equal"]and a["bytes"]==b["length"]and a["frame"]==b["frame"],"every Owner read equal")
   first=owner.Memory(raws[0]);roots=owner.live_rows(first,1);need(len(roots)==1,"original single initial root")
   token,row=next(iter(roots.items()));node=first.node(token)
   owner.descriptor_only_contract(raws[-1],row[6],node[27],node[28])
   owner_counts.append(len(index))
  need(sum(owner_counts)==spec["owner_reads"],"complete original Owner read population")
  result[label]=dict(frames=spec["frames"],owner_reads=sum(owner_counts),process_pairs=spec["process_pairs"],all_eight_tables_and_descriptor84_words=True,full_original_replays=True)
 return result
def requires_cases(D):
 ref=D.obj("reference/requires26/REPORT.json");R=D.obj("execution/requires26/REPORT.json")
 need(len(ref["eleven_checks"])==11 and all(v is True for v in ref["eleven_checks"].values())and ref["provenance"]["status"]=="PASS","all eleven original reference predicates")
 need(len(ref["events"])==len(R["events"])==len(R["reference_comparison"])==26,"whole original26")
 for observed,expected,comparison in zip(R["events"],ref["events"],R["reference_comparison"]):
  a={k:observed[k]for k in("dtype","mode","steps")};b={k:expected[k]for k in("dtype","mode","steps")}
  need(a==b==comparison["actual"]==comparison["expected"]and comparison["all_fields_equal"],"every original requires-grad field")
 need(R["matched_cases"]==26 and R["mismatched_cases"]==0,"whole26 actually match")
 extra=D.obj("reference/uint8/REPORT.json")
 need(len(extra["events"])==len(R["extra_uint8_events"])==len(R["extra_uint8_comparison"])==2,"separate original uint8 pair")
 for a,b,c in zip(R["extra_uint8_events"],extra["events"],R["extra_uint8_comparison"]):
  need(a["fields"]==b==c["actual"]==c["expected"]and c["all_fields_equal"],"all additional uint8 fields")
 need(R["extra_uint8_matched"]==2 and R["extra_uint8_mismatched"]==0,"both uint8 actual checks")
 body=D.raw("execution/requires26/original/test_requires_grad_.py")
 need(pin(body)==ref["upstream_method"]["whole_method"]==R["upstream_method"]["whole_method"],"whole original919B method")
 method=ast.parse("class Original:\n"+body.decode()).body[0].body[0]
 need(method.name=="test_requires_grad_"and not method.decorator_list and len(body)==919 and hashlib.sha256(ast_dump(method).encode()).hexdigest()==ref["upstream_method"]["ast_sha256"]==R["upstream_method"]["ast_sha256"],"unaltered original method AST")
 original_tree=ast.parse(D.raw("controls/test_autograd.py"));original_class=next(n for n in original_tree.body if isinstance(n,ast.ClassDef)and n.name=="TestAutograd")
 original=next(n for n in original_class.body if isinstance(n,ast.FunctionDef)and n.name=="test_requires_grad_")
 lines=D.raw("controls/test_autograd.py").splitlines(keepends=True)
 need(b"".join(lines[original.lineno-1:original.end_lineno])==body,"whole method from original full file")
 need(R["upstream_method"]["status"]=="PASS"and R["upstream_method"]["input_calls"]==ref["upstream_method"]["input_calls"]and len(ref["upstream_method"]["input_calls"])==2,"original random input bytes and assertions actually run")
 need(all(ref["upstream_method"]["assertions"].values()),"original assertion contracts")
 old=D.obj("execution/requires26-baseline/REPORT.json");need(len(old["events"])==len(old["reference_comparison"])==26,"all original failed baseline events")
 matches=0
 for a,b,c in zip(old["events"],ref["events"],old["reference_comparison"]):
  av={k:a[k]for k in("dtype","mode","steps")};bv={k:b[k]for k in("dtype","mode","steps")};same=av==bv
  need(c["actual"]==av and c["expected"]==bv and c["all_fields_equal"]==same,"original baseline full-field failure preserved")
  matches+=same
 need(matches==old["matched_cases"]and old["mismatched_cases"]==26-matches and matches<26,"actual original failure population")
 return dict(cases=26,matched=26,extra_uint8=2,original_method_bytes=919,original_method_status="PASS",baseline_matches=matches,baseline_mismatches=26-matches,python_GC_qualification=False)
def cold_records(D,source,application):
 B=types.ModuleType("sixth_original_builder");B.__file__="tools/current_runtime/build.py";exec(compile(source[B.__file__],B.__file__,"exec"),B.__dict__)
 S=types.ModuleType("sixth_original_stack_inspector");S.__file__="tools/stack_budget/inspect_stack.py";exec(compile(source[S.__file__],S.__file__,"exec"),S.__dict__)
 build=D.obj("cold/build.json");cold=D.obj("cold/REPORT.json");nativepin=D.obj("PACKAGE_BOUNDARY.json")["native"]
 need(build["status"]=="PASS_NATIVE_BUILD_ONLY"and build["limits"]==application["original14_limits"]==cold["original14_limits"]and not build["objects_reused"]and build["all_inputs_unchanged"],"original complete cold boundary")
 need(build["compiler_sha256"]==B.COMPILER and build["linker_sha256"]==B.LINKER and pin(source[S.__file__])["sha256"]==B.INSPECTOR==build["stack_inspector_sha256"],"fixed original complete tools")
 entries=json.loads(source["tools/current_runtime/source/manifest.json"])["units"];views=[];objects=[]
 need(len(entries)==len(build["units"])==64 and len(build["processes"])==65,"all original64 plus link")
 for entry,unit,process in zip(entries,build["units"],build["processes"][:64]):
  name=entry["name"];raw=source["tools/current_runtime/source/"+entry["path"]];obj=D.raw("cold/objects/"+name+".o");parsed=B.parse_source(raw,unit=True)
  need(name==unit["name"]==process["name"]and unit["source_sha256"]==process["input_sha256"]==pin(raw)["sha256"]and process["input_bytes"]==len(raw),"all64 exact compiled source")
  need(pin(obj)==dict(bytes=unit["object_bytes"],sha256=unit["object_sha256"])==dict(bytes=process["stdout_bytes"],sha256=process["stdout_sha256"]),"all64 complete actual ELF")
  need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62 and len(obj)<=B.LIMITS["object_bytes"],"original object limits")
  need({k:unit[k]for k in("functions","blocks","instructions")}=={k:parsed[k]for k in("functions","blocks","instructions")},"all unit typed counts")
  views.append(S.inspect(raw,obj));objects.append(obj)
 for process in build["processes"]:
  need(process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0 and process["stderr_sha256"]==pin(b"")["sha256"],"all65 actual child successes")
 budget=S.longest(views)
 need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==build["stack"]==cold["stack"]and budget["maximum_path_bytes"]<=B.LIMITS["stack_path_bytes"],"whole original stack path calculation")
 request=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(o))+o for o in objects)
 link=build["processes"][-1];need(link["name"]=="link"and link["input_bytes"]==len(request)and link["input_sha256"]==pin(request)["sha256"]and len(request)<=B.LIMITS["link_bytes"],"full original link frame")
 image=D.raw("cold/native.bin")
 need(pin(image)==nativepin==dict(bytes=build["native_bytes"],sha256=build["native_sha256"])==dict(bytes=link["stdout_bytes"],sha256=link["stdout_sha256"]),"whole actual image identity")
 need(image[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",image,16)[0]==2 and struct.unpack_from("<H",image,18)[0]==62 and len(image)<=B.LIMITS["image_bytes"],"all image limits")
 return dict(compilers=64,linkers=1,objects_reused=False,all_objects_reread=True,stack=build["stack"],link_payload=pin(request),native=nativepin,all14_limits=B.LIMITS)
def root_scalar_cases(D):
 result={}
 for label,key in(("uint8-index52","eleven_checks"),("index101","original_eleven_checks"),("truth149","eleven_checks")):
  ref=D.obj("reference/"+label+"/REPORT.json");checks=ref[key]
  need(len(checks)==11 and all(v is True for v in checks.values())and ref["provenance"]["status"]=="PASS","all eleven original "+label+" reference predicates")
 R=D.obj("execution/uint8-index52/REPORT.json");ref=D.obj("reference/uint8-index52/REPORT.json");cases=D.obj("cases/uint8-index52.json")
 D.original("cases/uint8-index52.json",R["cases"]);D.original("cases/uint8-index52.json",ref["cases"])
 need(cases["count"]==len(cases["cases"])==len(R["records"])==len(ref["records"])==len(R["comparison"])==52,"whole52 uint8 population")
 operations=["index","direct","unbound","list","range","repeat","slice","step"]
 need(cases["operations"]==operations and cases["observations"]==R["observations"]==ref["observations"]==416,"all eight operations per case")
 need(ref["original_exact_assertEqual_calls"]==832,"original exact reference assertion count")
 for case,a,b,c in zip(cases["cases"],R["records"],ref["records"],R["comparison"]):
  need(a==b and a["case"]==case and set(a["observations"])==set(operations)and c==dict(case=case["id"],equal=True),"every original uint8 field and observation")
 need(R["matched"]==52 and R["failed"]==0 and len(R["command_checks"])==416 and all(c["status"]=="PASS"for c in R["command_checks"]),"all uint8 recorded outcomes")
 old=D.obj("execution/uint8-index52-prior-failed/REPORT.json");different=[]
 need(len(old["records"])==len(old["comparison"])==52,"complete old failed uint8 population")
 for a,b,c in zip(old["records"],ref["records"],old["comparison"]):
  equal=a==b;need(c==dict(case=a["case"]["id"],equal=equal),"exact prior uint8 comparison")
  if not equal:different.append(a["case"]["id"])
 expected=["uint8-r5-v"+x for x in("0","1","2","127","128","254","255")]+["uint8-empty-r5","uint8-many-r5"]
 need(different==expected and old["matched"]==43 and old["failed"]==9,"all nine historical failures preserved")
 result["uint8-index52"]=dict(cases=52,observations=416,original_reference_assertions=832,prior_failures=different,all_fields_equal=True)
 R=D.obj("execution/index101/REPORT.json");ref=D.obj("reference/index101/REPORT.json");cases=D.obj("cases/index101.json")
 D.original("cases/index101.json",R["cases"]);D.original("cases/index101.json",ref["cases"])
 need(len(cases["cases"])==len(R["records"])==len(ref["records"])==ref["count"]==101,"whole original101 contract population")
 accepted=0
 for case,a,b in zip(cases["cases"],R["records"],ref["records"]):
  need(a["spec"]==b["spec"]==case and a["id"]==b["id"]==case["id"]and a["observation"]==b["observation"]and a["raw_hex"]==b["raw_hex"]and a["matches_reference"],"all index case fields")
  accepted+=b["observation"]["status"]=="RETURN"
 need(accepted==ref["accepted"]==43 and ref["rejected"]==58 and R["matched"]==101 and R["failed"]==0 and R["mismatches"]==[],"all index actual results")
 need(len(R["command_checks"])==101 and all(x["status"]=="PASS"for x in R["command_checks"]),"all original index command checks")
 need(ref["original_Dynamo_methods_executed"]is False,"finite C++ contract cases do not execute Dynamo methods")
 result["index101"]=dict(cases=101,accepted=43,rejected=58,all_fields_equal=True,original_Dynamo_methods_executed=False)
 R=D.obj("execution/truth149/REPORT.json");ref=D.obj("reference/truth149/REPORT.json");cases=D.obj("cases/truth149.json")
 D.original("cases/truth149.json",ref["cases"]);need(cases["count"]==len(cases["cases"])==149,"whole truth149 cases")
 whole=D.raw("controls/truth149/original_method");D.original("controls/truth149/original_method",ref["whole_original_method"])
 fn=ast.parse("class Original:\n"+whole.decode()).body[0].body[0]
 need(fn.name=="test_is_nonzero"and len(fn.body)==15 and not fn.decorator_list and ast_dump(fn)==ref["suite"]["original"]["whole_original_method_AST"],"whole original truth method and15 clauses")
 source=D.raw("controls/truth149/common_utils");cu=ast.parse(source);cl=next(x for x in cu.body if isinstance(x,ast.ClassDef)and x.name=="TestCase")
 assertion=next(x for x in cl.body if isinstance(x,ast.FunctionDef)and x.name=="assertRaisesRegex")
 lines=source.decode().splitlines(keepends=True);body="".join(lines[assertion.lineno-1:assertion.end_lineno]).encode()
 need(pin(body)==ref["assertion_contract"]["whole_method"]and hashlib.sha256(ast_dump(assertion).encode()).hexdigest()==ref["assertion_contract"]["method_ast_sha256"],"whole original truth assertion")
 need(R["assertion_contract"]==ref["assertion_contract"]and R["suite"]["original"]==ref["suite"]["original"]and R["original_full_fields_equal"]and R["suite_full_fields_equal"],"all original method fields")
 need(R["suite"]["case_count"]==149 and R["suite"]["actual_entry_point_observations"]==R["suite"]["expected_entry_point_observations"]==447,"all three truth entry points")
 need(len(R["suite"]["cases"])==len(ref["suite"]["cases"])==len(R["comparison"])==149,"whole149 native records")
 for a,b,c in zip(R["suite"]["cases"],ref["suite"]["cases"],R["comparison"]):
  need(a==b and c==dict(label=a["case"]["label"],all_fields_equal=True),"all truth result fields")
 result["truth149"]=dict(cases=149,entry_points=447,original_clauses=15,all_fields_equal=True)
 return result
def warning_gradient_cases(D):
 D.load("ITEM_COMMON","warning-gradient/controls/ITEM_COMMON.py")
 W=D.load("WARNING_COMMON","warning-gradient/controls/WARNING_COMMON.py")
 E=D.load("WARNING_EXTENDED_META","warning-gradient/controls/WARNING_EXTENDED_META.py")
 P=D.load("WARNING_PROJECT_META","warning-gradient/controls/WARNING_PROJECT_META.py")
 G=D.load("GRADIENT_LAYOUT_COMMON","warning-gradient/controls/GRADIENT_LAYOUT_COMMON.py")
 need(len(P.EXACT_REFERENCE_TEXTS)==4,"only four original exact warning-source suffixes")
 Q=D.obj("warning-gradient/warning-comparison-request.json")
 J=D.obj("warning-gradient/gradient-comparison-request.json")
 WR=D.obj("warning-gradient/execution/warning/comparison/REPORT.json")
 GR=D.obj("warning-gradient/execution/gradient/comparison/REPORT.json")
 for R in(WR,GR):
  need(len(R["original_eleven_checks"])==11 and all(R["original_eleven_checks"].values()),"original eleven reference predicates")
  need(R["native_executed"]is False and R["source_compiler_cold_executed"]is False and R["raw_records_retained"],"original comparator-only boundary")
  need(R["candidate_failed"]==0 and not R["full_suite_qualification"],"finite candidate comparisons and scope")
 need(Q["scenarios"]==list(W.SCENARIOS)+list(E.EXTENDED_SCENARIOS)and J["scenarios"]==list(G.GRADIENT_SCENARIOS),"complete original scenario ordering")
 need(WR["reference_observations"]==242 and WR["original_assertEqual_comparisons"]==484 and WR["baseline_failures_preserved"]==185,"original warning comparison population")
 need(WR["unchanged_original_math_pow_executions"]==7 and WR["unchanged_original_math_pow_assertions"]==21,"original whole-method comparison count")
 need(GR["reference_observations"]==GR["original_assertEqual_comparisons"]==71 and GR["original242_separate_and_unchanged"]and GR["original_math_pow_not_executed_in_additional_cases"],"separate original gradient71 boundary")
 fixed=D.raw("warning-gradient/fixed_test.py")
 D.original("warning-gradient/fixed_test.py",Q["fixed_test"])
 full=ast.parse(fixed);methods=[n for n in ast.walk(full)if isinstance(n,ast.FunctionDef)and n.name=="test_tensor_with_grad_to_scalar_warning"]
 need(len(methods)==1,"unique whole upstream warning method");method=methods[0]
 need(not method.decorator_list,"original no decorators")
 assertion_calls=[n for n in ast.walk(method)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr in("assertEqual","assertTrue","assertIn")]
 need(len(assertion_calls)==3,"all original three method assertions")
 method_text=ast.get_source_segment(fixed.decode(),method)
 method_ast=hashlib.sha256(ast_dump(method).encode()).hexdigest()
 scenarios={};baseline_failures=0;warnings=0;gradients=0;backwards=0;method_runs=0
 for kind,Q0,C0,module,versions in(("warning",Q,WR,E,("baseline","candidate")),("gradient",J,GR,G,("candidate",))):
  need(set(C0["comparisons"])==set(Q0["scenarios"]),"all actual scenario comparison rows")
  for sc in Q0["scenarios"]:
   refname="warning-gradient/reference/"+kind+"/"+sc+".json";ref=D.obj(refname);D.original(refname,Q0["references"][sc])
   steps=module.get_steps(sc);need([x["spec"]for x in ref["records"]]==steps,"whole original step list")
   need(ref["status"]=="PASS_WARNING_REFERENCE_EXECUTION"and ref["scenario"]==sc,"complete fixed reference")
   need(len(ref["original_eleven_checks"])==11 and all(ref["original_eleven_checks"].values()),"reference eleven predicates")
   for version in versions:
    label="/".join((kind,version,sc))if kind=="warning"else kind+"/"+sc
    name="execution/wg-"+label.replace("/","-")+"/REPORT.json";R=D.obj(name)
    D.original(name,Q0["native_reports"][sc][version]);D.original(refname,R["capture_report"])
    need(R["scenario"]==sc and R["client_version"]==version and R["test_execution_complete"]is True,"completed original scenario")
    need(R["native"]==Q0["native"]and R["client_manifest"]==Q0["client_manifest"],"same explicit image and client overlay")
    need(R["source"]==Q0["source"]and R["source_completion"]==Q0["source_completion"]and R["cold_handoff"]==Q0["cold_handoff"],"original actual SOURCE/cold context")
    need([x["spec"]for x in R["records"]]==steps,"complete native step ordering")
    need(R["owner_summary"]["only_descriptor_pages_remain"]and R["owner_replay"]["status"]=="PASS","actual complete Owner release")
    original=R["original_method"]
    need(original["method"]==method_text and original["method_ast_sha256"]==method_ast and original["assertions"]==3 and original["decorators"]==[],"whole upstream method and three original assertions")
    rows=C0["comparisons"][sc]["comparisons"][version]
    need(len(rows["entries"])==len(steps),"complete original comparison entries")
    passed=0
    for a,b,row in zip(ref["records"],R["records"],rows["entries"]):
     left=P.project_observation(a["observation"]);right=P.project_observation(b["observation"])
     if kind=="gradient":need(left==a["observation"]and right==b["observation"],"gradient fields have no projection")
     need(b["projected_observation"]==right,"original recorded exact projection")
     same=left==right
     need(row["id"]==a["spec"]["id"]and row["status"]==("PASS"if same else"FAIL"),"recomputed complete original comparison")
     need(b["matches_reference"]==same,"original native equality flag")
     passed+=same
    failed=len(steps)-passed
    need(rows["passed"]==passed and rows["failed"]==failed and R["matched"]==passed and R["failed"]==failed,"whole finite result recomputation")
    if version=="candidate":need(failed==0,"all new candidate fields equal original reference")
    else:baseline_failures+=failed
    if kind=="warning"and version=="candidate":
     warnings+=len(steps)
     expect_method=any(x["operation"]=="original_math_pow"for x in steps)
     need(R["original_method_executed"]==expect_method,"whole original method execution flag")
     method_runs+=expect_method
    if kind=="gradient":
     gradients+=len(steps);backwards+=sum(x["operation"]=="gradient_layout"for x in steps)
     need(R["original_method_executed"]is False,"additional gradient scope does not rerun warning method")
    scenarios[label]=dict(count=len(steps),passed=passed,failed=failed,frames=R["frames"],owner_reads=R["owner_replay"]["reads"])
 need(warnings==242 and baseline_failures==185 and gradients==71 and backwards==27 and method_runs==7,"original complete warning/gradient populations")
 return dict(warning_observations=242,original_warning_comparisons=484,baseline_failures_preserved=185,whole_math_pow_methods=7,whole_math_pow_assertions=21,gradient_observations=71,gradient_backward_calls=27,gradient_projection="none",scenarios=scenarios,this_replay_executes_Torch_or_native=False)

def scalar_five_cases(D):
 result={};labels=("length-whole-after-native-v1","integral-whole-after-native-v1","float-normal-after-native-v1","float-warning_error_first-after-native-v1","complex-matrix-after-native-v1")
 D.load("ITEM_COMMON","controls/common.py")
 IP="scalar-five/integral-whole-after-native-v1/";CP="scalar-five/complex-matrix-after-native-v1/";LP="scalar-five/length-whole-after-native-v1/"
 INT=D.load("INT_COMMON",IP+"inputs/integral_common");CMP=D.load("COMPLEX_COMMON",CP+"inputs/complex_common");LEN=D.load("LEN_COMMON",LP+"inputs/len_common")
 for label in labels:
  pre="scalar-five/"+label+"/";R=D.obj("execution/scalar-"+label+"/REPORT.json");ref=D.obj(pre+"reference.json");Q=D.obj(pre+"request.json")
  D.original(pre+"reference.json",Q["capture_report"]);D.original(pre+"reference.json",R["capture_report"])
  need(R["failed_contracts"]==0 and ref["failed_contracts"]==0 if"failed_contracts"in ref else R["failed_contracts"]==0,"complete finite scalar status")
  need(len(ref["provenance"]["checks"])==11 and all(v is True for v in ref["provenance"]["checks"].values())and ref["provenance"]["status"]=="PASS","all original reference predicates")
  need(R["native"]==Q["native"]and R["client14"]==D.obj("combined/INDEX.json")["client14"],"same actual matching14 and image")
  if label.startswith("length"):
   need(LEN.length_contract(D.raw(pre+"inputs/upstream_tensor"),"original")==R["contract"]==ref["contract"],"whole original scalar length contract")
   unused,facts=LEN.selected_length_class(D.raw(pre+"inputs/upstream_tests"),"original",None,object)
   need(facts==R["selection"]==ref["selection"],"four whole original eager bodies and decorated boundaries")
   need(R["population"]==ref["population"]and R["positive"]==ref["positive"]and R["scalar_contract"]==ref["scalar_contract"],"all original factory and result fields")
   need(len(R["positive"])==R["original_positive_methods"]==4 and sum(x["original_assertions"]for x in R["positive"])==R["original_positive_assertions"]==12,"all four methods and twelve assertions")
   need(len(R["scalar_contract"])==R["scalar_contract_forms"]==3 and {x["style"]for x in R["scalar_contract"]}=={"builtin","bound","unbound"},"three actual scalar forms")
   need(all(x["status"]=="PASS_COMPLETE_SCALAR_TYPE_AND_TEXT"and x["actual_exception"]==dict(type="builtins.TypeError",text="len() of a 0-d tensor")for x in R["scalar_contract"]),"exact original scalar length exception")
   need(R["original_eager_method_bodies_unchanged"]and not R["original_compiled_decorators_executed"]and not R["Dynamo_setUp_tearDown_executed"],"eager-only original method boundary")
   result[label]=dict(original_methods=4,original_assertions=12,scalar_forms=3)
  elif label.startswith(("integral","complex")):
   complex_mode=label.startswith("complex");module=CMP if complex_mode else INT
   need(R["population"]==ref["population"]==INT.cases()and len(R["population"])==96,"complete original96 scalar inputs")
   contract=CMP.scalar_contracts(D.raw(pre+"inputs/cpp"))if complex_mode else INT.scalar_contracts(*(D.raw(pre+"inputs/"+n)for n in("cpp","numbers","typecast","overflows")))
   need(R["contract"]==ref["contract"]==contract,"complete original C++ scalar contract")
   need(len(R["rows"])==len(ref["rows"])==R["protocol_forms"]==288 and R["cases"]==96,"all three original scalar forms")
   expected_order=[(x["name"],x["dtype"],style)for dtype in INT.DTYPES for x in INT.cases()if x["dtype"]==dtype for style in INT.STYLES]
   assertions=0
   for expected,a,b in zip(expected_order,R["rows"],ref["rows"]):
    need(tuple(a[k]for k in("name","dtype","style"))==tuple(b[k]for k in("name","dtype","style"))==expected and a["status"]==b["status"]=="PASS","original scalar case order")
    value=CMP.reference_record(b["actual"])if complex_mode else b["actual"]
    need(a["actual"]==a["expected"]==value,"every scalar bit, decimal, type, error and warning field")
    assertions+=1+int(value["kind"]=="value")+(0 if complex_mode else 1)
   if complex_mode:
    test=CMP.original_test_contract(D.raw(pre+"inputs/creation_tests"))
    need(R["original_test_contract"]==ref["original_test_contract"]==test,"whole original894B mixed test")
    a,b=R["original_mixed"],ref["original_mixed"]
    for k in("method","ast312_sha256","counts","factory_calls","factory_inputs","assertion_calls","input_factories_only_bridge","original_numerical_assertions_unmodified","whole_original_method_unchanged","status"):need(a[k]==b[k],"complete original mixed field "+k)
    need(a["counts"]==dict(assertEqual=7,assertRaises=11)and a["factory_calls"]==8 and a["status"]=="PASS_COMPLETE_ORIGINAL_MIXED_SCALAR_TEST"and not R["original_mixed_failed"],"all original mixed assertions")
    assertions+=18
   else:
    need(R["original_tests"]==ref["original_tests"]==original_ast_boundary(INT,D.raw(pre+"inputs/creation_tests"),D.raw(pre+"inputs/nb_tests")),"original unexecuted broader test boundaries")
   need(assertions==R["original_assertions_executed"]==(558 if complex_mode else 768),"whole original numerical assertion count")
   result[label]=dict(cases=96,forms=288,original_assertions=assertions,whole_mixed_method=complex_mode)
  else:
   source=ast.parse(D.raw(pre+"controller.py"));defs=[n for n in source.body if isinstance(n,ast.FunctionDef)and n.name=="reference_view"]
   need(len(defs)==1,"unique original exact float reference projection")
   ns=dict(copy=copy,require=need)
   for n in source.body:
    if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in("warning_message","warning_suffix"):ns[n.targets[0].id]=ast.literal_eval(n.value)
   need(set(ns)=={"copy","require","warning_message","warning_suffix"},"only exact original float warning constants")
   exec(compile(ast.Module(body=defs,type_ignores=[]),"original-reference-view","exec"),ns)
   cases=D.obj(pre+"original-cases")["groups"][R["case_group"]]
   need(len(cases)==len(R["events"])==len(ref["events"])==R["case_count"]==ref["cases"]==(106 if R["case_group"]=="normal"else 3),"whole original float population")
   need(len(R["checks"])==len(cases)and R["cases"]==ref["cases_pin"]==Q["cases"],"original float cases pin")
   for case,a,b,check in zip(cases,R["events"],ref["events"],R["checks"]):
    need(a==ns["reference_view"](b)and a["id"]==case["id"]and a["label"]==case["label"],"all original float observation fields")
    need(check==dict(id=case["id"],label=case["label"],status="PASS",differing_fields=[]),"whole original float comparison")
   need(R["warning_comparison"]["reference_only_exact_suffix"]==ns["warning_suffix"]and R["warning_comparison"]["all_raw_warnings_retained"],"one exact original suffix and complete raw records")
   result[label]=dict(cases=len(cases),all_fields_equal=True,reference_only_exact_suffix=ns["warning_suffix"])
 return result

def canonical_cases(D,application):
 expected=application["canonical14"];UI=D.obj("canonical-union/INDEX.json");R=D.obj("execution/canonical26/REPORT.json");R52=D.obj("execution/canonical52/REPORT.json");failed=D.obj("canonical26/failure/REPORT.json")
 for value in(R,R52,failed):
  need({n:{k:p[k]for k in("bytes","sha256")}for n,p in value["client14"].items()}==expected,"same exact canonical14 across failed and passing jobs")
  need({k:value["native"][k]for k in("bytes","sha256")}==D.obj("PACKAGE_BOUNDARY.json")["native"],"same genuine image")
 need(expected=={n:{k:p[k]for k in("bytes","sha256")}for n,p in UI["client14"].items()},"joint actual/static canonical endpoint")
 ref=D.obj("reference/requires26/REPORT.json");extra=D.obj("reference/uint8/REPORT.json")
 need(len(R["events"])==len(R["reference_comparison"])==len(failed["events"])==26,"full canonical26 populations")
 for a,b,c,old in zip(R["events"],ref["events"],R["reference_comparison"],failed["events"]):
  aa={k:a[k]for k in("dtype","mode","steps")};bb={k:b[k]for k in("dtype","mode","steps")}
  need(aa==bb==c["actual"]==c["expected"]=={k:old[k]for k in("dtype","mode","steps")}and c["all_fields_equal"],"all26 original canonical fields before and after bookkeeping adaptation")
 need(R["matched_cases"]==26 and R["mismatched_cases"]==0,"canonical26 genuinely passed")
 need(len(R["extra_uint8_events"])==len(R["extra_uint8_comparison"])==len(extra["events"])==2,"both canonical uint8 controls")
 for a,b,c in zip(R["extra_uint8_events"],extra["events"],R["extra_uint8_comparison"]):need(a["fields"]==b==c["actual"]==c["expected"]and c["all_fields_equal"],"all canonical uint8 fields")
 need(R["extra_uint8_matched"]==2 and R["extra_uint8_mismatched"]==0,"canonical uint8 control outcomes")
 body=D.raw("execution/canonical26/original/test_requires_grad_.py")
 need(body==D.raw("execution/requires26/original/test_requires_grad_.py")==D.raw("canonical26/failure/original/test_requires_grad_.py")and len(body)==919,"all complete original919 method bytes unchanged")
 for value in(R,failed):need(value["upstream_method"]["status"]=="PASS"and value["upstream_method"]["whole_method"]==ref["upstream_method"]["whole_method"]and value["upstream_method"]["input_calls"]==ref["upstream_method"]["input_calls"],"actual original method assertions and captured inputs")
 adapt=R["upstream_method"]["explicit_release_adaptation"]
 need(adapt["original_wrap_restored"]and not adapt["product_client_modified"]and not adapt["GC_qualification"]and len(adapt["results"])==len({x["handle"]for x in adapt["results"]})==3,"bounded original-method release bookkeeping")
 need(failed["failure"]["error"]==dict(type="builtins.ValueError",text="only descriptor pages remain"),"complete original failure retained")
 F=D.obj("canonical26/original_failure.json")
 need(F["all26_fields_equal"]and F["original919_assertions_passed"]and F["z_absent_from_cleanup"]and F["only_original_z_graph_remains"]and not F["product_changed"]and not F["GC_qualification"],"original exact failure diagnosis")
 for name,p in failed["artifacts"].items():D.original("canonical26/failure/"+name,p)
 request=frames(D.raw("canonical26/failure/native/transport/requests.frames.bin"),b"HTOWNR01");response=frames(D.raw("canonical26/failure/native/transport/responses.frames.bin"),b"HTOWNS01")
 common=D.load("ITEM_COMMON","controls/common.py");commands=[common.commands(b)for b in request]
 need(len(request)==len(response)==F["original_frames"]==1371,"entire failed request and response stream")
 need(commands[1311]==[(2,3,25786581038,12901679152,0,0,0,0)]or commands[1311]==[[2,3,25786581038,12901679152,0,0,0,0]],"original multiplication input")
 need(struct.unpack_from("<4Q",response[1311],32)==(2,0,8606711858,0),"real result handle")
 released=[c[1]for rows in commands[1321:]for c in rows if c[0]==41]
 need(8606711858 not in released and all(h in released for h in(25786581038,12901679152)),"failure is retained original result omitted from explicit cleanup")
 owner=sys.modules["sixth_original_owner"];index=D.obj("canonical26/failure/native/owners/index.json");last=None
 for row in index:
  decoder=lzma.LZMADecompressor();raw=decoder.decompress(D.raw("canonical26/failure/native/owners/"+row["raw"]),max_length=row["length"]+1)
  need(decoder.eof and not decoder.unused_data and pin(raw)==dict(bytes=row["length"],sha256=row["sha256"]),"complete failed Owner bytes")
  mem=owner.Memory(raw);census=D.obj("canonical26/failure/native/owners/"+row["census"]["path"])
  tables={str(k):{str(t):list(v)for t,v in owner.live_rows(mem,k).items()}for k in range(1,9)}
  nodes={str(i):list(owner.indexed_node(mem,i))for i in range(1,mem.q(8))if owner.indexed_node(mem,i)[38]}
  need(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all failed Owner tables and descriptors")
  last=census
 need(last["live_counts"]==[3,7,3,0,2,4,0,0]and set(last["all_live_descriptors84"])=={"167","168","169"},"original nonempty terminal state not hidden")
 nodes=last["all_live_descriptors84"];need(nodes["169"][5:8]==[3,167,168]and nodes["169"][24:26]==[8606711858,1]and nodes["167"][25]==nodes["168"][25]==0,"original retained result and its two parents")
 ref52=D.obj("reference/uint8-index52/REPORT.json");cases=D.obj("cases/uint8-index52.json")
 need(len(R52["records"])==len(R52["comparison"])==len(ref52["records"])==52 and R52["observations"]==416,"canonical original52 by8")
 for a,b,c,spec in zip(R52["records"],ref52["records"],R52["comparison"],cases["cases"]):
  need(a==b and a["case"]==spec and c==dict(case=spec["id"],equal=True),"every original canonical52 observation")
 need(R52["matched"]==52 and R52["failed"]==0 and len(R52["command_checks"])==416 and all(c["status"]=="PASS"for c in R52["command_checks"]),"all canonical uint8 original commands")
 need(R52["canonical_native_validation"]and R52["matching_149528_qualification_not_relabelled"]and not R52["current_SOURCE_admission"],"separate canonical scope")
 need(R["canonical_SOURCE_admission"]is None and R["original26_919_and_two_uint8_test_bodies_unchanged"]and R["frames"]==1372 and R52["frames"]==1716,"finite actual canonical boundary")
 return dict(canonical26=26,whole_original_method_bytes=919,extra_uint8=2,original52_cases=52,original52_observations=416,failed1371_frames_preserved=True,successful1372_frames=True,release_bookkeeping_only=True,product_GC_repair=False,canonical_SOURCE_admission=False)

def replay(D,source,clients,application,workspace):
 return dict(status="PASS_SIXTH_EXISTING_RECORDED_EXECUTIONS",authorities=authorities(D),controls=controls(D),wire=wire_groups(D,clients,workspace),requires_grad=requires_cases(D),scalar_regressions=root_scalar_cases(D),warning_gradient=warning_gradient_cases(D),scalar_five=scalar_five_cases(D),canonical=canonical_cases(D,application),cold=cold_records(D,source,application),this_replay_executes_compiler_native_Torch_SOURCE_or_cold=False,full_PyTorch_qualification=False)
