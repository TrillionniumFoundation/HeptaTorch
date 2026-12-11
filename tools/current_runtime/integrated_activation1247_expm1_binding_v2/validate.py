#!/usr/bin/env python3
"""Source-only requalification of the three unchanged Expm gates through the explicit1247 bridge."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, signal, stat, subprocess, sys, time, traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
TOOLS=ROOT/"tools/current_runtime"
B=ROOT.parent
PURE=B/"native-activation-oracle-v1/python-base/bin/python3.12"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
PROJECT="7eef8e432ae04f0907de12a750afe4f16e1859f3f32757ec3007de9d89a6536a"
BRIDGE="softmax_exact1247_source_protocol_bridge_v2"
BRIDGE_CONTROLS="859098c07fdbad80608b4b3a22e230ffcb310c40afcf2ef000cb2da27723ecf6"
PREPARER="d40cad8c7aba59a222397b4f86e3cde791d774786473a2e0da450d4d9d2b1652"
INSTALL=B/"exact1247-expm-identity-preparation-v2/installation"
GATE_DIRECTORIES={
 "main":"integrated_activation1247_expm1_qualification_v2",
 "target":"integrated_activation1247_expm1_batch4080_v2",
 "resources":"integrated_activation1247_expm1_resources_v2"}
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);s=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"complete regular single-link input")
 raw=path.read_bytes();z=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mode,x.st_mtime_ns,x.st_ctime_ns)
 need(key(s)==key(z) and (pin is None or sha(raw)==pin),"stable complete source")
 return raw
def load(path,pin,name):
 raw=read(path,pin);sp=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(sp);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(path,value):
 with path.open("xb") as stream:stream.write(enc(value))
 need(read(path)==enc(value),"whole report readback")
def main(args):
 need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
      and __debug__ and not sys.flags.optimize and "torch" not in sys.modules,"pure isolated source controller")
 CONTRACT=args.expected_candidate_contract_sha256
 INSTALL_REPORT=args.expected_installation_report_sha256
 DERIVATION=args.expected_whole_identity_derivation_sha256
 GATES={role:(directory,getattr(args,"expected_"+role+"_contract_sha256")) for role,directory in GATE_DIRECTORIES.items()}
 for pin in (CONTRACT,INSTALL_REPORT,DERIVATION)+tuple(row[1] for row in GATES.values()):
  need(type(pin) is str and len(pin)==64 and all(c in "0123456789abcdef" for c in pin),"explicit complete external installation identity")
 out=args.output;out.mkdir(parents=True,exist_ok=False);(out/"logs").mkdir();(out/"source-inputs").mkdir()
 processes=[];sources={};stage="complete-source-identity"
 def bind(path,pin=None):
  path=Path(path).resolve(strict=True);raw=read(path,pin);digest=sha(raw);rel="source-inputs/"+digest+".bin"
  row=dict(bytes=len(raw),sha256=digest,snapshot=rel,mode=stat.S_IMODE(path.lstat().st_mode))
  need(str(path) not in sources or sources[str(path)]==row,"one complete immutable captured source")
  dest=out/rel
  if dest.exists():need(read(dest)==raw,"whole duplicate source capture")
  else:
   with dest.open("xb") as stream:stream.write(raw)
   dest.chmod(0o400)
  sources[str(path)]=row;return raw
 def execute(label,path,argv,timeout,pin):
  nonlocal stage
  stage=label;bind(path,pin);started=time.monotonic();timed=False
  command=[str(PURE),"-I","-S","-B",str(path)]+[str(x) for x in argv]
  stdout=out/"logs"/(label+".stdout");stderr=out/"logs"/(label+".stderr")
  print(json.dumps(dict(event="start",stage=label,timeout_seconds=timeout)),flush=True)
  with stdout.open("xb") as so,stderr.open("xb") as se:
   p=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=so,stderr=se,start_new_session=True)
   try:code=p.wait(timeout=timeout)
   except subprocess.TimeoutExpired:
    timed=True
    try:os.killpg(p.pid,signal.SIGTERM)
    except ProcessLookupError:pass
    try:code=p.wait(timeout=10)
    except subprocess.TimeoutExpired:
     try:os.killpg(p.pid,signal.SIGKILL)
     except ProcessLookupError:pass
     code=p.wait()
  row=dict(stage=label,argv=command,exit_code=code,timed_out=timed,timeout_seconds=timeout,seconds=time.monotonic()-started,
   stdout_bytes=stdout.stat().st_size,stderr_bytes=stderr.stat().st_size,stdout_sha256=sha(read(stdout)),
   stderr_sha256=sha(read(stderr)),stdout_EOF=True,stderr_EOF=True)
  processes.append(row);dump(out/"logs"/(label+".process.json"),row)
  print(json.dumps(row,sort_keys=True),flush=True)
  need(code==0 and not timed,"original source control stage failed: "+label)
 try:
  bind(Path(__file__).resolve());prep=load(HERE/"prepare.py",PREPARER,"expm_common_whole_preparer")
  bind(HERE/"prepare.py",PREPARER);basis=prep.load_basis();bind(HERE/"basis.json",prep.BASIS_SHA256)
  for framework_path,framework_raw in prep.framework_inputs().items():
   need(bind(framework_path,sha(framework_raw))==framework_raw,"all complete recovery and ancestral framework sources")
  originals=prep.original_files(basis);declared=prep.candidate_identity(argparse.Namespace(
   candidate_project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,source=args.source))
  payload,proofs=prep.build_payload(basis,originals,PROJECT,CONTRACT)
  installation=json.loads(bind(INSTALL/"report.json",INSTALL_REPORT))
  proof=json.loads(bind(INSTALL/"whole-file-identity-derivation.json",DERIVATION))
  need(proof["complete_original_files"]==proofs and proof["candidate"]==declared
       and installation["contracts"]=={k:sha(v["source-contract.json"]) for k,v in payload.items()},
       "whole installation inverse and all actual candidate identities recomputed")
  for role,files in payload.items():
   directory,pin=GATES[role];target=TOOLS/directory
   need(sha(files["source-contract.json"])==pin,"entire declared execution contract")
   for name,raw in files.items():
    need(bind(target/name,sha(raw))==raw,"every derived production byte")
    original=TOOLS/basis["groups"][role]["original_directory"]/name
    need(bind(original,sha(originals[role][name]))==originals[role][name],"every original production byte")
  resource=TOOLS/GATES["resources"][0];target=TOOLS/GATES["target"][0];main=TOOLS/GATES["main"][0]
  rc=json.loads(payload["resources"]["source-contract.json"]);tc=json.loads(payload["target"]["source-contract.json"])
  execute("original-resource99",resource/"source_controls.py",
   ["--expected-source-contract-sha256",GATES["resources"][1],"--output",out/"resource99"],1800,rc["local_inputs"]["source_controls.py"])
  rr=json.loads(bind(out/"resource99/report.json"))
  need(rr["negative_controls_count"]==99 and rr["three_resource_files_and_four_framework_files_whole_inverse"]
       and rr["original_comparisons_loops_and_recovery_unchanged"] and rr["four_fixed_C_F_references_verified"]
       and not rr["native_executed"] and not rr["Torch_executed"],"all original99 resource source predicates")
  execute("original-target38",target/"source_controls.py",["--output",out/"target38"],5400,
          tc["local_inputs"]["source_controls.py"])
  tr=json.loads(bind(out/"target38/report.json"))
  need(tr["source_controls"]==38 and tr["complete_reader_inverse"]
       and tr["complete_original_per_case_call_AST_equal"]
       and not tr["native_executed"] and not tr["Torch_executed"],"all original38 target source predicates")
  stage="whole-exact1247-to-original800-source-inverse"
  print(json.dumps(dict(event="start",stage=stage)),flush=True)
  c=json.loads(payload["main"]["source-contract.json"])
  bridge=load(main/"project.py",c["local_inputs"]["project.py"],"expm_common_original_bridge")
  result=bridge.verify_source(read(args.source,SOURCE),bind=bind)
  protocol=load(main/"source_protocol.py",c["local_inputs"]["source_protocol.py"],"expm_common_original_tuple")
  need(payload["main"]["source_protocol.py"]==originals["main"]["source_protocol.py"]
       and payload["main"]["project.py"]==originals["main"]["project.py"],
       "entire original main source producer, validator and eleven refusal predicates retained")
  candidate=load(TOOLS/BRIDGE/"project.py",PROJECT,"expm_exact1247_explicit_candidate_bridge")
  bind(TOOLS/BRIDGE/"project.py",PROJECT)
  adapter=load(TOOLS/BRIDGE/"adapter_controls.py",BRIDGE_CONTROLS,"expm_exact1247_explicit_candidate_controls")
  bind(TOOLS/BRIDGE/"adapter_controls.py",BRIDGE_CONTROLS)
  raw_math_proof=candidate.original_proof(result[1])
  need(candidate.adapt((result[0],raw_math_proof))==result,
       "only two explicit false aliases removed; whole actual math proof and canonical tuple recovered")
  adapter_controls=adapter.check(candidate,result[0],result[1])
  need(adapter_controls["proof_refusals"]==26 and adapter_controls["contract_refusals"]==14
       and len(adapter_controls["refusals"])==40 and adapter_controls["whole_original_proof_inverse"]
       and adapter_controls["all_original_fields_preserved"],
       "all forty explicit bridge proof and fixed-contract refusals")
  dump(out/"actual-math-source-proof.json",raw_math_proof)
  dump(out/"proof-adapter-controls.json",adapter_controls)
  controls=protocol.refusal_controls(result,SOURCE,1247)
  need(len(controls["refusals"])==11 and controls["complete_original_tuple_preserved"],
       "all original canonical800 tuple and mutation predicates")
  dump(out/"source-proof.json",result[1]);dump(out/"tuple-controls.json",controls)
  for path,row in sources.items():
   need(len(read(Path(path),row["sha256"]))==row["bytes"]
        and stat.S_IMODE(Path(path).lstat().st_mode)==row["mode"],"all complete source inputs unchanged")
  dump(out/"source-inputs.json",sources)
  report=dict(status="PASS_EXACT1247_EXPM_THREE_WHOLE_IDENTITY_GATES_SOURCE_ONLY",
   source_sha256=SOURCE,project_sha256=PROJECT,candidate_contract_sha256=CONTRACT,functions=1247,
   contracts=installation["contracts"],whole_identity_derivation_sha256=DERIVATION,
   resource_controls=99,target_controls=38,source_tuple_controls=11,source_proof_adapter_controls=40,
   whole_actual_to_original800_source_chain_verified=result[1]["whole_actual_to_original800_source_chain_verified"],
   source_proof_sha256=sha(read(out/"source-proof.json")),source_inputs_sha256=sha(read(out/"source-inputs.json")),
   complete_source_files=len(sources),processes=processes,
   native_executed=False,Torch_executed=False,cold_started=False,numerical_qualification_transferred=False)
  dump(out/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  dump(out/"failure.json",dict(status="FAIL_SOURCE_BINDING_ONLY",stage=stage,processes=processes,traceback=traceback.format_exc(),
       native_executed=False,Torch_executed=False,cold_started=False))
  raise
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__)
 for name in ("candidate-contract","installation-report","whole-identity-derivation","main-contract","target-contract","resources-contract"):
  ap.add_argument("--expected-"+name+"-sha256",required=True)
 ap.add_argument("--source",type=lambda s:Path(s).resolve(),required=True)
 ap.add_argument("--output",type=lambda s:Path(s).resolve(),required=True)
 main(ap.parse_args())
