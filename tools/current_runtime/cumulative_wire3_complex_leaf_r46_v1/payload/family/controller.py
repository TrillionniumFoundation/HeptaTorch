#!/usr/bin/env python3
"""Build and execute the bounded SGD/lowrank scope from committed source and frozen Torch inputs."""
import argparse,base64,copy,importlib.util,json,sys,time,zlib
from pathlib import Path
q=json.load(sys.stdin);HERE=Path(q["public"]).absolute()
sp=importlib.util.spec_from_file_location("sgd_source_entry",HERE/"build.py");B=importlib.util.module_from_spec(sp);sp.loader.exec_module(B)
a=argparse.Namespace(repository=Path(q["repository"]),output=Path(q["output"]),inputs_sha256=q["inputs_sha256"],native_python=Path(q["python"]));assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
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
save(O/"INVOCATION.json",dict(argv=sys.argv,entry_inputs=B.pin(entry_raw),native_python=str(python),all_original_comparisons_unchanged_except_supported_versions2_and3_extension=True,automatic_retry=False))
report=dict(schema="heptatorch.root-f32-sgd.integration-qualification.r43.v1",status="RUNNING",full_pytorch_rewrite_complete=False,full35_qualified=False,default_promoted=False);started=time.monotonic()
try:
 C=B.parse(B.read(Path(q["portable_contract"]["path"]),q["portable_contract"]));assert(C["functions"],C["units"],C["external_calls"])==(4068,42,20613)
 U=B.parse(B.read(Path(q["source"]["path"]),q["source"]));assert U["status"]=="PASS_CUMULATIVE_WIRE3_FINITE_DAMPENING_COMPLEX_LEAF_SOURCE"and U["schema"]=="heptatorch.cumulative-wire3-finite-dampening-complex-leaf-source.v1"and U["functions"]==4068 and U["external_calls_after"]==20613 and U["complete60_inverse"]and U["whole_function_inverse"]and U["whole_runtime_inverse"]and U["limits"]==C["limits"]and U["original934_positions_retained"]and U["all_public_ABIs_unchanged"]and U["old_wrapper_remains_owner24"]
 S=dict(U);S["after"]={n:{k:v[k]for k in("bytes","sha256")}for n,v in U["after"].items()};assert S["after"]==C["source60"]
 source=Path(q["candidate"]);assert B.membership(source)==sorted(S["after"])and len(S["after"])==60
 for rel,expected in S["after"].items():B.read(source/rel,expected)
 client=Path(q["client"]);client_members=q["client14"];assert client_members==C["client14"]and len(client_members)==14 and B.membership(client)==sorted(client_members)
 for rel,expected in client_members.items():B.read(client/rel,expected)
 COLD=B.parse(B.read(Path(q["cold"]["path"]),q["cold"]));assert COLD["status"]=="PASS_SGD_FRESH43_NATIVE_BUILD"and COLD["functions"]==q["functions"]==4068 and COLD["external_calls"]==20613
 product=COLD["products"]["cold1"];binary=Path(product["directory"])/"heptatorch";image=product["whole_products"]["heptatorch"];assert image==q["image"]==C["image"];B.read(binary,image)
 cold=B.parse(B.read(Path(COLD["cold_report"]["path"]),COLD["cold_report"]));assert cold["status"]=="PASS_ONE_COLD_BUILD"and cold["native_compiler_and_linker_processes"]==43 and cold["actual_elf_external_calls"]==20613 and cold["objects_reused"]is False and cold["all43_full_process_streams_verified"]
 assert product["whole_products"]["runtime.hepta"]==S["after"]["tools/current_runtime/source/runtime.hepta"]
 cold_binding=q["cold"]
 save(O/"DERIVATION.json",q["derivation"]);save(O/"REQUEST.json",q);B.write(O/"CONTROLLER.py",q["controller"].encode())
 # Stage original controls where their original repository-relative imports resolve to the final fourteen modules.
 C=O/"controls-input";C.mkdir();control_source=HERE/"tests/controls"
 for rel in B.membership(control_source):
  if rel=="repository/tests/sgd_scalar64_protocol/test_protocol.py":
   extension=q["protocol_extension"];before=B.read(control_source/rel);assert B.pin(before)==extension["before_pin"]and before.decode()==extension["before_text"]
   text=before.decode()
   for edit in extension["replacements"]:assert edit["count"]==1 and text.count(edit["before"])==1;text=text.replace(edit["before"],edit["after"],1)
   assert text==extension["after_text"];reverse=text
   for edit in reversed(extension["replacements"]):assert reverse.count(edit["after"])==1;reverse=reverse.replace(edit["after"],edit["before"],1)
   assert reverse.encode()==before;B.write(C/rel,text.encode());save(O/"bindings/protocol25-version-extension.json",dict(**extension,after_pin=B.pin(text.encode()),whole_program_inverse=True,all_version1_predicates_unchanged=True))
  elif rel not in("root52-basis/request.json","native-controls-controller.py"):copy_file(control_source/rel,C/rel)
 staged_client=C/"repository/bindings/python"
 for rel,expected in client_members.items():B.write(staged_client/rel,B.read(client/rel,expected))
 assert B.membership(staged_client)==sorted(client_members)
 root52_ref=restore_ref("root52",C/"root52-basis/actual-torch52.json");restore_ref("sgd82",C/"repository/tests/python_sgd_f64_v1/reference.json")
 old_request=B.parse(B.read(control_source/"root52-basis/request.json"));bound=copy.deepcopy(old_request)
 old_merge=next(name for name in bound["pins"]if name.endswith("/MERGE.json"));new_merge=C/"root52-basis/MERGE.json";assert B.pin(B.read(new_merge))==bound["pins"][old_merge]
 bound["pins"][str(new_merge)]=bound["pins"].pop(old_merge);bound["native_python"]=str(python);bound["torch_python"]=str(python)
 save(C/"root52-basis/request.json",bound)
 original_package=B.parse(B.read(HERE/"basis/controls-package-original.json"));package=copy.deepcopy(original_package);package.update(repository=str(C/"repository"),client=str(staged_client),protocol=row(C/"repository/tests/sgd_scalar64_protocol/test_protocol.py"),root52_reference=root52_ref)
 package_pin=save(C/"REPORT.json",package)
 save(O/"bindings/original-controls.json",dict(original_request=old_request,bound_request=bound,only_path_and_interpreter_bindings_changed=True,original_package=original_package,bound_package=package,all_semantic_input_bytes_unchanged_except_one_unsupported_schema_version=True,protocol_extension=row(O/"bindings/protocol25-version-extension.json"),final14_members=client_members))
 controller=HERE/"tests/controls/native-controls-controller.py";native_request=dict(controller=B.read(controller).decode(),output=str(O/"native-controls"),cold_report=cold_binding,package=package_pin,observer=str(HERE/"tests/owner_client.py"),observer_derivation=dict(source_unchanged=True,original_observer_bytes=9780,original_observer_sha256="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",binding_only=True))
 run("sgd82-protocol25-original52",controller,native_request)
 native=B.parse(B.read(O/"native-controls/REPORT.json"));assert native["status"]=="PASS_SGD6_PROTOCOL25_AND_ORIGINAL_F64_82"and native["reports"]["f64_82"]["passed"]==82 and native["reports"]["protocol25"]["passed"]==25
 root52=B.parse(B.read(O/"native-controls/root52/REPORT.json"));open_ids=[r["id"]for r in root52["comparisons"]if r["status"]!="PASS"];assert root52["sgd_passed"]==6 and root52["passed"]==q["expected_root52"] and sorted(open_ids)==sorted(q["expected_open_ids"])
 assert root52["processes"]["native"]["exit_code"]==0
 # The independent Torch references are restored exactly. Original controllers still compare every original semantic field.
 root220={}
 for suite in("matrix156","gradfn64"):
  controller=HERE/"tests/root220/controller.py";reference=restore_ref(suite,O/"references"/(suite+".json"));worker=HERE/"tests/root220"/(suite+"-worker.py");plan=HERE/"tests/root220"/(suite+"-plan.json")
  pins={str(binary):image,str(HERE/"tests/owner_client.py"):B.pin(B.read(HERE/"tests/owner_client.py")),str(worker):B.pin(B.read(worker)),str(plan):B.pin(B.read(plan)),reference["path"]:{k:reference[k]for k in("bytes","sha256")}}
  for rel,expected in client_members.items():pins[str(client/rel)]={k:expected[k]for k in("bytes","sha256")}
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
 assert B.membership(client)==sorted(client_members)and B.membership(HERE)==sorted(["INPUTS.json"]+list(entry["files"]))
 B.stable();report.update(status="PASS_SAME_IMAGE_ROOT_F32_SGD_CONTROLS",image=image,client=str(client),functions=S["functions"],units=42,external_calls=S["external_calls_after"],source_complete60_inverse=S["complete60_inverse"],source_whole_function_inverse=S["whole_function_inverse"],source_proof=q["source"],source_cold43=q["cold"],original82=native["reports"]["f64_82"],protocol25=native["reports"]["protocol25"],protocol25_unsupported_version_extension=row(O/"bindings/protocol25-version-extension.json"),original_protocol25_failure=q["protocol_extension"]["original_failure"],original52=dict(report=row(O/"native-controls/root52/REPORT.json"),passed=root52["passed"],total=52,sgd_passed=6,open_ids=open_ids,original_failures_preserved=True),root220=root220,lowrank48=row(O/"lowrank48/REPORT.json"),fresh_replay48=row(O/"fresh-replay48/REPORT.json"),fresh_native_processes=48,replayed_frames=4000,full_owner_snapshots=196,full_owner_bytes=79337024,all84_words_and_all8_tables=True,all_input_bytes_and_nine_fields_unchanged=True,original154_not_rerun=True,original192_and2130_not_rerun=True,seconds=time.monotonic()-started)
 result=save(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=result,image=image,original52_open=open_ids)),flush=True)
except BaseException as e:
 report.update(status="FAIL_PRESERVED",error=dict(type=type(e).__name__,message=str(e)),seconds=time.monotonic()-started);save(O/"REPORT.json",report);raise
