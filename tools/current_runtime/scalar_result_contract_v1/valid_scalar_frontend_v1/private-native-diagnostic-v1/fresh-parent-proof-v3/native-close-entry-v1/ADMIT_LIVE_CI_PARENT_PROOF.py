#!/usr/bin/env python3
"""Admit one complete live CI execution of the original pair source model.
This profile is separate from both historical captures. It never fabricates their
physical versions, lost proof bytes, interpreter identity or measured terminal.
"""
from pathlib import Path
MODEL={"bytes":34602,"sha256":"e23bb9d8a53039d1320d3ccb12df18e40b8e2873f8f391c00b6997ea957aeac6"}
LAUNCHER={"bytes":2335,"sha256":"3258c3f5b50cfe208066e6fc4160816445c833758c3098214310870d890f8c59"}
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def admit(C,source_root,root):
 source_root=source_root.absolute();root=root.absolute();parent=source_root/"parent-component"
 model=root/"actual-model";process=root/"actual-process"
 C.need(set(p.name for p in root.iterdir())=={"REQUEST.json","PARENT_SOURCE_BEFORE.json","launcher.stdout","launcher.stderr","actual-model","actual-process"},"complete exact live parent output population")
 C.need(set(p.name for p in model.iterdir())=={"REPORT.json","ORIGINAL_SOURCE_ADMISSION.json","COMPLETE_DIRECT_SOURCE_RELATIONS.json","COMPLETE_ACTUAL_MUTANTS.json","COMPLETE_PROOF.jsonl.gz"}and set(p.name for p in process.iterdir())=={"REQUEST.json","TERMINAL.json","stdout.bin","stderr.bin"},"all original live parent model and process roles")
 controller_raw=C.read(parent/"PARENT_MODEL_CONTROLLER.py",MODEL);C.read(parent/"RUN_ISOLATED_DIAGNOSTIC.py",LAUNCHER)
 O=C.module(controller_raw,parent/"PARENT_MODEL_CONTROLLER.py","complete_live_ci_original_parent_model_source")
 C.need(O.PINS=={n:C.PINS["parent-component/"+n]for n in O.PINS},"whole same original parent source input table")
 before_raw=C.read(root/"PARENT_SOURCE_BEFORE.json");before=C.parse(before_raw)
 C.need(before["schema"]=="heptatorch.private28.actual-live-parent-source-before.v1"and before["source_root"]==str(parent)and before["controller"]==MODEL and before["launcher"]==LAUNCHER and before["input_pins"]==O.PINS,"actual new source-before record")
 expected_sources={**O.PINS,"PARENT_MODEL_CONTROLLER.py":MODEL,"RUN_ISOLATED_DIAGNOSTIC.py":LAUNCHER}
 C.need(set(before["files"])==set(expected_sources),"all original parent input and execution roles")
 snapshots={}
 for name,want in expected_sources.items():
  path=parent/name;raw=C.read(path,want);row=before["files"][name]
  C.need(row["path"]==str(path)and {k:row[k]for k in("bytes","sha256")}==C.pin(raw)and row["nine_fields"]==fields(path.stat())and row["whole_EOF"]is True,"every source-before whole byte and actual physical field")
  snapshots[name]=raw
 inputs=O.full_inputs(parent);C.need(inputs=={name:snapshots[name]for name in O.PINS},"all original source input bytes")
 request_raw=C.read(root/"REQUEST.json");requested=C.parse(request_raw);record_raw=C.read(process/"REQUEST.json");record=C.parse(record_raw)
 executable=Path(record["executable_realpath"]);C.need(executable.is_absolute()and str(executable.resolve(strict=True))==str(executable),"actual resolved live CI interpreter")
 executable_raw=C.read(executable,record["executable"])
 expected=dict(argv=[str(executable),"-I","-S","-B",str(parent/"PARENT_MODEL_CONTROLLER.py"),"--root",str(parent),"--output",str(model)],cwd=str(parent),capture=str(process),environment={"PATH":"/usr/bin:/bin","LC_ALL":"C"},cpu_seconds=90,address_space_bytes=268435456,outer_seconds=150)
 C.need(requested==expected and set(record)==set(expected)|{"executable_realpath","executable","launcher"}and {k:record[k]for k in expected}==expected and record["launcher"]==LAUNCHER,"same exact new original-budget launch, complete argv and original launcher")
 stdout=C.read(process/"stdout.bin");stderr=C.read(process/"stderr.bin");C.need(stderr==b"","whole original parent child stderr empty")
 report_raw=C.read(model/"REPORT.json");report=C.parse(report_raw);C.need(C.parse(stdout)==report,"entire actual source stdout equals full final report")
 C.need(report["status"]=="PASS_ISOLATED_TYPEMETA_SCALAR_PAIR_SOURCE_MODELS_ONLY"and report["actual_executed_controller"]==MODEL,"actual complete original model status and controller")
 for k,v in {"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"address_space_bytes":268435456,"nice":19}.items():C.need(report[k]==v,"original actual source-model resources "+k)
 for k,v in {"abstract_regions":16524,"original_promotion_rows":2304,"complete_state_backed_rows":11664,"buffer_boundary_rows":31,"additional_projection_boundary_rows":4374,"actual_semantic_mutants_rejected":9}.items():C.need(report[k]==v,"whole original population "+k)
 for name,key in [("ORIGINAL_SOURCE_ADMISSION.json","original_source_admission"),("COMPLETE_DIRECT_SOURCE_RELATIONS.json","complete_direct_source_relations"),("COMPLETE_ACTUAL_MUTANTS.json","complete_mutants")]:C.read(model/name,report[key])
 admission=O.original_admission(inputs,parent,inputs["TYPEMETA_SCALAR_PAIR_PROJECTION.hepta"]);promotion,cpp=O.source_semantics(inputs)
 C.need(C.read(model/"ORIGINAL_SOURCE_ADMISSION.json")==C.enc(admission)and C.read(model/"COMPLETE_DIRECT_SOURCE_RELATIONS.json")==C.enc(cpp),"independent original full source and C++ definition relation admission")
 complete=C.complete_gzip(model/"COMPLETE_PROOF.jsonl.gz",report["complete_proof"])
 for kind,n in {"whole_pair_region":16524,"complete48_promotion_source_join":2304,"complete_state_backed_source_case":11664,"complete_buffer_boundary":31,"additional_projection_boundary_only":4374,"complete_actual_semantic_mutant":9}.items():C.need(complete["kinds"].get(kind)==n,"every original complete proof row family "+kind)
 C.need(complete["complete_rows"]==52829 and complete["first"]["kind"]=="complete_input_and_scope"and complete["last"]["kind"]=="complete_scope_and_counts","all52829 complete original certificate rows and boundaries")
 C.need(complete["first"]["all_inputs"]==O.PINS and complete["first"]["source"]==C.pin(inputs["TYPEMETA_SCALAR_PAIR_PROJECTION.hepta"]),"whole live proof source bindings")
 C.need(all(report[k]==v for k,v in complete["last"]["counts"].items()),"every original final proof count and scope equals actual final report")
 terminal_raw=C.read(process/"TERMINAL.json");terminal=C.parse(terminal_raw)
 C.need(type(terminal["pid"])is int and terminal["pid"]>0 and terminal["exit_code"]==0 and 0<terminal["elapsed_seconds"]<=150 and not terminal["timed_out"],"new actual completed original-budget parent process")
 C.need(all(terminal[k]is True for k in("stdout_EOF","stderr_EOF","process_reaped","process_group_gone")),"all actual pipe EOF and process cleanup observations")
 C.need(terminal["stdout"]==C.pin(stdout)and terminal["stderr"]==C.pin(stderr)and terminal["executable_before"]==terminal["executable_after"]==record["executable"]and terminal["aggregate_resource_admission"]is False,"exact actual streams, interpreter before/after and diagnostic scope")
 C.need(C.parse(C.read(root/"launcher.stdout"))==terminal and C.read(root/"launcher.stderr")==b"","whole actual original launcher streams and exact child terminal join")
 for key in("actual_Cpp_executed","Torch_executed","HIA_native_executed","production_registry_changed","production_Owner_layout_changed","whole_Cpp_frontend_qualified","runtime_qualified","aggregate_resource_admission"):C.need(report[key]is False,"original finite-source observation scope "+key)
 for key in("original48_success_projection_preserved","all_fourteen_original_limits_unchanged","interpreter_and_original_source_gate_bodies_unchanged","source_model_reuses_existing_fixed_definitions"):C.need(report[key]is True,"complete unchanged original source obligation "+key)
 C.need(report["source_default_regions"]==51 and report["both_payload_bits"]==384 and report["private_representation_bytes"]==24,"original full encoded-domain and state contract")
 for name,raw in snapshots.items():C.need(C.read(parent/name,expected_sources[name])==raw and fields((parent/name).stat())==before["files"][name]["nine_fields"],"same original live source bytes and all physical fields after complete admission")
 C.need(C.read(executable,record["executable"])==executable_raw,"actual live CI interpreter unchanged during independent admission")
 census=[]
 for path in sorted(root.rglob("*")):
  C.need(not path.is_symlink(),"ordinary complete live evidence tree")
  if path.is_dir():continue
  raw=C.read(path);census.append(dict(path=path.relative_to(root).as_posix(),**C.pin(raw),git_blob_sha=C.git(raw),nine_fields=fields(path.stat()),whole_EOF=True))
 return dict(schema="heptatorch.private28.live-ci-original-parent-proof-custody.v1",status="PASS_COMPLETE_LIVE_CI_PARENT_PROOF_CUSTODY",profile="live-ci-pair-v1",current_source_root=str(parent),current_parent_root=str(root),source_before=C.pin(before_raw),request=C.pin(request_raw),augmented_request=C.pin(record_raw),original_parent_model=MODEL,original_launcher=LAUNCHER,actual_new_interpreter=record["executable"],report=C.pin(report_raw),stdout=C.pin(stdout),terminal=terminal,terminal_file=C.pin(terminal_raw),complete_proof=complete,original_parent_input_pins=O.PINS,complete_current_evidence_census=census,old_missing_proof_observation_unchanged=True,prior_local_v3_transport_recovery_claimed=False,live_model_observation_distinct_from_historical_observations=True,prior_parent_model_reexecuted_by_this_reader=False,model_only=True,native_qualification=False,aggregate_resource_admission=False)
