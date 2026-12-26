#!/usr/bin/env python3
"""Offline complex-slot composition, actual scalar tests, complete wire and ownership records."""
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
 T=load("complex_public_T","code/TRANSFORM.py");V=load("complex_public_V","code/INDEPENDENT_VERIFIER.py")
 IT=load("complex_parent_IT","parents/INT_TRANSFORM.py");IV=load("complex_parent_IV","parents/INT_VERIFIER.py")
 FT=load("complex_parent_FT","parents/FLOAT_TRANSFORM.py");FV=load("complex_parent_FV","parents/FLOAT_VERIFIER.py")
 s=js("static/STATIC_REPORT.json");iv=js("static/COMPLETE14_AND_SCALAR_COMPOSITION_FORWARD_INVERSE.json")
 for d in js("static/PACKAGING_TEMPLATE_COMPLETE_DERIVATION.json")["repairs"]:inverse(d)
 require(len(iv["before"])==len(iv["after"])==14 and len(iv["whole_changed"])==1 and len(iv["unchanged"])==13,"complete14")
 changed=[]
 for rel in iv["before"]:
  b=raw("client/before/"+rel);a=raw("client/after/"+rel)
  require(pin(b)=={k:iv["before"][rel][k] for k in ("bytes","sha256")} and pin(a)=={k:iv["after"][rel][k] for k in ("bytes","sha256")},"complete client pin")
  if b!=a:
   changed.append(rel);e=iv["whole_changed"][rel]
   require(b==e["whole_before"].encode() and a==e["whole_after"].encode(),"whole before/after")
   require(T.transform(b)==a and T.inverse(a)==b and V.verify(b,a)==s["facts"],"independent complex insertion")
  else:require(rel in iv["unchanged"],"unchanged13")
 require(changed==["heptatorch/_tensor.py"] and s["HIA_unchanged"] and s["source82_unchanged"],"only scalar slot")
 original=raw("parent-contexts/canonical.py");f=raw("parent-contexts/float-after.py")
 b=raw("client/before/heptatorch/_tensor.py");a=raw("client/after/heptatorch/_tensor.py")
 require(FT.transform(original)==f and FT.inverse(f)==original and IT.transform(f)==b and IT.inverse(b)==f,"whole prior scalar composition")
 require(FT.transform(IT.transform(original))==b,"float and int commute")
 require(FV.verify(original,f,raw("upstream/python_variable_methods.cpp"),raw("upstream/TypeCast.h"),raw("upstream/overflows.h"))==s["stages"]["float_facts"],"whole original float verification")
 require(IV.verify(f,b)==s["stages"]["integral_facts"],"whole accepted int verification")
 require(iv["whole_changed"]["heptatorch/_tensor.py"]["whole_canonical"].encode()==original and
  iv["whole_changed"]["heptatorch/_tensor.py"]["whole_float_after"].encode()==f,"full four contexts")
 negative=[]
 for name,bad in [
  ("drop_shared_warning",a.replace(T.METHOD.encode(),T.METHOD.replace("                _warn_scalar_requires_grad_once()","                pass").encode(),1)),
  ("wrong_count_exception",a.replace(T.METHOD.encode(),T.METHOD.replace("raise ValueError(","raise RuntimeError(").encode(),1)),
  ("drop_imaginary_result",a.replace(T.METHOD.encode(),T.METHOD.replace("return complex(self.item())","return complex(self.item().real)").encode(),1)),
  ("change_parent_helper",a.replace(b"_SCALAR_REQUIRES_GRAD_WARNED = True",b"_SCALAR_REQUIRES_GRAD_WARNED = False",1)),
  ("second_global_state",a+b"\n_COMPLEX_WARNED = False\n")]:
  try:V.verify(b,bad)
  except (AssertionError,ValueError):negative.append(dict(name=name,rejected=True))
  else:raise ValueError("independent negative accepted")
 require(negative==s["negative_controls"],"all original negatives")
 D1=load("deferred_previous_T","deferred-v1/code/TRANSFORM.py");D1V=load("deferred_previous_V","deferred-v1/code/INDEPENDENT_VERIFIER.py")
 DT=load("deferred_final_T","code/DEFERRED_TRANSFORM.py");DV=load("deferred_final_V","code/DEFERRED_VERIFIER.py")
 ds=js("deferred/STATIC_REPORT.json");d1s=js("deferred-v1/STATIC_REPORT.json")
 di=js("deferred/COMPLETE14_DEFERRED_WARNING_FORWARD_INVERSE.json");one=js("deferred/DEFERRED_V1_TO_V2_COMPLETE_FORWARD_INVERSE.json")
 require(len(di["before"])==len(di["after"])==14 and di["before"]==ds["client14_before"] and di["after"]==ds["client14_after"],"complete final14")
 before_scalar=raw("client/after/heptatorch/_tensor.py")
 for rel in di["before"]:
  b=raw("client/after/"+rel);new=raw("client/final/"+rel)
  require(pin(b)=={k:di["before"][rel][k] for k in ("bytes","sha256")} and pin(new)=={k:di["after"][rel][k] for k in ("bytes","sha256")},"each final client identity")
  if rel=="heptatorch/_tensor.py":
   prior=raw("client/deferred-v1/"+rel);delta=one["whole_changed"][rel]
   require(D1.transform(b)==prior and D1.inverse(prior)==b and D1V.verify(b,prior)==d1s["facts"],"prior deferred body independent verification")
   require(DT.transform(b)==new and DT.inverse(new)==b and DV.verify(b,new)==ds["facts"],"final deferred whole body independent verification")
   line=b"        warning_error.__cause__ = None\n"
   require(prior.count(line)==1 and prior.replace(line,b"",1)==new,"only cause assignment removed")
   require(delta["whole_before"].encode()==prior and delta["whole_after"].encode()==new and delta["removed_line"].encode()==line,"complete sibling inverse")
   require(di["whole_changed"][rel]["whole_before"].encode()==b and di["whole_changed"][rel]["whole_after"].encode()==new,"whole final reverse")
  else:require(b==new==raw("client/deferred-v1/"+rel),"all other thirteen unchanged")
 projection=load("final_current_projection","code/CURRENT_FLOAT_PROJECTION.py")
 main=js("current-main/COMPLETE_FORWARD_INVERSE.json");current=raw("current-main/after.py");original_current=raw("current-main/before.py")
 require(main["whole_before"].encode()==original_current and main["whole_after"].encode()==current,"current canonical complete endpoints")
 require(DT.transform(T.transform(original_current))==current and T.inverse(DT.inverse(current))==original_current,"canonical method composition full inverse")
 projected,current_facts=projection.legacy_float_source(current,ROOT)
 require(projected==original_current and len(current)==71923 and len(raw("client/final/heptatorch/_tensor.py"))==71598,"strict current Float CI legacy projection")
 ci=js("current-main/FLOAT_CI_COMPLETE_FORWARD_INVERSE.json")
 require(ci["original"]["whole"].encode()==raw("float-regression/original/tensor-float-protocol-r46.yml") and ci["after"]["whole"].encode()==raw("current-main/tensor-float-protocol-r46.yml"),"explicit workflow whole endpoints")
 require(ci["original63_package_CLI_and109_218_assertions_unchanged"] and ci["current_method_checked_by_complete_reverse_projection"],"historical Float qualification retained")
 final_negative=[]
 for label,old,new in [
 ("lost_body_priority",b"                raise\n            if pending:",b"                raise warning_error\n            if pending:"),
 ("second_once_consumption",b"    return True\n\n\ndef _dispatch",b"    _SCALAR_REQUIRES_GRAD_WARNED = False\n    return True\n\n\ndef _dispatch"),
 ("lost_stderr",b"                hook(type(warning_error), warning_error, None)",b"                pass"),
 ("wrong_count_error",b'raise ValueError("only one element tensors can be converted to Python scalars")',b'raise RuntimeError("only one element tensors can be converted to Python scalars")'),
 ("wrong_float_overflow",b"value.imag != 0",b"value.imag == 0")]:
  final=raw("client/final/heptatorch/_tensor.py");require(old in final,"negative source")
  try:DV.verify(before_scalar,final.replace(old,new,1))
  except (AssertionError,ValueError,SyntaxError):final_negative.append(dict(label=label,rejected=True))
  else:raise ValueError("independent deferred negative accepted")
 require(final_negative==ds["negative_controls"],"all deferred negative controls")
 common=load("ITEM_COMMON","code/ITEM_COMMON.py");IC=load("INT_COMMON","code/INT_COMMON.py")
 CC=load("complex_current_common","execution/COMPLEX_COMMON.py")
 native=load("complex_original_decoder","client/before/heptatorch/_native.py")
 owner=load("complex_original_owner","code/owner/owner_observer.py")
 contract=CC.scalar_contracts(raw("upstream/python_variable_methods.cpp"))
 test_contract=CC.original_test_contract(raw("upstream/test_tensor_creation_ops.py"))
 require(contract==s["contract"] and test_contract==s["original_test_contract"],"fixed whole contracts and stable312 AST")
 _,method=CC.original_method(raw("upstream/test_tensor_creation_ops.py"))
 require(method==raw("upstream/TestTensorCreation.test_simple_scalar_cast.py"),"complete894B original method")
 population=CC.cases();require(population==js("static/FINITE_CONTRACT_CASES.json") and len(population)==96,"whole96 literal cases")
 repair=js("execution/REPAIR.json");cw=js("execution/COMPLETE_WORKER_AND_COMMON_FORWARD_INVERSE.json")
 cur=cw["worker"]["whole_before"].encode()
 require(cur==raw("code/TEST_COMPLEX.py"),"original failed worker bytes")
 for old,new in cw["worker"]["exact_edits"]:
  require(cur.count(old.encode())==1,"one worker forward span");cur=cur.replace(old.encode(),new.encode(),1)
 require(cur==cw["worker"]["whole_after"].encode()==raw("execution/TEST_COMPLEX.py"),"whole current worker")
 for old,new in reversed(cw["worker"]["exact_edits"]):
  require(cur.count(new.encode())==1,"one worker reverse span");cur=cur.replace(new.encode(),old.encode(),1)
 require(cur==raw("code/TEST_COMPLEX.py"),"whole worker inverse")
 require(cw["common"]["whole_before"].encode()==raw("code/COMPLEX_COMMON.py") and
  cw["common"]["whole_after"].encode()==raw("execution/COMPLEX_COMMON.py") and
  cw["common"]["whole_before"]+cw["common"]["exact_append"]==cw["common"]["whole_after"],"exact origin projection append")
 for wrong in (CC.WARNING,CC.WARNING+CC.CPP_WARNING_SUFFIX+" ",CC.WARNING+CC.CPP_WARNING_SUFFIX.replace(":820.",":821.")):
  try:CC.reference_record(dict(kind="value",warnings=[dict(type="builtins.UserWarning",text=wrong)]))
  except ValueError:pass
  else:raise ValueError("unbound warning origin accepted")
 require(repair["product_unchanged"] and repair["original_assertions_unchanged"] and repair["raw_warnings_and_raw_errors_preserved"],"explicit repair boundary")
 ref=obj("reference","REPORT.json");base=obj("baseline","REPORT.json");fixed=obj("candidate","REPORT.json");first=obj("reference_failure","REPORT.json")
 require(first["failed_contracts"]==1 and not first["original_mixed_failed"] and first["status"]=="FAIL_COMPLEX_SCALAR_FINITE_NATIVE","original reference expectation failure retained")
 require(artifact("reference_failure","REPORT.json")==raw("execution/ORIGINAL_REFERENCE_FAILURE.json"),"all first failure bytes")
 require([r["actual"] for r in first["rows"]]==[r["actual"] for r in ref["rows"]],"repair changes no captured original value, warning or error")
 require(ref["status"]=="PASS_COMPLEX_SCALAR_REFERENCE" and base["status"]=="FAIL_COMPLEX_SCALAR_FINITE_NATIVE" and fixed["status"]=="PASS_COMPLEX_SCALAR_FINITE_NATIVE","actual matrix states")
 forms=[(r["name"],style) for dtype in IC.DTYPES for r in population if r["dtype"]==dtype for style in IC.STYLES]
 reference_rows={(r["name"],r["style"]):r for r in ref["rows"]}
 require(base["failed_contracts"]==202 and fixed["failed_contracts"]==ref["failed_contracts"]==0,"baseline and candidate exact failures")
 def actual_contract(r):
  require(r["contract"]==contract and r["original_test_contract"]==test_contract,"same complete original contracts")
  require(r["provenance"]["status"]=="PASS" and len(r["provenance"]["checks"])==11 and all(r["provenance"]["checks"].values()),"all eleven original predicates")
  require(not r["numerical_Tensor_fallback"] and not r["source_compiler_cold_executed"] and not r["full_SOURCE_or_17_gate_qualification"],"exact scope")
  for name in ("common_utils","expecttest"):
   require({k:r["framework_files"][name][k] for k in ("bytes","sha256")}==pin(raw("upstream/"+name+".py")),"whole real assertion framework")
 for label,r in (("reference",ref),("baseline",base),("candidate",fixed)):
  actual_contract(r)
  require(r["population"]==population and r["cases"]==96 and r["protocol_forms"]==288 and [(x["name"],x["style"]) for x in r["rows"]]==forms,"all forms no deduplication")
  for row in r["rows"]:
   expected=CC.reference_record(reference_rows[(row["name"],row["style"])]["actual"])
   if label=="reference":require(row["status"]=="PASS","reference complete pass")
   else:
    require(row["expected"]==expected and (row["actual"]==expected)==(row["status"]=="PASS"),"actual full event comparison")
    if label=="candidate":require(row["status"]=="PASS","all candidate forms")
   if row["actual"]["kind"]=="value":
    require(row["actual"]["type"]=="builtins.complex" and len(bytes.fromhex(row["actual"]["binary128"]))==16,"exact builtin complex bits")
  m=r["original_mixed"]
  require(m["method"]==test_contract["method"] and m["ast312_sha256"]==test_contract["ast312_sha256"] and m["whole_original_method_unchanged"] and m["original_numerical_assertions_unmodified"],"whole original mixed method")
  if label=="baseline":
   require(m["status"]=="FAIL_COMPLETE_ORIGINAL_MIXED_SCALAR_TEST" and m["counts"]==dict(assertEqual=6,assertRaises=0) and m["factory_calls"]==3,"actual original baseline stops on imaginary scalar")
   require(m["factory_inputs"]==ref["original_mixed"]["factory_inputs"][:3],"original baseline input prefix")
  else:
   require(m["status"]=="PASS_COMPLETE_ORIGINAL_MIXED_SCALAR_TEST" and m["counts"]==dict(assertEqual=7,assertRaises=11) and m["factory_calls"]==8,"all18 original assertions")
   require(m["factory_inputs"]==ref["original_mixed"]["factory_inputs"],"all8 original literal inputs")
   require(len(m["assertion_calls"])==18 and all(x["source_file"]==r["framework_files"]["common_utils"]["path"] for x in m["assertion_calls"]),"actual original framework calls")
 DC=load("deferred_current_common","deferred/observer/COMPLEX_COMMON.py")
 dp=js("EXECUTION_PLAN.json");warning_counts={};native_reports={"baseline":base,"candidate":fixed}
 require(set(DC.deferred_scenarios())==set(dp["reference19"]) and len(dp["reference19"])==19 and len(set(dp["native14"]))==len(dp["native14"])==14 and set(dp["native14"])|set(dp["blocked_native"])==set(dp["reference19"]) and not set(dp["native14"])&set(dp["blocked_native"]),"exact finite fresh-process populations")
 for scenario in dp["reference19"]:
  rr=obj("deferred_reference_"+scenario,"REPORT.json");actual_contract(rr)
  require(rr["status"]=="PASS_COMPLEX_SCALAR_REFERENCE" and rr["scenario"]==scenario and rr["failed_contracts"]==0,"actual original deferred reference")
  specs=DC.deferred_scenarios()[scenario]
  require(rr["population"]==DC.deferred_population() and len(rr["rows"])==len(specs),"whole original deferred reference sequence")
  if scenario not in dp["native14"]:
   require(scenario.startswith("float_overflow_") and dp["blocked_native"][scenario]=="canonical tracked complex literal is outside this candidate factory acceptance","explicit five canonical factory blocks")
   continue
  cp="deferred_final_"+scenario;cr=obj(cp,"REPORT.json");actual_contract(cr)
  require(cr["status"]=="PASS_COMPLEX_SCALAR_FINITE_NATIVE" and cr["failed_contracts"]==0 and cr["scenario"]==scenario,"actual final deferred result")
  require(cr["population"]==rr["population"] and len(cr["rows"])==len(specs) and cr["client14"]==ds["client14_after"],"same full14 final candidate and sequence")
  require(cr["literal_input_selection"]["required_names"]==sorted({v["name"] for v in specs}),"only actual scenario inputs, no unused complex literal")
  for sr,nr in zip(rr["rows"],cr["rows"]):
   e=DC.deferred_reference_record(sr["actual"])
   require(nr["actual"]==nr["expected"]==e and sr["status"]==nr["status"]=="PASS","full warning, body error, stderr and sys.last event")
  native_reports[cp]=cr;warning_counts[scenario]=len(specs)
 require(sum(warning_counts.values())==54,"all fourteen accepted sequences with fifty-four calls")
 mr=obj("metadata_reference","REPORT.json");mb=obj("metadata_previous","REPORT.json");ma=obj("metadata_final","REPORT.json")
 for rr in (mr,mb,ma):actual_contract(rr)
 require(mr["status"]=="PASS_COMPLEX_SCALAR_REFERENCE" and mb["failed_contracts"]==4 and ma["failed_contracts"]==0,"real suppression baseline failure and repaired pass")
 for refrow,badrow,goodrow in zip(mr["rows"],mb["rows"],ma["rows"]):
  expected=DC.deferred_reference_record(refrow["actual"])
  require(expected==goodrow["actual"]==goodrow["expected"] and goodrow["status"]=="PASS","full final exception metadata")
  require(expected["last_warning_exception"]["suppress_context"] is False and badrow["actual"]["last_warning_exception"]["suppress_context"] is True,"actual suppression distinction")
  prior=dict(badrow["actual"]);prior["last_warning_exception"]=dict(prior["last_warning_exception"],suppress_context=False)
  require(prior==expected and badrow["status"]=="FAIL","only actual observed suppression field differs")
 require(len(mr["rows"])==len(mb["rows"])==len(ma["rows"])==4,"whole metadata case")
 native_reports["metadata_previous"]=mb;native_reports["metadata_final"]=ma
 blocked=obj("unused_complex_factory_failure","REPORT.json")
 require(blocked["status"]=="FAIL_COMPLEX_SCALAR_TEST_EXECUTION" and "only floating-point tensors can require gradients" in blocked["failure"]["text"],"preserved canonical literal acceptance failure")
 priority=obj("original_warning_priority_failure","REPORT.json")
 require(priority["status"]=="FAIL_COMPLEX_SCALAR_FINITE_NATIVE" and priority["failed_contracts"]==1,"original expectation error preserved")
 require(priority["rows"][0]["actual"]["type"]=="builtins.ValueError" and priority["rows"][0]["actual"]["warnings"]==[],"actual body failure has priority")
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
 # Original Float109 remains a separate actual comparison population.
 fc=js("float-regression/CASES.json");fcompare=obj("float_comparison","REPORT.json")
 fworker=ast.parse(raw("float-regression/COMPARE.py"));fun=[n for n in fworker.body if isinstance(n,ast.FunctionDef) and n.name=="expected_record"]
 require(len(fun)==1,"whole exact original Float reference projector")
 ns=dict(copy=__import__("copy"),require=require,warning_message=CC.WARNING,suffix=CC.CPP_WARNING_SUFFIX)
 exec(compile(ast.fix_missing_locations(ast.Module(body=fun,type_ignores=[])),"recorded-original-float-projector","exec"),ns)
 float_counts={};float_wire={}
 for group in ("normal","warning_error_first"):
  name="float_"+group;r=obj(name,"REPORT.json");reference=js("float-regression/reference-"+group+".json")
  specs=fc["groups"][group];expected=[ns["expected_record"](e) for e in reference["events"]]
  require(reference["status"]=="PASS_FLOAT_PROTOCOL_FIXED_REFERENCE_CAPTURE" and r["status"]=="PASS_SCALAR_FLOAT_FINITE_NATIVE" and r["failed_contracts"]==0,"whole original float finite success")
  require(r["case_count"]==len(specs)==len(r["events"])==len(expected) and r["events"]==expected,"all original float event dictionaries")
  require(r["client14"]==ds["client14_after"] and r["native"]["sha256"]==lock["native_sha256"],"same final candidate and image")
  require(len(r["checks"])==len(specs) and all(e["status"]=="PASS" and e["differing_fields"]==[] for e in r["checks"]),"all exact native Float checks")
  for terminal in (r["native_terminal"],r["replay_terminal"]):
   require(terminal["exit_code"]==0 and terminal["clean_eof"] and terminal["process_stopped"] and terminal["cleanup_errors"]==[] and terminal["stderr"]["bytes"]==terminal["stdout_after_responses"]["bytes"]==0,"Float native/replay terminal")
  req=artifact(name,"native/transport/requests.frames.bin");res=artifact(name,"native/transport/responses.frames.bin")
  require(req==artifact(name,"replay/requests.frames.bin") and res==artifact(name,"replay/responses.frames.bin"),"whole Float raw frames")
  rf,sf=frames(req,b"HTOWNR01"),frames(res,b"HTOWNS01");decoded=[native._parse_response(x) for x in sf]
  require(len(rf)==len(sf)==r["frames"],"whole Float frame count")
  checks={x["id"]:x for x in r["owner_checks"]}
  for spec,event in zip(specs,r["events"]):
   e=checks[spec["id"]];count=1
   for size in event["shape"]:count*=size
   commands=[];pairs=[]
   for j in range(e["frame_start"],e["frame_end"]):
    cs=common.commands(rf[j]);require(len(cs)==len(decoded[j]),"Float full batch response")
    commands.extend(cs);pairs.extend(zip(cs,decoded[j]))
   # The unchanged Float109 population already includes eight recorded rank-N literals.
   high_rank=len(event["shape"])>4
   meta_codes=[147,96] if high_rank else [13,96]
   core=[meta_codes] if count!=1 else [meta_codes,meta_codes,meta_codes,[147 if high_rank else 98]]
   want=[x for cg in core for x in ([60130]+cg+[60130] if not spec["grad_enabled"] else cg)]
   require([c[0] for c in commands]==want,"Float original metadata/item/error order")
   for command,response in pairs:
    require(response.opcode==command[0],"Float actual response opcode")
    if command[0]==13:
     words=struct.unpack("<16Q",response.payload)
     require(response.value==command[1] and words[0]==len(event["shape"]) and list(words[3:3+words[0]])==event["shape"] and words[1]==count and words[2]==int(event["requires_grad"]),"Float actual complete metadata")
    elif command[0]==147:
     require(high_rank and command[1]==1 and command[2] in (2,3) and response.value==command[3],"original recorded rank-N operation")
     if command[2]==2:
      words=struct.unpack("<"+str(len(response.payload)//8)+"Q",response.payload);rank=len(event["shape"])
      require(len(words)==14+2*rank and words[0]==1 and words[1]==dtypecode[event["dtype"].split(".")[-1]] and words[2]==rank and words[3]==count and words[9]==int(event["requires_grad"]) and list(words[14:14+rank])==event["shape"],"original full rank-N metadata record")
     else:require(response.payload.hex()==event["input_logical_bytes_before"],"original complete rank-N literal bytes")
    elif command[0]==96:
     dtype=event["dtype"].split(".")[-1]
     if high_rank:
      require(command[2]==2,"original rank-N dtype query")
      code,w,incarnation,leaf,view=struct.unpack("<5Q",response.payload)
      require(response.value==code and view==0,"original literal type response")
     else:
      require(command[2]==0,"original four-rank dtype query")
      code,w,incarnation,leaf=struct.unpack("<4Q",response.payload)
     require(code==dtypecode[dtype] and w==width[dtype] and incarnation and leaf in (0,1),"Float actual dtype")
    elif command[0]==98:require(response.payload.hex()==event["input_logical_bytes_before"] and response.value==1,"Float actual scalar bytes")
    else:require(command[0]==60130 and response.value==command[1] and response.payload==b"","Float native grad-mode switch")
   require(event["input_logical_bytes_before"]==event["input_logical_bytes_after"],"actual Float input bytes unchanged")
  indexes=obj(name,"native/owners/index.json");replay=r["owner_replay"];byraw={}
  require(len(indexes)==replay["expected_reads"]==replay["reads"]==len(replay["records"])==2*len(specs)+2 and replay["status"]=="PASS","all original Float Owner reads")
  for row,rr in zip(indexes,replay["records"]):
   d=lzma.LZMADecompressor();data=d.decompress(artifact(name,"native/owners/"+row["raw"]))
   require(d.eof and not d.unused_data and len(data)==row["length"] and hashlib.sha256(data).hexdigest()==row["sha256"],"full Float Owner bytes")
   require(rr["equal"] and rr["sha256"]==row["sha256"] and rr["bytes"]==row["length"] and rr["frame"]==row["frame"],"whole Float Owner replay")
   mem=owner.Memory(data);census=obj(name,"native/owners/"+row["census"]["path"])
   tables={str(k):{str(t):list(v) for t,v in owner.live_rows(mem,k).items()} for k in range(1,9)}
   nodes={str(i):list(owner.indexed_node(mem,i)) for i in range(1,mem.q(8)) if owner.indexed_node(mem,i)[38]}
   require(census["all_eight_live_tables"]==tables and census["all_live_descriptors84"]==nodes and census["live_counts"]==mem.live_counts(),"Float all8/all84 full census")
   byraw[row["raw"]]=data
  for ck in r["owner_checks"]:
   before=byraw[ck["before"]["raw"]];after=byraw[ck["after"]["raw"]];bm=owner.Memory(before);am=owner.Memory(after)
   require(before==after and ck["complete_owner_equal"] and all(owner.live_rows(bm,k)==owner.live_rows(am,k) for k in range(1,9)),"Float complete read-only Owner")
   require(all(bm.node(t)==am.node(t) for t in owner.live_rows(bm,1)) and ck["input84_equal"],"all Float descriptors preserved")
  initial=owner.Memory(byraw[indexes[0]["raw"]]);token,row=next(iter(owner.live_rows(initial,1).items()));node=initial.node(token)
  owner.descriptor_only_contract(byraw[indexes[-1]["raw"]],row[6],node[27],node[28])
  float_counts[group]=len(specs);float_wire[group]=dict(frames=len(rf),owner_reads=len(indexes),input84_checks=len(specs))
 require(sum(float_counts.values())==fcompare["original_comparison_calls"]==len(fcompare["events"])==109 and all(e["status"]=="PASS" for e in fcompare["events"]),"actual original Float109 comparison")
 require(fcompare["status"]=="PASS_DIFFERENTIAL_SCALAR_FLOAT_ORIGINAL_COMPARISON" and not fcompare["native_executed"] and fcompare["Torch_executed"],"original comparer execution boundary")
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
 report=dict(status="PASS_PORTABLE_COMPLEX_DEFERRED_SCALAR_STATIC_REPLAY",package_files=len(actual),logical_evidence_files=sum(map(len,INDEX.values())),
  client_members=14,changed_methods=["Tensor.__complex__","Tensor.__float__","shared scalar warning reservation/dispatch"],
  final_method_bytes=dict(complex=750,float=1006,shared_helper=1881),
  complete14_inverse=True,current_main_complete_inverse=True,Float_CI_explicit_legacy_projection=True,
  six_dtype_cases=96,matrix_forms=288,baseline_matrix_failures=202,candidate_matrix_failures=0,
  complete_original_mixed_method_bytes=894,original_mixed_assertEqual=7,original_mixed_assertRaises=11,original_mixed_factory_calls=8,
  original_mixed_baseline_failed=True,reference_deferred_groups=19,native_deferred_groups=14,native_deferred_calls=54,
  blocked_canonical_factory_groups=dp["blocked_native"],metadata_baseline_failures=4,metadata_final_failures=0,
  float_original_cases=float_counts,float_original_comparisons=109,float_wire=float_wire,
  reference_warning_suffix_projection_exact=True,original_failures_preserved=True,
  independent_negatives=negative,deferred_negatives=final_negative,recorded_actual=evidence,actual_authorities=len(authorities),
  raw_binary_frames_and_owner_uint64_unchanged=True,
  executed_now=dict(native=False,Torch=False,compiler=False,source=False,cold=False),full_SOURCE_qualified=False,all17_closed=False)
 out.mkdir(parents=True,exist_ok=False);b=enc(report);(out/"REPORT.json").write_bytes(b);require((out/"REPORT.json").read_bytes()==b,"complete report output")
 print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**pin(b))),sort_keys=True),flush=True)
if __name__=="__main__":main()
