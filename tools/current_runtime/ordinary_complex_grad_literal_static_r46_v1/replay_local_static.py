#!/usr/bin/env python3
"""Offline complex literal guard, actual scalar observations and complete wire/Owner records."""
import argparse,ast,base64,hashlib,json,lzma,pathlib,struct,sys,types,zlib
ROOT=pathlib.Path(__file__).resolve().parent
def require(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def raw(rel):
 p=ROOT/rel;s=p.lstat();require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"regular member");return p.read_bytes()
def js(rel):return json.loads(raw(rel))
def load(name,rel):
 m=types.ModuleType(name);m.__file__=str(ROOT/rel);sys.modules[name]=m
 exec(compile(raw(rel),str(ROOT/rel),"exec"),m.__dict__);return m
BUNDLES={}
def artifact(group,rel):
 e=INDEX[group][rel];name=e["bundle"]
 if name not in BUNDLES:
  bundle=js(name);require(bundle["schema"]=="logical-evidence-bundle-r46-v1","bundle schema")
  BUNDLES[name]=bundle["files"]
 row=BUNDLES[name][rel];require({k:row[k] for k in ("original","published")}=={k:e[k] for k in ("original","published")},"artifact index")
 z=base64.b64decode(row["data"],validate=True);d=zlib.decompressobj();v=d.decompress(z)+d.flush()
 require(d.eof and not d.unused_data and not d.unconsumed_tail and pin(v)==e["published"],"entire bundled artifact")
 return v
def obj(group,rel):return json.loads(artifact(group,rel))
def frames(b,magic):
 at=0;out=[]
 while at<len(b):
  require(b[at:at+8]==magic and at+16<=len(b),"complete frame")
  n=struct.unpack_from("<Q",b,at+8)[0];require(32<=n<=1048576 and at+16+n<=len(b),"bounded frame")
  out.append(b[at+16:at+16+n]);at+=16+n
 require(at==len(b),"whole stream");return out
def inverse(d):
 before=d["whole_before"].encode();after=d["whole_after"].encode();cur=before
 for e in reversed(d["exact_edits"]):
  a=e["before_offset"];v=e["whole_before"].encode();require(cur[a:a+len(v)]==v,"forward span");cur=cur[:a]+e["whole_after"].encode()+cur[a+len(v):]
 require(cur==after,"whole forward")
 for e in reversed(d["exact_edits"]):
  a=e["after_offset"];v=e["whole_after"].encode();require(cur[a:a+len(v)]==v,"inverse span");cur=cur[:a]+e["whole_before"].encode()+cur[a+len(v):]
 require(cur==before,"whole inverse")
def original_dump(node):
 # Python 3.13+ can omit empty optional lists by default; use the original
 # Python 3.12 ast.dump spelling without changing any node or body field.
 kwargs={"show_empty":True} if "show_empty" in (ast.dump.__kwdefaults__ or {}) else {}
 return ast.dump(node,include_attributes=False,**kwargs)
