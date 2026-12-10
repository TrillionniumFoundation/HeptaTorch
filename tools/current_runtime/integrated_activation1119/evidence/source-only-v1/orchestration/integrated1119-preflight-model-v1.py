#!/usr/bin/env python3
"""Compose1119 and run the unchanged generic parser plus original PReLU/NanToNum HIA interpreters."""
import hashlib,importlib.util,json,pathlib,re,subprocess,sys,time,traceback,types
BASE=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=BASE/"HeptaTorch"
OWN=ROOT/"tools/current_runtime/integrated_activation1119";OUT=BASE/"integrated-activation1119/preflight-v1"
PARENT=BASE/"integrated-prelu1102-abi/source-only-v1/sealed/aggregate.hepta"
ABI=BASE/"integrated-prelu1102-abi";RECOVERED=BASE/"prelu-abi-model-inputs-v1"
PURE=BASE/"native-activation-oracle-v1/python-base/bin/python3.12"
PAYLOAD=BASE/"continuation-inputs/integrated1119-preflight-source-v1.json"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def save(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def replace(raw,a,b):
 need(a!=b and raw.count(a)==1,"one complete original model input binding");return raw.replace(a,b,1)
OUT.mkdir(parents=True,exist_ok=False);logs=OUT/"logs";logs.mkdir();processes=[]
def stage(name,argv,timeout=1800):
 start=time.monotonic();command=[str(x) for x in argv];out=logs/(name+".stdout");err=logs/(name+".stderr")
 print(json.dumps(dict(stage=name,status="RUNNING")),flush=True)
 with out.open("xb") as stdout,err.open("xb") as stderr:
  child=subprocess.run(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
 row=dict(name=name,argv=command,cwd=str(ROOT),exit_code=child.returncode,seconds=time.monotonic()-start,
  stdout_EOF=True,stderr_EOF=True,stdout_bytes=out.stat().st_size,stderr_bytes=err.stat().st_size,
  stdout_sha256=sha(out.read_bytes()),stderr_sha256=sha(err.read_bytes()),timeout_seconds=timeout,timed_out=False)
 processes.append(row);save(logs/(name+".process.json"),row);print(json.dumps(row,sort_keys=True),flush=True)
 need(child.returncode==0,"actual combined source preflight or original comparator failed")
try:
 abi_report=(ABI/"source-only-v1/report.json").read_bytes()
 need(sha(abi_report)=="e6d77b2455310104892989da1f637a05b1be49e23b4cd0abe1416f29c74951dd","entire completed ABI source gate")
 ar=json.loads(abi_report);need(ar["status"]=="PASS_COMPLETE1102_ABI_SOURCE_ONLY" and ar["local_corruptions"]==215 and ar["local_refusals"]==430 and ar["whole_actual_to_original800_source_chain_verified"],"all repaired parent source prerequisites")
 nan_report=(BASE/"nan-to-num-source-v4/report.json").read_bytes()
 need(sha(nan_report)=="973505a314390c8bdfcf4e92abdba99ad4da39e4238d2253aae3aeaab1b91784","whole completed NanToNum source gate")
 nr=json.loads(nan_report);need(nr["status"]=="PASS_NAN_TO_NUM1080_V4_FULL_SOURCE_SEAL_AND_CONTROLS_ONLY" and all(r["exit_code"]==0 for r in nr["records"]),"complete final nan source seal/control prerequisites")
 payload_raw=PAYLOAD.read_bytes();need(sha(payload_raw)=="24b2dd3d40f5e46ae6ff167a994d70e02f9c72aeae893aaf0f6180e28e225600","entire draft1119 source payload")
 OWN.mkdir(exist_ok=False)
 for name,text in json.loads(payload_raw)["files"].items():
  if name.endswith(".py"):compile(text,str(OWN/name),"exec",dont_inherit=True,optimize=0)
  with (OWN/name).open("xb") as f:f.write(text.encode())
 p=load(OWN/"project.py","actual1119_preflight_composition")
 p.verify_build_driver({OWN/name:(OWN/name).read_bytes() for name in json.loads(payload_raw)["files"]})
 parent=p.read(PARENT,p.PARENT);candidate=p.construct(parent)
 need(p.recover_parent(candidate)==parent,"whole corrected1102 inverse");p.generic_parse(candidate)
 source=OUT/"aggregate.hepta";source.write_bytes(candidate)
 interface=load(p.nan_component().HERE/"check_source_abi.py","actual1119_all42_static_interfaces")
 abi_scope=types.SimpleNamespace(ADDED=p.ADDED|p.prelu_component().ADDED,CHANGED=p.CHANGED|p.prelu_component().CHANGED,bodies=p.bodies)
 interfaces=interface.observe(abi_scope,candidate);need(len(interfaces["functions"])==42,"all42 current PReLU/NanToNum numerical and integration interfaces")
 save(OUT/"all42-static-interfaces.json",interfaces)
 print(json.dumps(dict(stage="complete-source-composition",status="PASS_SOURCE_ONLY",source_sha256=sha(candidate),functions=1119,static_functions=42)),flush=True)
 core=[PURE,"-I","-S","-B"]
 stage("original-parser-partition",[*core,OWN/"preflight.py","--source",source,"--expected-source-sha256",sha(candidate),"--output",OUT/"generic-preflight"],600)
 previous_model=ABI/"preflight-model-v1/model"
 binding_raw=(ABI/"preflight-model-v1/model-derivation.json").read_bytes()
 need(sha(binding_raw)=="17d59a29a9965e35416fda96f4b9e3cd6b2fae9e59bf744f8e182ce515c65c23","whole original PReLU model binding")
 binding=json.loads(binding_raw);bindings={r["path"]:r for r in binding["bindings"]}
 model=OUT/"prelu-model";model.mkdir();model_inputs={}
 for name,row in binding["original_files"].items():
  old=previous_model/name;raw=old.read_bytes();wanted=bindings[name]["derived_sha256"] if name in bindings else row["sha256"]
  need(sha(raw)==wanted and old.stat().st_nlink==1,"complete previous actual-model input")
  if name in bindings:
   change=bindings[name];original=replace(raw,change["after"].encode(),change["before"].encode())
   need(sha(original)==change["original_sha256"] and original==(RECOVERED/name).read_bytes(),"whole original comparator/interpreter recovered")
  target=model/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as f:f.write(raw)
  model_inputs[name]=dict(bytes=len(raw),sha256=sha(raw))
 checker=model/"prelu-native-draft/check_model.py";original=checker.read_bytes()
 before=repr(p.PARENT).encode();after=repr(sha(candidate)).encode()
 rebound=replace(original,before,after);need(replace(rebound,after,before)==original,"whole previous PReLU model file restored")
 checker.write_bytes(rebound)
 (model/"prelu-native-draft/aggregate.actual.hepta").write_bytes(candidate)
 (model/"prelu-native-draft/phase.hepta").write_bytes(p.bodies(candidate)["native_prelu_forward_phase"])
 runner_text=("import importlib.util,sys,pathlib\nROOT=pathlib.Path(__file__).resolve().parent/'prelu-native-draft'\n"
  +"def load(name):\n p=ROOT/(name+'.py');s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m\n"
  +"m=load('check_model')\n"+"m.arithmetic()\n"+"load('check_phase_grid').main()\n"+"load('check_backward').main()\n")
 need((previous_model/"run_models.py").read_bytes()==runner_text.encode(),"exact unchanged PReLU invocation wrapper")
 runner=model/"run_models.py";runner.write_text(runner_text)
 save(OUT/"prelu-model-derivation.json",dict(source_sha256=sha(candidate),previous_derivation_sha256=sha(binding_raw),
  original_files=model_inputs,original_checker_sha256=sha(original),derived_checker_sha256=sha(rebound),
  replacement=dict(before=before.decode(),after=after.decode()),complete_original_comparator_inverse=True,
  arithmetic_phase_backward_layout_predicates_unchanged=True,native_execution_performed=False))
 stage("original-PReLU-HIA-models",[*core,runner],1800)
 arithmetic=json.loads((model/"prelu-native-draft/word-phase-model-report.json").read_bytes())
 grid=json.loads((model/"prelu-native-draft/three-operand-phase-v2-report.json").read_bytes())
 backward=json.loads((model/"prelu-native-draft/backward-model-report.json").read_bytes())
 need(arithmetic["status"]=="PASS_HIA_WORD_AND_PHASE_INTERPRETATION_ONLY" and arithmetic["arithmetic_rows"]==1176 and arithmetic["word_comparisons"]==62916,"all original PReLU word comparisons")
 need(grid["status"]=="PASS_THREE_OPERAND_PHASE_MODEL" and grid["cases"]==360 and grid["comparisons"]==18960 and grid["mismatch_count"]==0,"all original PReLU phase comparisons")
 need(backward["status"]=="PASS_ACTUAL_HIA_BACKWARD_AND_LAYOUT_INTERPRETATION" and backward["cases"]==126 and not backward["failures"],"all original PReLU backward/layout comparisons")
 nan_original=BASE/"nan-to-num-normalization-draft-v3";nan_model=OUT/"nan-model";nan_model.mkdir()
 checker_original=(nan_original/"check_model.py").read_bytes()
 need(sha(checker_original)=="d17ec0e09a3fcbb3d746ee4747c1f6e9d343c82f900cdce5eee1a348c3761997","whole final NanToNum model comparator")
 interpreter=(nan_original/"phase_model.py").read_bytes()
 need(sha(interpreter)=="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9","whole unchanged actual HIA interpreter")
 edits=[("SOURCE_SHA="+repr(p.NAN_SOURCE),"SOURCE_SHA="+repr(sha(candidate))),("assert len(all_bodies)==1080","assert len(all_bodies)==1119")]
 checker_rebound=checker_original
 for before,after in edits:checker_rebound=replace(checker_rebound,before.encode(),after.encode())
 inverse=checker_rebound
 for before,after in reversed(edits):inverse=replace(inverse,after.encode(),before.encode())
 need(inverse==checker_original,"whole original NanToNum comparator inverse")
 (nan_model/"check_model.py").write_bytes(checker_rebound);(nan_model/"phase_model.py").write_bytes(interpreter);(nan_model/"aggregate.hepta").write_bytes(candidate)
 save(OUT/"nan-model-derivation.json",dict(source_sha256=sha(candidate),original_sha256=sha(checker_original),derived_sha256=sha(checker_rebound),
  replacements=[dict(before=a,after=b) for a,b in edits],complete_original_comparator_inverse=True,
  interpreter_sha256=sha(interpreter),all_original_numeric_layout_and_metadata_predicates_unchanged=True,
  native_execution_performed=False))
 reference=BASE/"nan-to-num-fixed-oracle-v1/report.json";refpin="0941d7da5e44bfedbabae614b9685b89a9390cba78a1f977e81f44ae5224f4eb"
 extra=BASE/"nan-to-num-source-model-recovered-v2/extra-reference-v1/report.json";extrapin="da818ea27ab2f70eb3f1eb776ce03721386406d23530766541f1d93adc5f0104"
 stage("original-NanToNum-384-and-585-model",[*core,nan_model/"check_model.py",reference,refpin,nan_model/"original-model-report.json"],1800)
 stage("original-NanToNum-6920-layout-model",[*core,nan_model/"check_model.py",extra,extrapin,nan_model/"extra-model-report.json"],1800)
 nan_reports=[]
 for name,pin,counts in (("original-model-report.json","a24c4923d882aaa8d33d86d6fffaa3a337f3bd486417fdfc69006eafaa604370",(384,20160,585,1755)),
   ("extra-model-report.json","58fa7980c559238ef9a1d03755be38937bb72157dd3302f13404fd4295221f85",(0,0,6920,20760))):
  old=(nan_original/name).read_bytes();need(sha(old)==pin,"whole successful original source-model record")
  expected=json.loads(old);actual=json.loads((nan_model/name).read_bytes())
  need(actual["status"]=="PASS_ACTUAL_HIA_SOURCE_MODEL_ONLY" and not actual["failures"] and actual["source_sha256"]==sha(candidate)
   and tuple(actual[k] for k in ("arithmetic_cases","arithmetic_word_comparisons","layout_cases","layout_comparisons"))==counts
   and actual["transcript_sha256"]==expected["transcript_sha256"]
   and actual["complete_source_body_sha256"]==expected["complete_source_body_sha256"]
   and actual["interpreter_run_sha256"]==expected["interpreter_run_sha256"],"all original NanToNum source bodies, comparisons and complete transcript preserved")
  nan_reports.append(dict(name=name,sha256=sha((nan_model/name).read_bytes()),comparisons=counts,transcript_sha256=actual["transcript_sha256"]))
 need(PARENT.read_bytes()==parent and source.read_bytes()==candidate and all((OWN/name).read_bytes()==text.encode() for name,text in json.loads(payload_raw)["files"].items()),"all candidate, parent and source driver inputs unchanged")
 result=dict(status="PASS_COMBINED1119_ORIGINAL_PARSER_PARTITION_AND_SOURCE_MODELS_ONLY",source_sha256=sha(candidate),functions=1119,
  parent_source_sha256=p.PARENT,nan_component_source_sha256=p.NAN_SOURCE,complete_corrected1102_byte_inverse=True,
  static_interfaces_sha256=sha((OUT/"all42-static-interfaces.json").read_bytes()),static_functions=42,
  generic_preflight_report_sha256=sha((OUT/"generic-preflight/report.json").read_bytes()),
  prelu_model_derivation_sha256=sha((OUT/"prelu-model-derivation.json").read_bytes()),
  nan_model_derivation_sha256=sha((OUT/"nan-model-derivation.json").read_bytes()),
  prelu_arithmetic_rows=1176,prelu_word_comparisons=62916,prelu_phase_cases=360,prelu_phase_word_comparisons=18960,
  prelu_backward_cases=126,prelu_backward_words=backward["gradient_word_comparisons"],prelu_backward_layouts=126,
  nan_model_reports=nan_reports,processes=processes,compiler_executed=False,native_execution_performed=False,
  numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(OUT/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),processes=processes));raise
