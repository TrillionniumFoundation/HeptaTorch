#!/usr/bin/env python3
"""Build and execute the bounded SGD/lowrank scope from committed source and frozen Torch inputs."""
import argparse,base64,copy,importlib.util,json,sys,time,zlib
from pathlib import Path
HERE=Path(__file__).absolute().parent
sp=importlib.util.spec_from_file_location("sgd_source_entry",HERE/"build.py");B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--repository",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--inputs-sha256");p.add_argument("--native-python",type=Path)
a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
R=B.clean(a.repository.absolute());O=B.clean(a.output.absolute());python=B.clean((a.native_python or Path(sys.executable)).absolute());assert not O.exists()and R.is_dir();B.read(python)
entry_raw=B.read(HERE/"INPUTS.json",a.inputs_sha256);entry=B.parse(entry_raw);assert entry["schema"]=="heptatorch.sgd-lowrank-owned.source-entry-inputs.r43.v1"and B.membership(HERE)==sorted(["INPUTS.json"]+list(entry["files"]))
for name,row in entry["files"].items():B.read(B.relative(HERE,name),row)
contract=B.parse(B.read(HERE/"SOURCE_INPUTS.json",B.SOURCE_INPUTS_SHA256));refs=B.parse(B.read(HERE/"TEST_REFERENCES.json"));tests=B.parse(B.read(HERE/"TEST_CONTROL.json"));O.mkdir(parents=True,mode=0o700)
def save(path,value):return B.write(path,B.encode(value))
def row(path):raw=B.read(path);return dict(path=str(path),**B.pin(raw))
def restore_ref(name,path):
 item=refs[name];encoded=B.read(HERE/item["encoded"]["path"],item["encoded"]);assert encoded.endswith(b"\n")and b"\n"not in encoded[:-1]
 rawz=base64.b64decode(encoded[:-1],validate=True);assert B.pin(rawz)==item["compressed"];z=zlib.decompressobj();raw=z.decompress(rawz)+z.flush();assert z.eof and not z.unused_data and not z.unconsumed_tail and B.pin(raw)==item["raw"]
 return B.write(path,raw)
def copy_file(src,dest):return B.write(dest,B.read(src))
def run(name,script,request,timeout=1800):
 save(O/"requests"/(name+".json"),request);return B.run(O,name,[python,"-I","-S","-B",script],timeout,B.encode(request))
