#!/usr/bin/env python3
"""Actual source/argv refusal controls; never execute a cold build, native image or Torch."""
import argparse,ast,copy,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
PINS={"run.py":"1d39c46ea6de531478875ca65461ffaec531c0ef91df51a93f899475b5c142d8",
 "prepare35.py":"f7c80dcf0bbfc890bc2c3de7dada4496dcc456080e596c285ac1ad87b07ae717",
 "replay_input4_case3.py":"a1d74f7a690baeb17b0425e1e4f17032def9551a57210eff6766faf05ae2affa",
 "controller-derivation.json":"fe0c7f0c1a204d90d47e0a872199c4fe5021c97bd113c88031c5b31f3a07eb8c",
 "case3-reader-derivation.json":"503875414b02ac2f2bce57991f62cb62baefa926a68742631cccd66383eba699",
 "execution-binding.unbound.json":"63631f8e268e1ea0ad575fc2c25828871f6e2070584f2b197922ea229eb85644"}
OLD_CONTROLLER=B/"continuation-inputs/run-final-view-saved1177-original76-and-mode-v1.py"
OLD_READER=B/"view-saved1177-original76-preparation-source-controls-v1/original-source-admission-and-explicit-mapping/explicit-gradfn-observers/replay_input_boundaries4.py"
SUPPORT=OLD_READER.with_name("replay_direct_view14.py")
REF=B/"original35-complete-1173-chain-v2/native-chain/original35/native/references/original76/input4"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),"regular single-link source")
 raw=path.read_bytes();z=path.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)and len(raw)==a.st_size,"stable full source")
 need(pin is None or sha(raw)==pin,"whole source digest "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(z.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,"one complete source identity")
 WATCH[str(path)]=row;return raw
def load(path,name,pin=None):
 raw=read(path,pin);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def inverse(raw,proof,parent):
 need(proof["derived_sha256"]==sha(raw)and proof["original_sha256"]==sha(parent),"entire derivation roles")
 text=raw.decode()
 for e in reversed(proof["edits"]):
  need(text.count(e["after"])==e["count"],"every complete recorded inverse anchor")
  text=text.replace(e["after"],e["before"],e["count"])
 need(text.encode()==parent,"entire original source byte inverse")
 return len(proof["edits"])
def funcs(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n)for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def refused(label,fn,rows):
 try:fn()
 except (ValueError,AssertionError,KeyError,TypeError,IndexError)as e:
  rows.append(dict(label=label,type=type(e).__name__,message=str(e)));return
 raise AssertionError("real production source predicate accepted "+label)
def main(output):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==R,"fixed pure controller process")
 need(not output.exists(),"fresh source-control output");output.mkdir(parents=True)
 rows=[];result={}
 try:
  source={n:read(HERE/n,p)for n,p in PINS.items()}
  for name,raw in source.items():
   if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True,optimize=0)
  run=load(HERE/"run.py","exact1247_execution_controller_source",PINS["run.py"])
  prepare=load(HERE/"prepare35.py","exact1247_execution_prepare_source",PINS["prepare35.py"])
  target=load(HERE/"replay_input4_case3.py","exact1247_extra_case3_source",PINS["replay_input4_case3.py"])
  old=read(OLD_CONTROLLER,"ab200615fb13350895158335cd740cefc4b860fbdcaf93b7fb30c8be0575bd77")
  parent=read(OLD_READER,"6c4e999aa197417c5622b5c7156f85f08d4e397e848fdffe19e6a73c565db9b6")
  result["whole_controller_inverse_edits"]=inverse(source["run.py"],json.loads(source["controller-derivation.json"]),old)
  result["whole_case3_reader_inverse_edits"]=inverse(source["replay_input4_case3.py"],json.loads(source["case3-reader-derivation.json"]),parent)
  tf,pf=funcs(source["replay_input4_case3.py"]),funcs(parent)
  need(tf["case_class"]==pf["case_class"]and tf["admit_reference"]==pf["admit_reference"],"entire original Case operations/comparisons and all-four reference admission unchanged")
  support=load(SUPPORT,"exact1247_exact_original_input4_support","d4dc0ed1bf219a0360cb9a5357c2fd841e5fdd6dd25373288757220130a123e5")
  reference=read(REF/"actual.json","f4abe6a750ecc791b3a7bc7aa507b4c77eb0a2fcccf45b0c6a828db0e01490d3")
  probe=read(REF/"probe.py","cf569335f48624c1edf2f97a649200f2e792ebcef5b6f1df6bac73293ce02efc")
  data=target.admit_reference(reference,probe,sha(reference),support)
  need(len(data["rows"])==4 and[x["index"]for x in data["rows"]]==[0,1,2,3],"all four original reference cases retained")
  node=next(n for n in ast.walk(ast.parse(source["replay_input4_case3.py"]))if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=="selected"for x in n.targets))
  selected=eval(compile(ast.Expression(node.value),"<actual-original-case3-selector>","eval"),{"data":data})
  need(len(selected)==1 and selected[0]["index"]==3 and selected[0]["name"]=="distinct_siblings_of_retained_intermediate_join","actual source selector uses the original complete case3")
  result["original_reference_cases_admitted"]=4;result["additional_case3_selected_indices"]=[3]
  result["original_case3_reference_events"]=len(selected[0]["events"])

  unbound=json.loads(source["execution-binding.unbound.json"])
  refused("unbound-unknown-cold-record",lambda:run.admit_execution_binding(unbound),rows)
  unopened=output/"must-not-start-native-or-create-controller-output"
  args=argparse.Namespace(output=unopened,execution_binding=HERE/"execution-binding.unbound.json",
   expected_execution_binding_sha256=sha(source["execution-binding.unbound.json"]))
  refused("actual-entry-unbound-fails-before-output",lambda:run.main(args),rows)
  need(not unopened.exists(),"unknown job fails before any execution/output")
  witness=copy.deepcopy(unbound)
  witness.update(cold_root=str(B/"source-control-only-not-an-actual-cold"),cold_job_id="a-b-c",
   cold_terminal_sha256="1"*64,chain_sha256="2"*64,pair_report_sha256="3"*64,native_sha256="4"*64,
   build_sha256=["5"*64,"6"*64],source_controls_sha256="7"*64,source_variants=1030,source_refusals=2060,
   tool_build=str(B/"source-control-only-tool-build"),tool_build_sha256="8"*64,stack_build=str(B/"source-control-only-stack-build"),
   preparation_source_job_id="a-b-d",preparation_source_report_sha256="a"*64,preparation_source_terminal_sha256="b"*64)
  need(run.admit_execution_binding(witness)is witness,"positive source-only identity schema control")
  changes=[("job-null","cold_job_id",None),("job-placeholder","cold_job_id","__EXACT1247_UNIQUE_COLD_JOB_REQUIRED__"),
   ("job-numeric","cold_job_id",7),("job-empty","cold_job_id",""),("wrong-source","source_sha256","0"*64),
   ("wrong-project","project_sha256","0"*64),("wrong-contract","source_contract_sha256","0"*64),
   ("wrong-functions","functions",1177),("bool-functions","functions",True),("wrong-units","units",23),
   ("bool-units","units",True),("null-population","source_variants",None),("zero-population","source_variants",0),
   ("bool-population","source_variants",True),("negative-population","source_variants",-1),
   ("null-refusals","source_refusals",None),("bool-refusals","source_refusals",True),("wrong-refusals","source_refusals",2059),
   ("duplicate-build","build_sha256",["5"*64,"5"*64]),("missing-second-build","build_sha256",["5"*64]),
   ("bool-build","build_sha256",[True,"6"*64]),("relative-cold","cold_root","relative-cold"),
   ("escape-cold","cold_root",str(B)+"/../other"),("outside-cold","cold_root","/tmp/unknown"),
   ("wrong-pool-python","oracle_python","/usr/bin/python3"),("wrong-pool-lock","oracle_lock",str(B/"other.lock"))]
  for key in("cold_terminal_sha256","chain_sha256","pair_report_sha256","native_sha256","source_controls_sha256","tool_build_sha256"):
   changes.append(("missing-actual-"+key,key,None));changes.append(("short-actual-"+key,key,"a"*63))
  for label,key,value in changes:
   bad=copy.deepcopy(witness);bad[key]=value;refused(label,lambda b=bad:run.admit_execution_binding(b),rows)
  bad=copy.deepcopy(witness);bad.pop("native_sha256");refused("missing-role",lambda:run.admit_execution_binding(bad),rows)
  bad=copy.deepcopy(witness);bad["fallback_native_sha256"]="9"*64;refused("extra-fallback-role",lambda:run.admit_execution_binding(bad),rows)
  context={k:witness[k]for k in("source_sha256","project_sha256","source_contract_sha256","source_verifier_project_sha256","source_verifier_contract_sha256","cold_job_id","cold_terminal_sha256","chain_sha256","native_sha256","build_sha256","source_variants","source_refusals")}
  context["admission_sha256"]="9"*64
  need(prepare.require_runtime_binding(context)is context,"source-only preparation schema positive")
  for key,value in(("cold_job_id",None),("source_variants",0),("source_refusals",True),("source_sha256","f"*64),("build_sha256",["1"*64]*2)):
   bad=copy.deepcopy(context);bad[key]=value;refused("prepare-"+key,lambda b=bad:prepare.require_runtime_binding(b),rows)
  run.JOB=witness["cold_job_id"];run.EXECUTION_BINDING=witness
  terminal=dict(job_id=run.JOB,state="succeeded",exit_code=0,output_complete=True,output_durable=True,
   terminal_publication_confirmed=True,timed_out=False,cancelled=False,log_synced={"stdout":True,"stderr":True},
   log_truncated={"stdout":False,"stderr":False},log_errors={"stdout":None,"stderr":None},
   log_bytes={"stdout":{"seen":100,"stored":100},"stderr":{"seen":0,"stored":0}})
  need(run.terminal_admission(terminal),"source-only terminal predicate positive")
  for key,value in(("job_id","wrong"),("state","running"),("exit_code",1),("output_complete",False),
   ("output_durable",False),("terminal_publication_confirmed",False),("timed_out",True),("cancelled",True)):
   bad=copy.deepcopy(terminal);bad[key]=value;refused("terminal-"+key,lambda b=bad:run.terminal_admission(b),rows)
  chain=dict(status="PASS_COMPLETE_SOURCE_READBACK_AND_TWO_COLD_BUILDS_ONLY",source_sha256=run.SOURCE,
   project_sha256=run.PROJECT,source_contract_sha256=run.CONTRACT,functions=1247,
   source_controls_sha256=witness["source_controls_sha256"],native_runtime_executed=False,Torch_executed=False,
   native_qualification_transferred=False,automatic_retry=False,native_sha256=witness["native_sha256"],
   pair_report_sha256=witness["pair_report_sha256"],build_sha256=witness["build_sha256"])
  need(run.chain_admission(chain),"source-only complete common-chain predicate positive")
  for key,value in(("source_controls_sha256","0"*64),("functions",1177),("native_runtime_executed",True),
   ("Torch_executed",True),("native_qualification_transferred",True),("automatic_retry",True)):
   bad=copy.deepcopy(chain);bad[key]=value;refused("chain-"+key,lambda b=bad:run.chain_admission(b),rows)
  bad=copy.deepcopy(chain);bad.pop("native_qualification_transferred");refused("chain-missing-no-transfer-role",lambda:run.chain_admission(bad),rows)
  result["synthetic_identity_witness_is_actual_execution_evidence"]=False

  derivations=[]
  for family,(directory,pin)in prepare.TEMPLATES.items():
   raw=read(directory/"template-contract.json",pin);contract=json.loads(raw)
   files={"template-contract.json":raw}
   for name,digest in contract["inputs"].items():files[name]=read(directory/name,digest)
   need({p.relative_to(directory).as_posix()for p in directory.rglob("*")if p.is_file()}==set(files),"complete original frozen source-template directory")
   rebound,proof=prepare.rebind_sources(family,files,"a-b-c",1030,2060)
   text=rebound["bind.py"].decode()
   for e in reversed(proof["edits"]):
    need(text.count(e["after"])==1,"cold metadata-only full inverse");text=text.replace(e["after"],e["before"],1)
   need(text.encode()==files["bind.py"],"complete original unbound binder byte equality")
   if family=="resources":
    proof_all=json.loads(rebound["bind.derivation.json"]);text=rebound["bind.py"].decode()
    for e in reversed(proof_all["edits"]):
     need(text.count(e["after"])==e["count"],"whole prior original binder inverse");text=text.replace(e["after"],e["before"],e["count"])
    need(text.encode()==files["binder-parent.py"],"whole original resource binder recovered")
   need(all(rebound[n]==files[n]for n in files if n not in proof["changed_files"]),"every unedited numerical/Owner/resource file entire bytes")
   derivations.append(proof)
   for label,job,var,ref in(("unknown",None,1030,2060),("placeholder",prepare.SENTINEL,1030,2060),
    ("bool-population","a-b-c",True,2),("wrong-refusals","a-b-c",1030,2059)):
    refused("template-"+family+"-"+label,lambda j=job,v=var,z=ref,f=family,s=files:prepare.rebind_sources(f,s,j,v,z),rows)
  result["entire_cold_only_template_derivations"]=derivations
  argv=[sys.executable,"-I","-S","-B",str(OLD_READER),"--binary","/source-only/binary",
   "--source","/source-only/source","--build-report","/source-only/build.json",
   "--protocol","/source-only/protocol.py","--observer","/source-only/observer.py",
   "--reference",str(REF/"actual.json"),"--probe",str(REF/"probe.py"),"--support-reader",str(SUPPORT),
   "--output",str(output/"never-launched-original"),"--expected-source-sha256",run.SOURCE,
   "--expected-native-sha256","4"*64,"--expected-observer-sha256","9"*64,
   "--expected-reference-sha256",sha(reference),"--expected-functions","1247","--expected-native-units",'25',"--prepare-only"]
  row=dict(name="input4",expected_cases=4,status="PREPARED_NOT_RUN",qualified=True,argv=argv)
  targeted_argv=run.targeted_argv(row,output/"never-launched-targeted")
  restored=list(targeted_argv);restored[4]=str(OLD_READER);restored=run.replace_option(restored,"--output",output/"never-launched-original");restored.append("--prepare-only")
  need(restored==argv,"case3 argv changes only reader/output/prepare-only flag")
  main_node=next(n for n in ast.parse(source["replay_input4_case3.py"]).body if isinstance(n,ast.FunctionDef)and n.name=="main")
  prefix=[]
  for n in main_node.body:
   if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="a"for t in n.targets):break
   prefix.append(n)
  g=dict(target.__dict__);exec(compile(ast.Module(body=prefix,type_ignores=[]),"<original-complete-argument-parser>","exec"),g)
  parsed=g["ap"].parse_args(targeted_argv[5:])
  need(parsed.expected_functions==1247 and parsed.expected_native_units==25 and not parsed.prepare_only,"all original reader CLI roles preserved")
  for label,key,value in(("wrong-name","name","view14"),("wrong-population","expected_cases",1),("not-prepared","status","PASS"),("unqualified","qualified",False)):
   bad=copy.deepcopy(row);bad[key]=value;refused("case3-argv-"+label,lambda b=bad:run.targeted_argv(b,output/"unopened"),rows)
  result_row=dict(index=3,name="distinct_siblings_of_retained_intermediate_join",status="PASS",error=None,mismatches=[])
  report=dict(status="PASS",source_sha256=run.SOURCE,native_sha256="4"*64,functions=1247,native_units=25,
   expected_cases=1,cases=1,passed_cases=1,failed_cases=0,reference_case_denominator=4,selected_case_indices=[3],
   additional_targeted_diagnostic_only=True,all_original_input4_qualified=False,all_original76_qualified=False,
   native_executed=True,all_inputs_unchanged=True,all_sessions_eof_exit_zero=True,rows=[result_row])
  need(run.targeted_admission(report,"4"*64),"source-only one-case predicate positive")
  for key,value in(("reference_case_denominator",1),("selected_case_indices",[0]),("expected_cases",4),
   ("cases",4),("passed_cases",0),("failed_cases",1),("all_original_input4_qualified",True),
   ("all_original76_qualified",True),("all_inputs_unchanged",False),("all_sessions_eof_exit_zero",False)):
   bad=copy.deepcopy(report);bad[key]=value;refused("case3-report-"+key,lambda b=bad:run.targeted_admission(b,"4"*64),rows)
  for key,value in(("index",0),("name","other"),("mismatches",[{"real":1}]),("error",{"type":"AssertionError"})):
   bad=copy.deepcopy(report);bad["rows"][0][key]=value;refused("case3-row-"+key,lambda b=bad:run.targeted_admission(b,"4"*64),rows)
  budgets={n.args[0].value:n.args[2].value for n in ast.walk(ast.parse(source["run.py"]))
   if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="stage"}
  need(budgets=={"original35-complete206-and-both-source-bindings":50400,"complete-original35-and-mandatory-F64":64800,
   "original-resource7-complete-Owner-readback":7200,"original76-complete-source-and-observer-preparation":7200,
   "original76-all-four-source-only-readers":30600,"original-input4-case3-priority-native":7200,
   "all-original76-native-cases":30600,"explicit-mode-native-protocol":7200,"explicit-mode-complete-pure-replay":7200},"declared one-image complete stage budgets")
  frozen_runner=read(T/"original35_activation1177_dtype_bound_v2/run_original35.py","3eef53ae631b8397edb293d9ff0fd36e602c88e092ac465bcf5b8eb4889bd470")
  result["entire_original35_runner_sha256"]=sha(frozen_runner)
  result["actual_controller_stage_budgets"]=budgets
  result["old_original35_child_budgets_unchanged"]=[1800,3600,9000,45000]
  original_functions=funcs(old);current_functions=funcs(source["run.py"])
  need(current_functions["terminal_admission"]==original_functions["terminal_admission"],"entire original authoritative terminal predicates")
  need(current_functions["original76_admission"]==original_functions["original76_admission"].replace('report["functions"]==1177','report["functions"]==1247').replace('report["native_units"]==24','report["native_units"]==25'),"entire original76 denominator/source/EOF predicates apart from actual count roles")
  # Additional source identities must not be confused with the cold identities.
  for label,key,value in(
   ("verifier-as-cold-project","project_sha256",run.VERIFIER_PROJECT),
   ("verifier-as-cold-contract","source_contract_sha256",run.VERIFIER_CONTRACT),
   ("cold-as-verifier-project","source_verifier_project_sha256",run.PROJECT),
   ("cold-as-verifier-contract","source_verifier_contract_sha256",run.CONTRACT),
   ("wrong-source-report","math_source_report_sha256","0"*64),
   ("unknown-preparation-job","preparation_source_job_id",None),
   ("unknown-preparation-report","preparation_source_report_sha256",None),
   ("unknown-preparation-terminal","preparation_source_terminal_sha256",None)):
   bad=copy.deepcopy(witness);bad[key]=value;refused("separate-actual-source-"+label,lambda b=bad:run.admit_execution_binding(b),rows)
  bad=copy.deepcopy(witness);bad["source_variants"]-=1;bad["source_refusals"]-=2
  refused("different-full-source-population-with-same-twofold-ratio",lambda b=bad:run.admit_execution_binding(b),rows)
  need("torch"not in sys.modules,"no Torch in source controls")
  for path,item in list(WATCH.items()):need(read(path,item["sha256"])==Path(path).read_bytes(),"all actual complete source inputs unchanged")
  result.update(status="PASS_EXACT1247_SINGLE_IMAGE_CONTROLLER_SOURCE_CONTROLS_ONLY",refusals=len(rows),rows=rows,
   entire_source_inputs=WATCH,all_inputs_unchanged=True,unknown_execution_binding_refused_before_output=True,
   every_original76_case_and_all35_denominator_preserved=True,all_original206_and_12570_preparation_steps_preserved=True,
   symbolic_only_binding_witness=True,actual_cold_admission_executed=False,native_executed=False,Torch_executed=False,
   extra_case3_is_additional_not_a_reduced_matrix=True,full_original35_qualified=False,full_original76_qualified=False)
  (output/"report.json").write_bytes(enc(result))
  print(json.dumps({k:v for k,v in result.items()if k not in("rows","entire_source_inputs","entire_cold_only_template_derivations")},sort_keys=True),flush=True)
 except BaseException:
  (output/"failure.json").write_bytes(enc(dict(status="FAIL_SOURCE_CONTROLS",traceback=traceback.format_exc(),rows=rows,source_inputs=WATCH,native_executed=False,Torch_executed=False)));raise
if __name__=="__main__":
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);main(p.parse_args().output)
