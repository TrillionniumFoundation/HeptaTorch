#!/usr/bin/env python3
"""Full real HIA entry over unchanged fresh60/160 reference; no Torch/native/host math."""
import ast,collections,copy,hashlib,importlib.util,json,lzma,stat,struct,sys,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";C=B/"continuation-inputs";E=B/"targeted-grad-retaintrue-saved-errors-draft-v1";S=E/"source-v1";O=B/"integrated-retaintrue-math1300-draft-v1/new60-model-v1";REF=E/"reference-v1"
MATH_SOURCE_SHA="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79";MATH_PARENT_SHA="f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9"
SOURCE="893e136ca7fefabeb0af08b3ac8f4109f7c68f2b15c583184d2a8bb2ad9b5b20";PARENT="bb89b53f8ab6352a616a95e233c4c634f4368143cde8c56c736f314e4ba3069c"
V11=C/"model-targeted-grad-retained-intermediate-v11.py";V11_SHA="aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c"
BASELINE=C/"native-retained-saved-retaintrue-baseline-v3.py";BASELINE_SHA="c212e9415245714b6919c7f7f1978ad89b0c193b3b4bc121fcca74227b23e677"
BOUNDARY=C/"model-targeted-saved-exception-boundaries-v1.py";BOUNDARY_SHA="22c5735879503b73ae06ce3b0c679f03e753d100e9533a966a59f838dc7fa140"
WATCH={};ACTIVE=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,why):
 if not ok:raise AssertionError(why)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat();sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete input "+str(path));need(pin is None or sha(raw)==pin,"whole SHA "+str(path));need(path not in WATCH or WATCH[path]==raw,"whole input unchanged");WATCH[path]=raw;return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw))
def save(path,value):return write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,pin,name):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def authority(path,pin,job):
 a=json.loads(read(path,pin))
 def item(k):
  b=[v["text"]for v in a[k]["content"]if v["type"]=="text"];need(len(b)==1,"one full raw authority");return json.loads(b[0])
 t=item("status");o=item("output")
 need(t["job_id"]==o["job_id"]==job and t["state"]=="succeeded"and t["exit_code"]==0 and t["output_complete"]is True and t["output_durable"]is True and t["timed_out"]is False and t["cancelled"]is False,"actual complete authoritative terminal")
 for k in("stdout","stderr"):
  q=o[k];raw=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"]is True and q["next_offset"]==q["size"]==len(raw)and q["text"].encode()==raw and t["log_bytes"][k]["seen"]==t["log_bytes"][k]["stored"]==len(raw)and t["log_errors"][k]is None and t["log_truncated"][k]is False and t["log_synced"][k]is True,"whole complete original authority stream")
 need(o["stderr"]["size"]==0,"empty actual stderr");return t,o
