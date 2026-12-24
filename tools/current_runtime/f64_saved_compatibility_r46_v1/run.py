#!/usr/bin/env python3
"""Run the original Saved204 and messages42 populations on the exact public source6 image."""
import argparse,hashlib,json,pathlib,sys,types
ap=argparse.ArgumentParser(allow_abbrev=False)
for n in("source6-package","partial-package","source","native","torch-python","torch-source","output","source-inputs-sha256"):ap.add_argument("--"+n,required=True)
a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
P=pathlib.Path(__file__).absolute().parent;ib=(P/"SOURCE_INPUTS.json").read_bytes();assert hashlib.sha256(ib).hexdigest()==a.source_inputs_sha256
I=json.loads(ib)
for n,e in I["files"].items():
 p=pathlib.PurePosixPath(n);assert not p.is_absolute()and".."not in p.parts;b=(P/n).read_bytes();assert len(b)==e["bytes"]and hashlib.sha256(b).hexdigest()==e["sha256"],n
m=types.ModuleType("common");m.__file__=str(P/"common.py");sys.modules["common"]=m;exec(compile((P/"common.py").read_bytes(),m.__file__,"exec"),m.__dict__)
from common import *
import concurrent.futures,subprocess,time,traceback
dependency(P,"SOURCE_INPUTS.json",a.source_inputs_sha256,False)
C=json.loads(read(P/"CONTRACT.json"));L=json.loads(read(P/"SOURCE_LINEAGE.json"));B=objects(P,L)
source=pathlib.Path(a.source).absolute();native=pathlib.Path(a.native).absolute();S6=pathlib.Path(a.source6_package).absolute();H=pathlib.Path(a.partial_package).absolute();O=pathlib.Path(a.output).absolute()
assert not O.exists()and all(O!=p and O not in p.parents and p not in O.parents for p in(P,source,native.parent,S6,H));O.mkdir(parents=True,mode=0o700)
put(O/"PUBLIC_REQUEST.json",enc(vars(a)));report=dict(status="RUNNING",full_pytorch_rewrite_complete=False,source33_or_original35_qualification=False,saved24_all24_qualification=False)
try:
 raw=read(P/"admission.py");m=types.ModuleType("saved_public_admission");m.__file__=str(P/"admission.py");exec(compile(raw,m.__file__,"exec"),m.__dict__)
 A=m.qualify(P,source,S6,native,O/"admission",C,L,B);old=historical_inputs(H,C);assert len(old)==227
 client=O/"original57-client14"
 for n,e in C["old57_client14"].items():put(client/n,old["old57/"+n]);read(client/n,e)
 tree(client,C["old57_client14"],14)
 original={n.removeprefix("payload/"):b for n,b in old.items()if n.startswith("payload/")}
 assert {n:pin(b)for n,b in original.items()}==C["saved_payload208"]and len(original)==208
 T=json.loads(read(P/"PAYLOAD_TRANSFORM.json"));changed=dict(original);derivations=[]
 ex=json.loads(original["expected.json"]);previous=copy.deepcopy(ex)
 assert ex["phase_order"]==["extra26","f64_derived22","original52","f32_original22","extended14","saved16","positive16"]
 assert [(n,ex["phases"][n]["cases"])for n in ex["phase_order"]]==[("extra26",26),("f64_derived22",22),("original52",52),("f32_original22",22),("extended14",14),("saved16",16),("positive16",16)]
 ex["image"]=C["image"];changed["expected.json"]=enc(ex);changed["run_controls.py"]=derive(original["run_controls.py"],T["runner_edits"]);compile(changed["run_controls.py"],"run_controls.py","exec")
 clientpins={pathlib.PurePosixPath(n).name:e for n,e in C["old57_client14"].items()};assert len(clientpins)==14
 for phase in ex["phase_order"]:
  pre="phases/"+phase+"/";ctl=derive(original[pre+"controller.py"],T["child_edits"]);compile(ctl,pre+"controller.py","exec")
  q0=json.loads(original[pre+"template.json"]);assert q0["controller"].encode()==original[pre+"controller.py"]and q0["program"].encode()==original[pre+"probe.py"]
  q1=copy.deepcopy(q0);q1.update(controller=ctl.decode(),client_pins=clientpins,image_pin=C["image"]);reverse=copy.deepcopy(q1)
  for k in("controller","client_pins","image_pin"):reverse[k]=q0[k]
  assert enc(reverse)==original[pre+"template.json"]
  changed[pre+"controller.py"]=ctl;changed[pre+"template.json"]=enc(q1);derivations.append(dict(phase=phase,before=pin(original[pre+"controller.py"]),after=pin(ctl),whole_controller_inverse=True,template_before=pin(original[pre+"template.json"]),template_after=pin(enc(q1)),template_keys=["controller","client_pins","image_pin"],cases_program_reference_and_all_predicates_unchanged=True))
 proto0=json.loads(original["protocol36/REQUEST.json"]);proto=copy.deepcopy(proto0);proto["image_sha256"]=C["image"]["sha256"];changed["protocol36/REQUEST.json"]=enc(proto)
 restore=copy.deepcopy(proto);restore["image_sha256"]=proto0["image_sha256"];assert enc(restore)==original["protocol36/REQUEST.json"]
 allowed={"run_controls.py","expected.json","protocol36/REQUEST.json"}|{f"phases/{n}/{leaf}"for n in ex["phase_order"]for leaf in("controller.py","template.json")}
 assert {n for n in original if original[n]!=changed[n]}==allowed
 for n,b in original.items():put(O/"saved-controls"/"original"/n,b)
 for n,b in changed.items():put(O/"saved-controls"/"derived"/n,b)
 sd=put(O/"saved-controls"/"DERIVATION.json",enc(dict(before=C["saved_payload208"],after={n:pin(b)for n,b in changed.items()},changed=sorted(allowed),edits=T,phases=derivations,whole_payload_inverse=True,all168_cases_references_error_text_owner_and_fresh_replay_predicates_unchanged=True,protocol36_byte_identical=True,original_client57_separate=True)))
 mr={n.removeprefix("messages/"):b for n,b in old.items()if n.startswith("messages/")};mi=json.loads(mr["INPUTS.json"]);assert mi["files"]=={n:pin(b)for n,b in mr.items()if n!="INPUTS.json"}
 plan0=json.loads(mr["PLAN.json"]);expected0=json.loads(mr["EXPECTED.json"]);plan=copy.deepcopy(plan0);expected=copy.deepcopy(expected0);assert plan["native"]==expected["native"]and len(plan["cases"])==42 and [x["id"]for x in plan["cases"]]==C["message_case_ids"]
 plan["native"]=C["image"];expected["native"]=C["image"];expected["client14"]=C["source6_client14"];mn=dict(mr);mn["PLAN.json"]=enc(plan);mn["EXPECTED.json"]=enc(expected);mi["files"]={n:pin(b)for n,b in mn.items()if n!="INPUTS.json"};mn["INPUTS.json"]=enc(mi)
 ri=copy.deepcopy(plan);re=copy.deepcopy(expected);ri["native"]=plan0["native"];re["native"]=expected0["native"];re["client14"]=expected0["client14"];assert enc(ri)==mr["PLAN.json"]and enc(re)==mr["EXPECTED.json"]and mn["run.py"]==mr["run.py"]and mn["worker.py"]==mr["worker.py"]
 for n,b in mr.items():put(O/"message-controls"/"original"/n,b)
 for n,b in mn.items():put(O/"message-controls"/"derived"/n,b)
 md=put(O/"message-controls"/"DERIVATION.json",enc(dict(before={n:pin(b)for n,b in mr.items()},after={n:pin(b)for n,b in mn.items()},whole_control_inverse=True,only_changes=["PLAN.native","EXPECTED.native","EXPECTED.client14","INPUTS.files"],original_worker_and_comparison_byte_identical=True,complete42_case_population_unchanged=True)))
 read(pathlib.Path(a.torch_python).resolve());read(pathlib.Path(a.torch_source),C["torch_source"])
 def run_group(name):
  D=O/"groups"/name;D.mkdir(parents=True)
  if name=="saved204":
   rq=dict(payload=str(O/"saved-controls/derived"),cold=str(native.parent),output=str(D/"actual"),source_report=A["source"],cold_report=A["cold"],candidate=A["candidate"],client=str(client),image=str(native))
   raw=enc(rq);put(D/"REQUEST.json",raw);argv=["/usr/bin/python3","-I","-S","-B",str(O/"saved-controls/derived/run_controls.py")];opts=dict(input=raw,timeout=2400)
  else:
   argv=["/usr/bin/python3","-I","-B","-S",str(O/"message-controls/derived/run.py"),"--native",str(native),"--client14",A["client14"],"--torch-python",a.torch_python,"--torch-source",a.torch_source,"--inputs-sha256",pin(mn["INPUTS.json"])["sha256"],"--output",str(D/"actual")];opts=dict(timeout=320,env={"PATH":""})
  start=time.monotonic();p=subprocess.run(argv,capture_output=True,**opts);proc=dict(argv=argv,exit_code=p.returncode,seconds=time.monotonic()-start,stdout=put(D/"stdout.bin",p.stdout),stderr=put(D/"stderr.bin",p.stderr),stdout_EOF=True,stderr_EOF=True);put(D/"PROCESS.json",enc(proc))
  f=D/"actual/REPORT.json";actual=json.loads(read(f));result=dict(process=proc,actual=dict(path=str(f),**pin(read(f))),report=actual)
  put(D/"RESULT.json",enc(result));return name,result
 with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:groups=dict(pool.map(run_group,("saved204","messages42")))
 s=groups["saved204"];r=s["report"];assert s["process"]["exit_code"]==0 and r["status"]=="PASS_ALL204_SAVED_COPY_CONTROLS"and r["passed"]==204 and r["torch_cases"]==168 and r["protocol_controls"]==36 and r["protocol"]["passed"]==36 and r["failed57_raw_and_base_pointer_rollback"]==24 and r["saved_error_text_parity"]and r["all168_lifetime_and_wire_owner_replay"]and r["all_inputs_full_bytes_and_nine_fields_stable"]
 assert [(x["name"],x["cases"])for x in r["phases"]]==[("extra26",26),("f64_derived22",22),("original52",52),("f32_original22",22),("extended14",14),("saved16",16),("positive16",16)]
 for x in r["phases"]:assert x["passed"]==x["cases"]and x["exit_code"]==0 and x["failed"]==[]and x["all_lifetime_and_full_wire_owner_replay"]
 m=groups["messages42"];t=m["report"];assert m["process"]["exit_code"]==0 and not m["process"]["stderr"]["bytes"]and t["status"]=="PASS_ACTUAL_NATIVE_TORCH_POPULATION"and t["cases"]==t["passed"]==t["native_executed_cases"]==t["torch_executed_cases"]==t["fresh_native_wire_replays"]==42 and t["owner_audits"]==168 and t["numerical_fields"]==5460 and t["errors"]==[]and t["all_bound_bytes_and9_unchanged"]and t["all_public_handles_revoked"]
 stable();report.update(status="PASS_PUBLIC_SOURCE6_ORIGINAL_SAVED204_AND_MESSAGES42",native=A["native"],source=A["source"],source_admission=dict(path=str(O/"admission/REPORT.json"),**pin(read(O/"admission/REPORT.json"))),saved204=dict(passed=204,torch_reference_cases=168,protocol_controls=36,failed57_raw_and_base_pointer_rollback=24,all168_lifetime_owner_full_fresh_replay=True,actual=s["actual"],process=s["process"],binding=sd,original_client57=str(client)),messages42=dict(passed=42,native_executed=42,actual_Torch_executed=42,owner_audits=168,fresh_replays=42,numerical_fields=5460,maximum_absolute_difference=t["maximum_absolute_difference"],actual=m["actual"],process=m["process"],binding=md,source6_client14=A["client14"]),all_original_comparison_and_error_text_predicates_unchanged=True,all_original_227_inputs_restored_from_existing_partial_package=True,all_source_cold_input_bytes_and9_stable=True,no_new_cold_build=True,no_toolchain_or_cold_products_copied_into_extension=True,stopped_geometry_or_VM_task_resumed=False,old_saved24_18of24_failures_preserved=True,no722_or35_qualification_transfer=True)
except BaseException as e:report.update(status="FAIL_PUBLIC_COMPATIBILITY_PRESERVED",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
put(O/"ALL_INPUTS.json",enc(watch));rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,saved204=report.get("saved204",{}).get("passed"),messages42=report.get("messages42",{}).get("passed"),error=report.get("error")),sort_keys=True),flush=True);raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