def main():
 global INDEX
 ap=argparse.ArgumentParser();ap.add_argument("--output",required=True);a=ap.parse_args();out=pathlib.Path(a.output).resolve()
 require(not out.exists() and out!=ROOT and ROOT not in out.parents,"new output outside package")
 lock=js("LOCK.json");files=lock["files"];actual={str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file()}
 require(actual==set(files)|{"LOCK.json","MANIFEST.json"},"complete physical membership")
 for rel,e in files.items():
  b=raw(rel);require(pin(b)=={k:e[k] for k in ("bytes","sha256")} and git(b)==e["git_blob_sha1"],"member "+rel)
 require(js("MANIFEST.json")["files"]==dict(files,**{"LOCK.json":dict(**pin(raw("LOCK.json")),git_blob_sha1=git(raw("LOCK.json")))}),"complete manifest")
 def audit(event,args):
  if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):raise RuntimeError("offline replay has no Torch")
  if event=="subprocess.Popen" or event in ("os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("offline replay has no child or network")
 sys.addaudithook(audit);INDEX=js("ARTIFACTS.json")
 for group,rows in INDEX.items():
  for rel in rows:artifact(group,rel)
 T=load("literal_public_T","code/TRANSFORM.py");V=load("literal_public_V","code/INDEPENDENT_VERIFIER.py")
 s=js("static/STATIC_REPORT.json");iv=js("static/COMPLETE14_LITERAL_FORWARD_INVERSE.json")
 require(s["status"]=="PASS_CANONICAL_COMPLEX_GRAD_LITERAL_STATIC","actual static identity")
 for d in js("static/PACKAGING_TEMPLATE_COMPLETE_DERIVATION.json")["repairs"]:inverse(d)
 require(len(iv["before"])==len(iv["after"])==14 and len(iv["whole_changed"])==1 and len(iv["unchanged13"])==13,"complete fourteen")
 changed=[]
 for rel in iv["before"]:
  b=raw("client/before/"+rel);a=raw("client/after/"+rel)
  require(pin(b)=={k:iv["before"][rel][k] for k in ("bytes","sha256")} and pin(a)=={k:iv["after"][rel][k] for k in ("bytes","sha256")},"full client identity")
  if b!=a:
   changed.append(rel);e=iv["whole_changed"][rel]
   require(b==e["whole_before"].encode() and a==e["whole_after"].encode(),"entire changed client")
   require(T.transform(b)==a and T.inverse(a)==b and V.verify(b,a)==s["facts"],"independent whole module and literal guard")
   require(e["exact_before"].encode()==T.OLD and e["exact_after"].encode()==T.NEW and len(a)-len(b)==23,"only twenty-three byte guard")
  else:require(rel in iv["unchanged13"],"unchanged thirteen")
 require(changed==["heptatorch/_tensor.py"] and iv["source82_and_HIA_not_changed"] and s["facts"]["requires_grad_method_and_command90_unchanged"],"exact product boundary")
 b=raw("client/before/heptatorch/_tensor.py");a=raw("client/after/heptatorch/_tensor.py")
 negative=[]
 for label,needle,replacement in [
 ("integer_admission",b"(float32, float64, complex64, complex128)",b"(float32, float64, complex64, complex128, int64)"),
 ("lost_grad_predicate",b"if requires_grad and dtype not in",b"if dtype not in"),
 ("wrong_native_opcode",b"return (97, dtype.value, Payload(config + raw))",b"return (98, dtype.value, Payload(config + raw))"),
 ("changed_shared_warning",b"_SCALAR_REQUIRES_GRAD_WARNED = True",b"_SCALAR_REQUIRES_GRAD_WARNED = False")]:
  require(a.count(needle)==1,"one independent negative span")
  try:V.verify(b,a.replace(needle,replacement,1))
  except (ValueError,SyntaxError,AssertionError):negative.append(dict(label=label,rejected=True))
  else:raise ValueError("independent negative accepted")
 require(negative==s["negative_controls"],"all four independent negatives")
 def full_splice(d):
  before=d["whole_before"].encode();after=d["whole_after"].encode();cur=before
  for old,new in d["exact_edits"]:
   require(cur.count(old.encode())==1,"one explicit forward");cur=cur.replace(old.encode(),new.encode(),1)
  require(cur==after,"complete explicit forward")
  for old,new in reversed(d["exact_edits"]):
   require(cur.count(new.encode())==1,"one explicit inverse");cur=cur.replace(new.encode(),old.encode(),1)
  require(cur==before,"complete explicit inverse")
  return before,after
 w=js("static/EXECUTION_WHOLE_FORWARD_INVERSE.json");wb,wa=full_splice(w)
 require(wa==raw("execution/TEST_COMPLEX.py") and w["original_all_assertions_Owner_frame_and_population_unchanged"],"only new cold schema and explicit static status")
 require(len(w["exact_edits"])==2,"two exact worker replacements")
 for dtype in ("complex64","complex128"):
  d=js("fixtures/"+dtype+"/FINITE_FIXTURE_WHOLE_FORWARD_INVERSE.json");fb,fa=full_splice(d)
  require(fb==raw("execution/COMPLEX_COMMON.py") and fa==raw("fixtures/"+dtype+"/COMPLEX_COMMON.py"),"complete finite dtype fixture")
  require(d["all_original_assertions_and_observation_functions_unchanged"] and d["explicit_new_finite_fixture_not_original_upstream_population"],"finite fixture explicitly distinct")
 common=load("ITEM_COMMON","execution/ITEM_COMMON.py");IC=load("INT_COMMON","execution/INT_COMMON.py")
 CC=load("literal_default_common","execution/COMPLEX_COMMON.py")
 native=load("literal_original_decoder","client/before/heptatorch/_native.py")
 owner=load("literal_original_owner","execution/owner/owner_observer.py")
 contract=CC.scalar_contracts(raw("upstream/python_variable_methods.cpp"))
 test_contract=CC.original_test_contract(raw("upstream/test_tensor_creation_ops.py"))
 def actual_contract(r):
  require(r["contract"]==contract and r["original_test_contract"]==test_contract,"complete original contracts retained")
  require(r["provenance"]["status"]=="PASS" and len(r["provenance"]["checks"])==11 and all(r["provenance"]["checks"].values()),"eleven fixed reference predicates")
  require(not r["numerical_Tensor_fallback"] and not r["source_compiler_cold_executed"] and not r["full_SOURCE_or_17_gate_qualification"],"finite actual boundary")
  for name in ("common_utils","expecttest"):
   require({k:r["framework_files"][name][k] for k in ("bytes","sha256")}==pin(raw("upstream/"+name+".py")),"full original assertion framework")
  require(r["native"]==s["native"] and r["cold_handoff"]==s["new_cold_handoff"],"same new actual image and cold schema")
 plan=js("EXECUTION_PLAN.json");native_reports={};counts={};fixture_modules={"original":CC}
 for dtype in ("complex64","complex128"):
  fixture_modules[dtype]=load("literal_"+dtype+"_common","fixtures/"+dtype+"/COMPLEX_COMMON.py")
 require(len(plan["pairs"])==12 and len({x["name"] for x in plan["pairs"]})==12,"exact finite group membership")
 for pair in plan["pairs"]:
  C=fixture_modules[pair["fixture"]];scenario=pair["scenario"];specs=C.deferred_scenarios()[scenario]
  rr=obj(pair["reference_group"],"REPORT.json");cr=obj(pair["candidate_group"],"REPORT.json")
  actual_contract(rr);actual_contract(cr)
  require(rr["status"]=="PASS_COMPLEX_SCALAR_REFERENCE" and cr["status"]=="PASS_COMPLEX_SCALAR_FINITE_NATIVE" and rr["failed_contracts"]==cr["failed_contracts"]==0,"actual reference and candidate pass")
  require(rr["scenario"]==cr["scenario"]==scenario and rr["population"]==cr["population"]==C.deferred_population(),"exact selected input records")
  require(cr["client14"]==s["client14_after"] and len(rr["rows"])==len(cr["rows"])==len(specs),"entire candidate and ordered calls")
  require(cr["literal_input_selection"]["required_names"]==sorted({x["name"] for x in specs}),"only actual selected inputs")
  for spec,sr,nr in zip(specs,rr["rows"],cr["rows"]):
   require(all(sr[k]==nr[k]==v for k,v in spec.items()),"same call protocol, input, warning mode and no_grad")
   expected=C.deferred_reference_record(sr["actual"])
   require(nr["actual"]==nr["expected"]==expected and nr["status"]==sr["status"]=="PASS","entire warning/error/stderr/sys.last/value comparison")
  require(cr["original_assertions_executed"]==sum(1+int(x["actual"]["kind"]=="value") for x in cr["rows"]),"recorded original comparison population")
  native_reports[pair["candidate_group"]]=cr;counts[pair["name"]]=len(specs)
 require(sum(counts.values())==46 and sum(counts[x["name"]] for x in plan["pairs"] if x["fixture"]=="original")==20,"twenty original plus twenty-six explicit dtype observations")
 baseline=obj("baseline_factory_failure","REPORT.json");actual_contract(baseline)
 require(baseline["status"]=="FAIL_COMPLEX_SCALAR_TEST_EXECUTION" and baseline["client14"]==s["client14_before"] and baseline["failure"]["type"]=="builtins.TypeError" and baseline["failure"]["text"]=="only floating-point tensors can require gradients","actual original factory failure retained")
 mismatch=obj("old_reference_path_failure","REPORT.json");actual_contract(mismatch)
 require(mismatch["status"]=="FAIL_COMPLEX_SCALAR_FINITE_NATIVE" and mismatch["failed_contracts"]==1 and len(mismatch["rows"])==4,"original comparison path failure retained")
 bad=[r for r in mismatch["rows"] if r["status"]!="PASS"];require(len(bad)==1,"one original mismatch")
 aa=bad[0]["actual"];ee=bad[0]["expected"]
 require(set(aa)==set(ee) and [k for k in aa if aa[k]!=ee[k]]==["stderr"],"only recorded diagnostic source path differs")
 require(mismatch["client14"]==s["client14_after"],"no product repair for reference location")
 native_reports["old_reference_path_failure"]=mismatch
 cold=js("static/ACTUAL_COLD_IMAGE_HANDOFF.json")
 require(cold["schema"]=="heptatorch.omitted-mean-marker-full64-cold-handoff.r46.v1" and cold["status"]=="PASS_ORIGINAL_COMPLETE64_COLD_BUILD_MEAN_MARKER_REPAIR" and cold["native"]==s["native"] and cold["original_14_limits"]==s["original_14_limits"] and cold["all64_cold_objects_and_one_link_actual"],"new real cold contract without historical schema substitution")
 dtypecode=dict(float32=0,bool=1,int64=2,float64=4,complex64=7,complex128=8)
 width=dict(float32=4,bool=1,int64=8,float64=8,complex64=8,complex128=16)
 evidence={}
 for label,r in native_reports.items():
  require(r["native"]["sha256"]==lock["native_sha256"] and r["native"]["bytes"]==16433152,"same unchanged native")
  for term in (r["native_terminal"],r["replay_terminal"]):
   require(term["exit_code"]==0 and term["clean_eof"] and term["process_stopped"] and not term["cleanup_errors"] and term["stderr"]["bytes"]==term["stdout_after_responses"]["bytes"]==0,"actual and replay clean")
  req=artifact(label,"native/transport/requests.frames.bin");res=artifact(label,"native/transport/responses.frames.bin")
  require(req==artifact(label,"replay/requests.frames.bin") and res==artifact(label,"replay/responses.frames.bin"),"whole binary request/response replay")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");decoded=[native._parse_response(x) for x in sf]
  require(len(rf)==len(sf)==r["frames"],"exact complete frame population")
  byname={x["name"]:x for x in r["population"]}
  require(len(r["command_checks"])==len(r["rows"]),"every actual scalar invocation framed")
  for e in r["command_checks"]:
   spec=byname[e["name"]];cs=[];pairs=[]
   for j in range(e["frame_start"],e["frame_end"]):
    commands=common.commands(rf[j]);require(len(commands)==len(decoded[j]),"whole response arity")
    cs.extend(commands);pairs.extend(zip(commands,decoded[j]))
   count=1
   for size in spec["shape"]:count*=size
   core=([[13,96]] if count!=1 or (e["warning_error"] and not e.get("deferred")) else [[13,96],[13,96],[13,96],[98]])
   if label=="baseline" and e["style"]!="builtin":core=[]
   want=[x for g in core for x in ([60130]+g+[60130] if e["no_grad"] else g)]
   require([x[0] for x in cs]==e["codes"]==want and e["count"]==count,"exact original observation/error order")
   toggles=[]
   for command,response in pairs:
    require(response.opcode==command[0],"same response opcode")
    if command[0]==60130:
     require(not response.payload and response.value==command[1],"real no_grad switch")
     toggles.append(command[1])
    elif command[0]==13:
     require(response.value==command[1] and len(response.payload)==128,"full metadata")
     words=struct.unpack("<16Q",response.payload)
     require(words[0]==len(spec["shape"]) and list(words[3:3+words[0]])==spec["shape"] and words[1]==count and words[2]==int(spec["requires_grad"]),"actual metadata values")
    elif command[0]==96:
     require(command[2]==0 and len(response.payload)==32,"original dtype query")
     code,w,incarnation,leaf=struct.unpack("<4Q",response.payload)
     require(code==dtypecode[spec["dtype"]] and w==width[spec["dtype"]] and incarnation and leaf in (0,1),"actual dtype and generation")
    else:
     require(command[0]==98 and command[2:4]==[0,1] and response.value==count==1 and response.payload==bytes.fromhex(spec["raw"]),"complete actual scalar payload")
   require(toggles==([0,1]*len(core) if e["no_grad"] else []),"all original no_grad reset pairs")
  indexes=obj(label,"native/owners/index.json");replay=r["owner_replay"]
  require(len(indexes)==replay["reads"]==replay["expected_reads"]==len(replay["records"]) and replay["status"]=="PASS","all Owner observations")
  byraw={}
  for row,rr in zip(indexes,replay["records"]):
   d=lzma.LZMADecompressor();data=d.decompress(artifact(label,"native/owners/"+row["raw"]))
   require(d.eof and not d.unused_data and len(data)==row["length"] and hashlib.sha256(data).hexdigest()==row["sha256"],"entire raw Owner")
   require(rr["equal"] is True and rr["sha256"]==row["sha256"] and rr["bytes"]==row["length"] and rr["frame"]==row["frame"],"exact actual Owner replay")
   mem=owner.Memory(data);census=obj(label,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"all8 tables/all84 words")
   byraw[row["raw"]]=data
  for ck in r["owner_checks"]:
   bm=owner.Memory(byraw[ck["before"]["raw"]]);am=owner.Memory(byraw[ck["after"]["raw"]]);tokens=list(owner.live_rows(bm,1))
   require(len(tokens)==ck["input84_count"] and all(owner.live_rows(bm,k)==owner.live_rows(am,k) for k in range(1,9)) and all(bm.node(t)==am.node(t) for t in tokens),"all literal ownership unchanged")
   require(byraw[ck["before"]["raw"]]==byraw[ck["after"]["raw"]] and ck["complete_owner_equal"],"entire observed Owner bytes unchanged")
  if r["case_mode"]=="matrix":
   require(len(r["owner_checks"])==7,"six dtype groups plus whole original tail")
   m=r["original_mixed"];prev=owner.Memory(byraw[r["owner_checks"][5]["after"]["raw"]]);initial={}
   for record in m["factory_owner_records"]:
    current=owner.Memory(byraw[record["raw"]]);oldset=set(owner.live_rows(prev,1));newset=set(owner.live_rows(current,1))
    require(oldset<newset and len(newset-oldset)==1,"one genuine original input import")
    token=next(iter(newset-oldset));initial[token]=current.node(token);prev=current
   final=owner.Memory(byraw[m["final_owner_record"]["raw"]])
   require(len(initial)==m["factory_calls"] and all(final.node(t)==n for t,n in initial.items()),"each original literal84 unchanged")
  initial=owner.Memory(byraw[indexes[0]["raw"]]);roots=owner.live_rows(initial,1);require(len(roots)==1,"one real initial root")
  token,row=next(iter(roots.items()));node=initial.node(token);owner.descriptor_only_contract(byraw[indexes[-1]["raw"]],row[6],node[27],node[28])
  evidence[label]=dict(frames=r["frames"],owner_reads=len(indexes),contract_forms=len(r["rows"]),failed=r["failed_contracts"],native_exit=0,replay_exit=0)
 authorities=js("ACTUAL_AUTHORITIES.json");ids=[]
 for role,e in authorities.items():
  group="authority/"+role;request=obj(group,"request.json");start=obj(group,"started.json");ex=obj(group,"exit.json");witness=obj(group,"exit.witness.json")
  require(ex["exit_code"]==e["expected_exit"] and ex["output_complete"] and ex["output_durable"] and not ex["timed_out"] and not ex["cancelled"],"actual authoritative terminal")
  require(ex["job_id"]==request["job_id"]==start["job_id"]==witness["job_id"] and ex["launch_nonce"]==request["launch_nonce"]==start["launch_nonce"]==witness["launch_nonce"],"same actual job identity")
  ids.append((ex["job_id"],ex["launch_nonce"]))
  require(witness["exit_sha256"]==INDEX[group]["exit.json"]["original"]["sha256"],"original witness exact bytes")
  for stream in ("stdout","stderr"):
   rec=INDEX[group][stream+".log"]["original"]
   require(ex["log_bytes"][stream]["seen"]==ex["log_bytes"][stream]["stored"]==rec["bytes"] and ex["log_synced"][stream] and not ex["log_truncated"][stream] and ex["log_errors"][stream] is None,"all original log bytes")
  require(len(artifact(group,"stderr.log"))==e["stderr_bytes"],"complete original stderr including real diagnostics")
  if e["status"] is None:
   require(e["kind"]=="packaging" and e["expected_exit"]==1 and artifact(group,"stdout.log")==b"" and e["failure_signature"].encode() in artifact(group,"stderr.log"),"preserved original packaging failure")
   stdout={}
  else:
   stdout=json.loads(artifact(group,"stdout.log"));require(stdout["status"]==e["status"],"full original output status")
  resource=js("RESOURCE_CONTRACT.json")[role]
  require(all(request.get(k)==resource[k] for k in ("executable","args","cwd","env","nice","timeout_seconds","memory_max_bytes","cpu_quota_percent")),"exact original resources")
  if e["controller_logical"] is not None:
   require(request["args"][-1].encode()==raw(e["controller_logical"]),"complete actual preparation code")
  if e["input_logical"] is not None:
   require(artifact(group,"stdin.bin")==raw(e["input_logical"]),"complete actual preparation input")
  if e["report_logical"] is not None:
   endpoint=stdout.get("report",stdout.get("repair"))
   require(endpoint is not None and endpoint["sha256"]==js("PUBLIC_BYTE_INDEX.json")[e["report_logical"]]["original"]["sha256"],"actual static result bound by whole stdout")
  if e["report_group"] is not None:
   rg=e["report_group"];rq=obj(group,"stdin.bin");rr=obj(rg,"REPORT.json")
   require(artifact(group,"stdin.bin")==artifact(rg,"REQUEST.raw.json"),"full actual input bytes")
   require(stdout["report"]["sha256"]==INDEX[rg]["REPORT.json"]["original"]["sha256"] and stdout["report"]["bytes"]==INDEX[rg]["REPORT.json"]["original"]["bytes"],"actual report bound by full stdout")
   if "phase" in rq:require(rq["phase"]==rr["phase"] and rq["case_mode"]==rr["case_mode"] and rq.get("scenario")==rr.get("scenario"),"same actual case selection")
   if "native" in rr:require(rq["native"]==rr["native"],"same actual image")
   if "inputs" in rq and "worker" in rq["inputs"]:
    whole=[k for k,v in js("PUBLIC_BYTE_INDEX.json").items() if not k.startswith("records/") and v["original"]=={a:rq["inputs"]["worker"][a] for a in ("bytes","sha256")}]
    require(whole,"actual entire worker included")
    require(request["args"]==["-I","-S","-B",rq["inputs"]["worker"]["path"]],"actual exact executable entry")
   if "client_root" in rr:require(rq["client_root"]==rr["client_root"],"actual full client root")
   if "client14" in rr:
    sp=next((k for k,v in js("PUBLIC_BYTE_INDEX.json").items() if k.endswith("STATIC_REPORT.json") and v["original"]=={a:rq["static_report"][a] for a in ("bytes","sha256")}),None)
    require(sp is not None,"actual static client report included")
    sr=js(sp);side="before" if rq.get("phase")=="baseline" else rq.get("client_version","after")
    require(rr["client14"]==sr["client14_"+side],"actual complete fourteen binding")
 require(len(ids)==len(set(ids)),"all fresh warning/reference/candidate job identities separate")
 report=dict(status="PASS_PORTABLE_COMPLEX_GRAD_LITERAL_STATIC_REPLAY",package_files=len(actual),logical_evidence_files=sum(map(len,INDEX.values())),
  complete14_inverse=True,changed_function="_literal",source_inserted_bytes=23,whole_function_before_bytes=790,whole_function_after_bytes=813,
  unchanged_client_files=13,independent_negatives=negative,actual_native_groups=12,actual_native_observations=46,
  original_overflow_groups=5,original_overflow_observations=20,explicit_dtype_fixture_observations=26,
  original_factory_baseline_failed=True,original_reference_path_failure_preserved=True,actual_authorities=len(authorities),
  recorded_actual=evidence,counts=counts,all_original_14_limits_preserved=True,command90_changed=False,
  global_warning_state_and_scalar_methods_unchanged=True,raw_binary_frames_and_owner_uint64_unchanged=True,
  executed_now=dict(native=False,Torch=False,compiler=False,source=False,cold=False),full_SOURCE_qualified=False,all17_closed=False)
 out.mkdir(parents=True,exist_ok=False);b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"whole declared CLI report")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