save(O/"INVOCATION.json",dict(argv=sys.argv,entry_inputs=B.pin(entry_raw),native_python=str(python),all_semantic_workers_and_original_comparisons_unchanged=True,automatic_retry=False))
report=dict(schema="heptatorch.sgd-lowrank-owned.public-qualification.r43.v1",status="RUNNING",full_pytorch_rewrite_complete=False,full35_qualified=False,default_promoted=False);started=time.monotonic()
try:
 B.run(O,"source-cold43",[python,"-I","-S","-B",HERE/"build.py","--repository",R,"--output",O/"build","--inputs-sha256",B.pin(entry_raw)["sha256"]],1800)
 build=B.parse(B.read(O/"build/REPORT.json"));art=B.parse(B.read(O/"build/ARTIFACTS.json"));assert build["status"]=="PASS_SOURCE60_AUTOMATIC_TOOLS_COLD43"and art["status"]=="PASS_EXACT_COLD43"and art["client_modules"]==14
 binary=Path(art["binary"]);image=art["binary_identity"];client=Path(art["client"]);B.read(binary,image)
 B.run(O,"whole60-inverse",[python,"-I","-S","-B",HERE/"inverse.py","--source",art["source"],"--output",O/"inverse"],300)
 inverse=B.parse(B.read(O/"inverse/REPORT.json"));assert inverse["status"]=="PASS_ALL60_REVERSE_AND_FORWARD_BYTES_AND_MODES"
 cold=B.parse(B.read(Path(art["cold_report"]["path"]),art["cold_report"]));assert cold["status"]=="PASS_ONE_COLD_BUILD"and cold["native_compiler_and_linker_processes"]==43 and cold["actual_elf_external_calls"]==32449
 cold_binding=save(O/"bindings/cold.json",dict(status="PASS_SGD_FRESH43_NATIVE_BUILD",products=cold["products"],functions=3974,units=42,external_calls=32449,cold_report=art["cold_report"],public_source_build=row(O/"build/REPORT.json"),binding_only=True))
 # Stage original controls where their original repository-relative imports resolve to the final fourteen modules.
 C=O/"controls-input";C.mkdir();control_source=HERE/"tests/controls"
 for rel in B.membership(control_source):
  if rel not in("root52-basis/request.json","native-controls-controller.py"):copy_file(control_source/rel,C/rel)
 staged_client=C/"repository/bindings/python"
 for rel,expected in contract["client14"]["members"].items():B.write(staged_client/rel,B.read(client/rel,expected))
 assert B.membership(staged_client)==sorted(contract["client14"]["members"])
 root52_ref=restore_ref("root52",C/"root52-basis/actual-torch52.json");restore_ref("sgd82",C/"repository/tests/python_sgd_f64_v1/reference.json")
 old_request=B.parse(B.read(control_source/"root52-basis/request.json"));bound=copy.deepcopy(old_request)
 old_merge=next(name for name in bound["pins"]if name.endswith("/MERGE.json"));new_merge=C/"root52-basis/MERGE.json";assert B.pin(B.read(new_merge))==bound["pins"][old_merge]
 bound["pins"][str(new_merge)]=bound["pins"].pop(old_merge);bound["native_python"]=str(python);bound["torch_python"]=str(python)
 save(C/"root52-basis/request.json",bound)
 original_package=B.parse(B.read(HERE/"basis/controls-package-original.json"));package=copy.deepcopy(original_package);package.update(repository=str(C/"repository"),client=str(staged_client),protocol=row(C/"repository/tests/sgd_scalar64_protocol/test_protocol.py"),root52_reference=root52_ref)
 package_pin=save(C/"REPORT.json",package)
 save(O/"bindings/original-controls.json",dict(original_request=old_request,bound_request=bound,only_path_and_interpreter_bindings_changed=True,original_package=original_package,bound_package=package,semantic_input_bytes_unchanged=True,final14_members=contract["client14"]["members"]))
 controller=HERE/"tests/controls/native-controls-controller.py";native_request=dict(controller=B.read(controller).decode(),output=str(O/"native-controls"),cold_report=cold_binding,package=package_pin,observer=str(HERE/"tests/owner_client.py"),observer_derivation=dict(source_unchanged=True,original_observer_bytes=9780,original_observer_sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",binding_only=True))
 run("sgd82-protocol25-original52",controller,native_request)
 native=B.parse(B.read(O/"native-controls/REPORT.json"));assert native["status"]=="PASS_SGD6_PROTOCOL25_AND_ORIGINAL_F64_82"and native["reports"]["f64_82"]["passed"]==82 and native["reports"]["protocol25"]["passed"]==25
 root52=B.parse(B.read(O/"native-controls/root52/REPORT.json"));open_ids=[r["id"]for r in root52["comparisons"]if r["status"]!="PASS"];assert root52["sgd_passed"]==6 and root52["passed"]==46 and sorted(open_ids)==sorted(tests["root52_open_ids"])
 assert root52["processes"]["native"]["exit_code"]==0
 # The independent Torch references are restored exactly. Original controllers still compare every original semantic field.
 root220={}
 for suite in("matrix156","gradfn64"):
  controller=HERE/"tests/root220/controller.py";reference=restore_ref(suite,O/"references"/(suite+".json"));worker=HERE/"tests/root220"/(suite+"-worker.py");plan=HERE/"tests/root220"/(suite+"-plan.json")
  pins={str(binary):image,str(HERE/"tests/owner_client.py"):B.pin(B.read(HERE/"tests/owner_client.py")),str(worker):B.pin(B.read(worker)),str(plan):B.pin(B.read(plan)),reference["path"]:{k:reference[k]for k in("bytes","sha256")}}
  for rel,expected in contract["client14"]["members"].items():pins[str(client/rel)]={k:expected[k]for k in("bytes","sha256")}
  request=dict(root=str(O/suite),controller=B.read(controller).decode(),worker=B.read(worker).decode(),plan=B.parse(B.read(plan)),binary=str(binary),client=str(client),observer=str(HERE/"tests/owner_client.py"),native_python=str(python),torch_python=str(python),pins=pins,input_directories=[str(client),str(binary.parent)],fixed_torch_report=reference["path"],fixed_torch_process=tests["root220_reference_processes"][suite])
  run(suite,controller,request);result=B.parse(B.read(O/suite/"REPORT.json"));assert result["status"]=="PASS_ACTUAL_PINNED_DIFFERENTIAL"and result["passed"]==result["cases"]==tests["root220_cases"][suite]and result["all_inputs_bytes_and_nine_fields_unchanged"]
  root220[suite]=dict(report=row(O/suite/"REPORT.json"),passed=result["passed"],cases=result["cases"],native_process=result["processes"]["native"],reference=reference)
 # Keep the established low-rank comparer and full physical observer intact.
 original_reference=B.parse(B.read(HERE/"tests/lowrank48/reference-metadata.json"));reference=copy.deepcopy(original_reference);reference["reference"]=restore_ref("lowrank48",O/"references/lowrank48.json");reference["worker"]=row(HERE/"tests/lowrank48/worker.py");reference["plan"]=row(HERE/"tests/lowrank48/plan.json")
 reference_pin=save(O/"bindings/lowrank48-reference.json",reference);save(O/"bindings/lowrank48-reference-DERIVATION.json",dict(before=original_reference,after=reference,only_three_path_bindings_changed=True,worker_plan_reference_bytes_unchanged=True))
 controller=HERE/"tests/lowrank48/controller.py";lowrequest=dict(controller=B.read(controller).decode(),output=str(O/"lowrank48"),cold=cold_binding,package=package_pin,reference=reference_pin,observer=str(HERE/"tests/owner_client.py"),physical_decoder=str(HERE/"tests/owner_observer.py"),python=str(python),derivation=dict(whole_program_unchanged=True,all_numeric_and_lifetime_predicates_unchanged=True,binding_only=True))
 run("lowrank48",controller,lowrequest)
 low=B.parse(B.read(O/"lowrank48/REPORT.json"));assert low["status"]=="PASS_ACTUAL_TORCH_AND_NATIVE_LOW_RANK_SELF_MUL48"and low["passed"]==48 and low["frames"]==4000
 controller=HERE/"tests/fresh-replay/controller.py";freshrequest=dict(controller=B.read(controller).decode(),output=str(O/"fresh-replay48"),native_report=row(O/"lowrank48/REPORT.json"),cold_report=cold_binding,observer=str(HERE/"tests/owner_observer.py"),expected_frames=4000,expected_snapshots=196)
 run("fresh-replay48",controller,freshrequest)
 replay=B.parse(B.read(O/"fresh-replay48/REPORT.json"));assert replay["status"]=="PASS_FRESH_NATIVE48_ALL_FRAMES_AND_FULL_OWNER_BYTES"and replay["passed"]==48 and replay["frames"]==4000 and replay["full_owner_snapshots"]==196 and replay["full_owner_bytes"]==79337024
 assert B.membership(client)==sorted(contract["client14"]["members"])and B.membership(HERE)==sorted(["INPUTS.json"]+list(entry["files"]))
 B.stable();report.update(status="PASS_PUBLIC_SOURCE60_COLD43_SGD_LOW_RANK_SCOPE",image=image,client=str(client),functions=3974,units=42,external_calls=32449,source_restore_and_all60_reverse_forward=row(O/"inverse/REPORT.json"),source_cold43=row(O/"build/REPORT.json"),native_artifacts=row(O/"build/ARTIFACTS.json"),original82=native["reports"]["f64_82"],protocol25=native["reports"]["protocol25"],original52=dict(report=row(O/"native-controls/root52/REPORT.json"),passed=46,total=52,sgd_passed=6,open_ids=open_ids,original_failures_preserved=True),root220=root220,lowrank48=row(O/"lowrank48/REPORT.json"),fresh_replay48=row(O/"fresh-replay48/REPORT.json"),fresh_native_processes=48,replayed_frames=4000,full_owner_snapshots=196,full_owner_bytes=79337024,all84_words_and_all8_tables=True,all_input_bytes_and_nine_fields_unchanged=True,original154_not_rerun=True,original192_and2130_not_rerun=True,seconds=time.monotonic()-started)
 result=save(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=result,image=image,original52_open=open_ids)),flush=True)
except BaseException as e:
 report.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e)),seconds=time.monotonic()-started);save(O/"REPORT.json",report);raise