def admit_previous_source(directory):
 candidate=read(S/"aggregate.hepta",SOURCE);parent=read(S/"complete-parent.hepta",PARENT);need(parent==read(B/"targeted-grad-retained-intermediate-draft-v1/source-v1/aggregate.hepta",PARENT),"whole frozen BB parent")
 build=module(S/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","retaintrue60_fixed_build")
 parsed=build.parse_source(candidate);old=build.parse_source(parent)["definitions"];new=parsed["definitions"]
 dr=read(S/"whole-source-derivation.json","5b61a9e9a686aa5540f2aac6dd05dd9a08f4a35b3567ef84e053fc145c9dedfe");d=json.loads(dr)
 need(parsed["functions"]==len(old)==1271 and len(d["changed_functions"])==1 and d["added_functions"]==[],"actual 1271 single changed function")
 r=d["changed_functions"][0];need(r["name"]=="native_targeted_grad_error_single_request","only declared predicate")
 a=read(Path(r["before"]["path"]),r["before"]["sha256"]);b=read(Path(r["after"]["path"]),r["after"]["sha256"]);need(a==old[r["name"]]and b==new[r["name"]],"whole before/after bodies")
 inverse=b.decode()
 for edit in reversed(r["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"full function inverse occurrence");inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
 need(inverse.encode()==a and candidate.count(b)==1 and candidate.replace(b,a,1)==parent and set(new)==set(old)and all(new[n]==old[n]for n in old if n!=r["name"]),"complete source inverse and1270 whole unchanged functions")
 for name,pin in(("owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),("step_impl.hepta","1dd757c7267dd9e88233a00ab4761592acfef568893175225bffd99682f89171"),("build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a")):
  need(read(S/name,pin)==read(B/"targeted-grad-retained-intermediate-draft-v1/source-v1"/name,pin),"unchanged complete original support")
 for name,pin in(("all-function-ssa.json","c6557786a35fbc92011ded9c8fdcd18af3f137af65e93cac90315236648b1a4f"),("actual-retention-release-gate-proof.json","00c49345d78bc6d03e362987443029e44e0bd10ed6c5fda73c2885a005f51010"),("retained-retaintrue-contract.json","df8a61a0799533cce7e00d884839a174cbe7b3db6df445d8bfe7495c24199a2d")):read(S/name,pin)
 inv=json.loads(read(S/"input-inventory.json","f92a1d9d6b22c98a6e6202bc39cd20e8cc82df06c79fa6af803cfabd28495d41"))
 for path,row in inv.items():need(len(read(Path(path),row["sha256"]))==row["bytes"],"complete input inventory")
 manifest=json.loads(read(S/"partition/manifest.json","4cd84bf6b14085ef4b43f8b37819ec0063816202507cd3d6ff98be82c3a24af0"))
 need(read(S/"partition/runtime.hepta",SOURCE)==candidate and len(manifest["units"])==25,"full25 source partition")
 for row in manifest["units"]:read(S/"partition"/row["path"],row["sha256"])
 _,_,summary=build.check_sources(manifest,S/"partition",read)
 report=json.loads(read(S/"report.json","5e46cafca5c3114b055673ff725b332213f084130aa4883ac208402682f07859"));need(report["partition_summary"]==summary and report["whole_parent_byte_inverse"]is True and report["unchanged_complete_functions"]==1270,"whole actual source report")
 terminal,output=authority(S/"actual-authority-raw-v1.json","8d2e8479dee2cf409c6134a64ca64a6b039bba03136a078c79b39315917c2120","1a266bcbcdc-10ced-a8a8")
 need(json.loads(output["stdout"]["text"])==report,"actual whole source report emitted")
 write(directory/"complete-source-derivation.json",dr);save(directory/"source-admission.json",dict(source_sha256=SOURCE,parent_sha256=PARENT,functions=1271,changed=[r["name"]],unchanged=1270,physical_units=25,whole_inverse=True,source_only=True,old_qualification_transferred=False));return candidate
def admit_source(directory):
 old=admit_previous_source(directory/"complete-original893e-admission")
 helper=module(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/admit-retaintrue-math1300-source-v1.py"),"d441018b5e3179889e8b95945077f8b76c804ad0cc2963e7267bdd602ebc6dcb","new60_math1300_complete_admission")
 raw,proof=helper.admit(read);need(sha(old)==SOURCE and sha(raw)==MATH_SOURCE_SHA,"complete original source and independent new source")
 save(directory/"source-admission.json",proof);return raw
def admit_reference():
 ns=dict(p=types.SimpleNamespace(read=read),REF=REF,B=B,need=need,Path=Path,json=json)
 segment=" refreport=json.loads(p.read(REF/\"report.json\",\"2f97851fc40767fe387528338c37db2a78f21cd5c6a9de749373a88d44c5c327\"))\n need(refreport[\"status\"]==\"PASS_FIXED_REFERENCE_STUDY_ONLY\"and refreport[\"cases\"]==60 and refreport[\"rounds\"]==160 and all(refreport[\"original_eleven_checks\"].values())and refreport[\"installed_before_members\"]==refreport[\"installed_after_members\"]==12567,\"actual fresh fixed reference provenance\")\n authority=json.loads(p.read(REF/\"actual-authority-raw-v1.json\",\"1b0b27635235d20d2061bfbdb40838f8000d9340402e2862fea494c987755d48\"))\n status=json.loads(authority[\"status\"][\"content\"][0][\"text\"]);output=json.loads(authority[\"output\"][\"content\"][0][\"text\"])\n need(status[\"job_id\"]==output[\"job_id\"]==\"1a26699fe79-10ced-a719\"and status[\"state\"]==\"succeeded\"and status[\"exit_code\"]==0 and status[\"output_complete\"]is True and status[\"output_durable\"]is True and status[\"timed_out\"]is False,\"actual independent reference job\")\n for key in(\"stdout\",\"stderr\"):\n  q=output[key];raw=bytes.fromhex(q[\"bytes_hex\"]);need(q[\"offset\"]==0 and q[\"eof\"]is True and q[\"next_offset\"]==q[\"size\"]==len(raw)and raw==q[\"text\"].encode()and status[\"log_bytes\"][key][\"stored\"]==status[\"log_bytes\"][key][\"seen\"]==len(raw),\"whole raw reference output\")\n need(output[\"stderr\"][\"size\"]==0,\"empty reference stderr\")\n for path,entry in refreport[\"source_inputs\"].items():need(len(p.read(Path(path),entry[\"sha256\"]))==entry[\"bytes\"],\"unchanged reference source\")\n reference=[json.loads(line)for line in p.read(REF/\"observations.jsonl\",\"fbd96777472d872ae0b4e9b46bfc8a8713e20ee29c936189b85d5e28e16837f1\").splitlines()]\n cases=json.loads(p.read(REF/\"cases.json\",\"64024b95e149349af0999acf57508b584d259c1627f54b01b53509d77c40b495\"))\n need(len(reference)==len(cases)==60 and sum(len(x[\"rounds\"])for x in reference)==160 and [x[\"specification\"]for x in reference]==cases,\"entire fixed new60/160 reference\")\n p.read(B/\"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl\",\"820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da\")\n"
 # This entire admission block is verbatim from the complete failed native V3.
 need(segment in read(BASELINE,BASELINE_SHA).decode(),"complete original fresh reference admission source")
 exec(compile("def exact_reference_admission():\n"+segment+" return reference,refreport\n","<unchanged-reference-admission>","exec"),ns)
 return ns["exact_reference_admission"]()
def make_session_factory(m,boundary,candidate,before,template,out):
 raw=read(V11,V11_SHA);tree=ast.parse(raw)
 original=next(n for n in ast.walk(tree)if isinstance(n,ast.ClassDef)and n.name=="Session")
 changed=copy.deepcopy(original)
 sites=[n for n in ast.walk(changed)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="make_engine"]
 need(len(sites)==1 and len(sites[0].args)==5 and isinstance(sites[0].args[-1],ast.Constant)and sites[0].args[-1].value==1271,"one exact original source-count argument")
 sites[0].args[-1]=ast.Constant(value=1300)
 inverse=copy.deepcopy(changed);site=next(n for n in ast.walk(inverse)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="make_engine");site.args[-1]=ast.Constant(value=1271)
 need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"whole original Session AST inverse; only source function count changes")
 factory=ast.parse("def make_original_session(m,boundary,candidate,before,template,O):\n active=None\n stage=''\n done=[]\n return None\n").body[0]
 factory.body[-1:-1]=[copy.deepcopy(changed)];factory.body[-1]=ast.Return(value=ast.Tuple(elts=[ast.Name(id="Session",ctx=ast.Load()),ast.Name(id="done",ctx=ast.Load())],ctx=ast.Load()))
 need(ast.dump(factory.body[-2],include_attributes=False)==ast.dump(changed,include_attributes=False),"whole derived Session AST exact")
 nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in("packet","factory","view")];need([n.name for n in nodes]==["packet","factory","view"],"whole original constructors")
 namespace=dict(need=need,save=save,sha=sha,json=json,lzma=lzma,struct=struct,collections=collections)
 exec(compile(ast.fix_missing_locations(ast.Module(body=[*nodes,factory],type_ignores=[])),"<unchanged-V11-Session>","exec"),namespace)
 save(out/"session-derivation.json",dict(source_path=str(V11),source_sha256=V11_SHA,complete_class_AST=ast.dump(original,include_attributes=False),complete_original_AST_inverse=True,derived_class_AST=ast.dump(changed,include_attributes=False),only_change="mandatory source count1271 to1300",request_constructors_AST=ast.dump(ast.Module(body=nodes,type_ignores=[]),include_attributes=False),no_numeric_or_memory_primitive_replacement=True))
 return namespace["make_original_session"](m,boundary,candidate,before,template,out),nodes
def make_observer(out,Session):
 raw=read(BASELINE,BASELINE_SHA);text=raw.decode();old_tail=" report=dict(status=\"ACTUAL_BASELINE_DIFFERS_FROM_FIXED_REFERENCE\"if s.differences else\"ACTUAL_BASELINE_MATCHES_FIXED_REFERENCE\",case=spec[\"index\"],source_sha256=SOURCE,native_sha256=IMAGE,pid=s.native.pid,exit_code=s.native.exit_code,frames=s.native.frames,rounds=rounds,differences=s.differences,first_difference=s.differences[0]if s.differences else None,full_physical_owners_captured=True,reference_not_modified=True,native_internal_trial_not_observed=True)\n p.save(s.directory/\"report.json\",report);COMPLETE.append(dict(index=spec[\"index\"],status=report[\"status\"],frames=s.native.frames,rounds=len(rounds),differences=len(s.differences),report_sha256=sha((s.directory/\"report.json\").read_bytes())))\n ALL_DIFFERENCES.extend(dict(case=spec[\"index\"],**z)for z in s.differences)\n";new_tail=" report=dict(status=\"PURE_HIA_DIFFERS_FROM_FIXED_REFERENCE\"if s.differences else\"PASS_PURE_HIA_FIXED_REFERENCE_CASE\",case=spec[\"index\"],source_sha256=SOURCE,frames=len(s.inner.frames),rounds=rounds,differences=s.differences,first_difference=s.differences[0]if s.differences else None,full_physical_owners_captured=True,reference_not_modified=True,actual_HIA_trial_and_committed_owners_observed=True,native_executed=False)\n p.save(s.directory/\"comparison.json\",report);COMPLETE.append(dict(index=spec[\"index\"],status=report[\"status\"],frames=len(s.inner.frames),rounds=len(rounds),differences=len(s.differences),report_sha256=sha((s.directory/\"comparison.json\").read_bytes())))\n ALL_DIFFERENCES.extend(dict(case=spec[\"index\"],**z)for z in s.differences)\n"
 need(text.count(old_tail)==1,"entire original native observation report tail")
 derived=text.replace(old_tail,new_tail,1);need(derived.replace(new_tail,old_tail,1)==text,"entire original observer inverse")
 tree=ast.parse(derived);wanted={"raw_node","public_index","full_cap","classes","run_case"};nodes=[n for n in tree.body if (isinstance(n,ast.FunctionDef)and n.name in wanted)or(isinstance(n,ast.ClassDef)and n.name=="NativeCase")]
 need(len(nodes)==6,"all five whole observation functions and complete original NativeCase")
 old_tree=ast.parse(text)
 for n in nodes:
  if n.name!="run_case":need(ast.dump(n,include_attributes=False)==ast.dump(next(z for z in old_tree.body if getattr(z,"name",None)==n.name),include_attributes=False),"all unmodified full observers "+n.name)
 ownerraw=read(R/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f");memory=next(n for n in ast.parse(ownerraw).body if isinstance(n,ast.ClassDef)and n.name=="Memory")
 ns=dict(BASE=139264,MASK=(1<<64)-1,struct=struct,require=need);exec(compile(ast.Module(body=[memory],type_ignores=[]),"<unchanged-complete-Memory>","exec"),ns)
 funcs=[n for n in ast.parse(read(V11,V11_SHA)).body if isinstance(n,ast.FunctionDef)and n.name in("packet","factory","view")]
 namespace=dict(need=need,sha=sha,O=out,SOURCE=MATH_SOURCE_SHA,Memory=ns["Memory"],struct=struct,collections=collections,COMPLETE=[],ALL_DIFFERENCES=[],p=types.SimpleNamespace(save=save),ACTIVE=None)
 exec(compile(ast.Module(body=funcs+nodes,type_ignores=[]),"<whole-observer-functions-with-report-only-adapter>","exec"),namespace)
 Original=namespace["NativeCase"]
 class ModelCase(Original):
  def __init__(self,index):
   global ACTIVE
   self.index=index;self.inner=Session("case-%04d"%index);self.directory=self.inner.d;self.handles=self.inner.handles;self.events=[];self.differences=[];self.held_gradients=[];self.held_results=None;ACTIVE=self
  def frame(self,label,words,payload=b"",expected=None):
   before=bytes(self.inner.e["buffers"][1]);response=self.inner.frame(label,words,payload,expected);row=self.inner.frames[-1];self.events.append(dict(label=label,status=row["status"],whole_owner_equal=before==bytes(self.inner.e["buffers"][1]),semantic_error_committed=row["semantic_error_committed"]));return response
  def memory(self):return ns["Memory"](bytes(self.inner.e["buffers"][1]))
  def finish(self):
   global ACTIVE
   self.inner.end();ACTIVE=None
 namespace["NativeCase"]=ModelCase
 save(out/"observer-derivation.json",dict(parent_path=str(BASELINE),parent_sha256=BASELINE_SHA,complete_original_utf8=text,derived_complete_utf8=derived,edits=[dict(before=old_tail,after=new_tail,count=1)],full_original_inverse=True,whole_functions_reused=[n.name for n in nodes],only_NativeCase_overrides=["__init__","frame","memory","finish"],actual_HIA_Session_AST_unchanged=True,comparison_and_capture_predicates_unchanged=True,all_twelve_cap_fields_compared=True,Memory_complete_AST=ast.dump(memory,include_attributes=False),native_process_and_report_fields_replaced_explicitly=True))
 return namespace
# BEGIN RETAINTRUE MATH1300 NEW60 COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-math1300-new60-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="9c5f54eceba95f15dd881c3d679409559de542f49ce21031cde185f7ee5a220f","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 NEW60 COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 NEW60 COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 NEW60 COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 NEW60 COMPLETE INVERSE
def main():
 global ACTIVE
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)and"torch"not in sys.modules,"fixed isolated pure model")
 O.mkdir(exist_ok=False);read(Path(__file__));started=time.monotonic()
 for path,raw in _verify_whole_harness_inverse():need(read(path,sha(raw))==raw,"whole model inverse input")
 candidate=admit_source(O);reference,refreport=admit_reference()
 boundary=module(BOUNDARY,BOUNDARY_SHA,"retaintrue60_unchanged_real_HIA_boundary");enginedir=O/"engine";enginedir.mkdir();m=boundary.engine_module(enginedir);transcript=m.transcript();need(len(transcript)==25,"entire original public initialization")
 before=m.owner(transcript[17][0],"before");template=transcript[17][1];need(len(before)==699024 and sha(before)=="68db141a96221458a51bbcb9e5297fd358d0d6652f2077d63e119d2baeb2b10f","exact complete initialized Owner")
 (Session,done),nodes=make_session_factory(m,boundary,candidate,before,template,O);observer=make_observer(O,Session);failures=[]
 for row in reference:
  try:observer["run_case"](row)
  except BaseException as exc:
   record=dict(index=row["specification"]["index"],type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
   if ACTIVE is not None:
    raw=bytes(ACTIVE.inner.e["buffers"][1]);write(ACTIVE.directory/"failure-owner.bin.xz",lzma.compress(raw,preset=1));record.update(frames=ACTIVE.inner.frames,engine=m.engine_record(ACTIVE.inner.e),whole_owner_sha256=sha(raw));save(ACTIVE.directory/"model-failure.json",record)
   failures.append(record);ACTIVE=None
  if (row["specification"]["index"]+1)%10==0:print(json.dumps(dict(stage="new60-exact-full-entry",classified=row["specification"]["index"]+1,complete=len(observer["COMPLETE"]),failures=len(failures),different=sum(z["differences"]>0 for z in observer["COMPLETE"]))),flush=True)
 for path,row in list(m.watched.items()):need(len(read(Path(path),row["sha256"]))==row["bytes"],"complete original engine input unchanged")
 for path,raw in list(boundary.WATCH.items()):need(read(path,sha(raw))==raw,"complete boundary input unchanged")
 for path,raw in list(WATCH.items()):need(read(path,sha(raw))==raw,"all whole source/reference/model inputs unchanged")
 complete=observer["COMPLETE"];diff=observer["ALL_DIFFERENCES"];save(O/"all-differences.json",diff);save(O/"complete-inputs.json",{str(p):dict(bytes=len(raw),sha256=sha(raw))for p,raw in WATCH.items()})
 frames=[f for row in done for f in json.loads((O/row["case"]/"report.json").read_text())["frames"]]
 targeted=[f for f in frames if f["label"].endswith("-targeted")]
 report=dict(status="PASS_FULL_NEW60_REAL_HIA_MODEL_ONLY"if len(complete)==60 and not failures and not diff else"FAIL_COMPLETE_NEW60_REAL_HIA_MODEL",source_sha256=MATH_SOURCE_SHA,parent_sha256=MATH_PARENT_SHA,functions=1300,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False,cases=60,calls=160,completed_cases=len(complete),actual_recorded_calls=len(targeted),case_results=complete,failures=failures,different_cases=sum(z["differences"]>0 for z in complete),difference_count=len(diff),frames=len(frames),semantic_error_commits=sum(f["semantic_error_committed"]for f in frames),ordinary_error_rollbacks=sum(f["status"]!=0 and not f["semantic_error_committed"]for f in frames),targeted_status_counts=dict(collections.Counter(str(f["status"])for f in targeted)),all_twelve_reference_cap_fields_compared=True,held_old_gradient_object_and_storage_relations_compared=True,complete_reference_inputs_unchanged=True,source_and_observer_inverse=True,full_engine_and_Session_AST_inverse=True,only_Session_change_is_source_function_count=True,model_OS_rollback_not_native=True,native_executed=False,Torch_executed=False,compiler_executed=False,old250_rerun_by_this_script=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","source_sha256","cases","calls","completed_cases","actual_recorded_calls","different_cases","difference_count","frames","semantic_error_commits","ordinary_error_rollbacks","targeted_status_counts","seconds")}),flush=True)
 need(report["status"]=="PASS_FULL_NEW60_REAL_HIA_MODEL_ONLY","all complete original new60 predicates")
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL_NEW60_HIA_MODEL",traceback=traceback.format_exc(),native_executed=False))
  raise
