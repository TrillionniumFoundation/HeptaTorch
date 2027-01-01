#!/usr/bin/env python3
"""Current917d SOURCE parent phase call sites; use the original SOURCE supervisor.

No new supervisor or complete SOURCE admission is created here. The outer entry
retains original32/Core35/Query163/root12 preparation, Query collection, all
original final comparisons, the six observations, cleanup and final status.
"""
from __future__ import annotations
import gc,hashlib,json,os,time,types
from pathlib import Path
UNIT="heptatorch-current4483-source-7d8a-v6.service"
RESOURCE={"timeout_seconds":180,"memory_max_bytes":2147483648}
MODULES={
 "Core":{"bytes":220347,"sha256":"bb69a7a2f4b2f8603ba71c4a692bbecc8097a3c350a0d400f2fd69170a49a3ab"},
 "CoreTask":{"bytes":75376,"sha256":"d9a7ba25694dc865b1a3024b893e5ba9084cf8c9747a7b1208b5fc182cd99912"},
 "Model35":{"bytes":28709,"sha256":"12b3631f8667f18fedb83a6b6dbf9239e4b478fde4334173dd96136957813c0e"},
 "PhysicalGate":{"bytes":62105,"sha256":"e79b397f376f2d0b658992615606cc0a9f88423ab89521356bf0859e5deeda7a"}}
MANIFEST={"bytes":5058,"sha256":"c58782469bd4b4aa2d6288a22bdb365af9adc627d697b6f0210d78ed26012309"}
PHYSICAL={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
SEMANTIC35={"bytes":15690136,"sha256":"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"}
UNION157={"bytes":6057644,"sha256":"3f8a1b1f4089bb35f6154de2f4103f9bb7f7a70e3e43bbb915397c13837365de"}
PROJECTION={"bytes":13158910,"sha256":"5c046928a8b53252cf43c7aeaa24146ad89074946aa008ecb2141143c38fea98"}
COUNTS={"functions":4483,"blocks":44388,"instructions":210013,"external_calls":26550,
        "unit_count":64,"unit_function_instances":4513}
RP="tools/current_runtime/source/runtime.hepta"
MEMORY_PHASES=("core_legacy_projection_complete_before_release",
 "core_legacy_projection_released","core_current_construction_complete_before_release",
 "core_current_construction_released","parent_actual_gate_complete_before_release",
 "parent_redundant_contexts_released")
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"whole bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(raw,name,path):
 value=types.ModuleType(name);value.__file__=str(path);exec(compile(raw,str(path),"exec"),value.__dict__);return value

def bind_modules(rows,read):
 need(type(rows)is dict and set(rows)==set(MODULES),"all four fixed parent modules")
 loaded={};records={}
 for role,want in MODULES.items():
  row=rows[role]
  need(type(row)is dict and set(row)=={"path","bytes","sha256"} and ident(row)==want
       and Path(row["path"]).is_absolute(),"one complete explicit parent module "+role)
  raw=read(row["path"],row);need(pin(raw)==want,"whole parent module source "+role)
  loaded[role]=load(raw,"_source_parent_current4483_"+role,row["path"])
  records[role]=dict(row)
 need(loaded["CoreTask"].CURRENT4483_TASK_UNIT==UNIT
      and loaded["PhysicalGate"].SOURCE_PARENT_UNIT==UNIT,
      "same exact new parent/Core/physical unit identity")
 return dict(modules=loaded,rows=records)

def constructor_rows(P,constructor):
 need(type(constructor)is dict and set(constructor)=={"controls","inputs"}
      and set(constructor["controls"])==set(P.CONTROLS)
      and set(constructor["inputs"])==set(P.INPUT_FILES),
      "all exact original35 construction controls and seven full inputs")
 rows={}
 for role,want in P.CONTROLS.items():
  row=constructor["controls"][role]
  need(type(row)is dict and set(row)=={"path","bytes","sha256"} and ident(row)==ident(want)
       and Path(row["path"]).is_absolute(),"one whole original construction control")
  rows["control/"+role]=dict(row)
 for role,row in constructor["inputs"].items():
  need(type(row)is dict and set(row)=={"path","bytes","sha256"} and ident(row)==P.PARENT[role]
       and Path(row["path"]).is_absolute(),"one whole original construction input")
  rows["input/"+role]=dict(row)
 return rows

def construct_current_model35(bound,constructor,physical,expected_semantic,read,put,packed,out):
 """One actual complete original pure35 construction in the Core preparation child."""
 P=bound["modules"]["Model35"];rows=constructor_rows(P,constructor)
 values={}
 for key,row in rows.items():
  values[key]=read(row["path"],row)
  need(pin(values[key])==ident(row),"whole original construction bytes")
 modules={role:P.module(values["control/"+role],"_source_actual_model35_"+role,
                       Path(rows["control/"+role]["path"]))for role in P.CONTROLS}
 payload={role:values["input/"+role]for role in P.INPUT_FILES}
 need(payload["runtime"]==physical and pin(physical)==PHYSICAL
      and pin(expected_semantic)==SEMANTIC35,"actual independent current physical/semantic identities")
 value=P.derive(modules["M"],modules["F"],modules["D"],modules["E"],payload)
 need(value["semantic35"]==expected_semantic and pin(value["union157"])==UNION157
      and pin(P.enc(value["proof"]))==PROJECTION,
      "entire actual35 projection and157/27 union, no previous process qualification")
 need(value["proof"]["status"]=="PASS_COMPLETE_EXPLICIT35_SOURCE_CONSTRUCTION_ONLY"
      and value["proof"]["physical_counts"]=={k:COUNTS[k]for k in("functions","blocks","instructions")}
      and value["proof"]["Core_grant"]is False and value["proof"]["full_SOURCE_admission"]is None,
      "complete pure construction does not authorize a model")
 for key,row in rows.items():
  need(read(row["path"],row)==values[key],"all original construction inputs reread after complete derivation")
 out=Path(out)
 proof=packed(out/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value["proof"])
 need(proof["decoded"]==PROJECTION,"whole original packed projection output")
 refusals=put(out/"CURRENT4483_COMPLETE_CONSTRUCTION_REFUSALS.json",P.enc(value["refusals"]))
 binding=put(out/"CURRENT4483_COMPLETE_CONSTRUCTION_INPUTS.json",dict(
  schema="heptatorch.current4483.original35-construction-source-child.v1",inputs=rows,
  physical=PHYSICAL,semantic=SEMANTIC35,owner_union=UNION157,proof=proof,refusals=refusals,
  actual_complete_original_derive_returned=True,original8_and24_and8_and12_and14_retained=True,
  no_new_resource_allowance=True,Core_gate_grant_issued=False,full_SOURCE_admission=None))
 return dict(semantic=value["semantic35"],proof=proof,refusals=refusals,input_binding=binding)

def start_core(bound,constructor,C,JI,RC,root_joint,fixed,feature_context,
               actual_groups,after_rows,core_fixed,core_root,out,read,put,packed,mark,
               memory_mark,source_start_ns,source_program):
 """Real original fork/READY path; every semantic model remains after the barrier."""
 need(type(bound)is dict and set(bound)=={"modules","rows"},"whole bound parent modules")
 for role,row in bound["rows"].items():
  need(pin(read(row["path"],row))==MODULES[role],"unchanged complete parent controller")
 Core=bound["modules"]["Core"];Task=bound["modules"]["CoreTask"]
 constructor_rows(bound["modules"]["Model35"],constructor)
 controls=feature_context["current_controls"]
 need(controls["schema"]=="heptatorch.current4483.full-source.core-control-binding.v1"
      and controls["source_unit"]==UNIT and ident(controls["manifest"])==MANIFEST
      and ident(controls["core"])==MODULES["Core"] and pin(source_program)==ident(controls["source"]),
      "actual current SOURCE and complete Core control binding")
 manifest_raw=read(controls["manifest"]["path"],controls["manifest"])
 need(pin(manifest_raw)==MANIFEST,"full current16/reference53 manifest")
 manifest=json.loads(manifest_raw)
 need(manifest["resource"]==RESOURCE and manifest["physical_expected"]==COUNTS
      and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY"and manifest["full_SOURCE_admission"]is None,
      "only prepared fixed inputs; original total180s/2GiB")
 need(actual_groups==feature_context["current_after"] and pin(actual_groups["source82"][RP])==PHYSICAL
      and len(core_fixed)==35,"actual current110 and all original35 semantic inputs")
 semantic_row=manifest["inputs"]["semantic"]
 semantic=read(semantic_row["path"],semantic_row);need(pin(semantic)==SEMANTIC35,"complete expected semantic35 bytes")
 core_context=dict(feature_context);out=Path(out)
 need(callable(memory_mark),"same six original side-observation callback")
 def core_work(child_mark,barrier):
  legacy_semantic,legacy_projection=RC.project(C,JI,root_joint,fixed,root_joint["after"]["source82"][C.RP])
  need(legacy_semantic==feature_context["fp8"]["source82"][C.RP],
       "entire original32 projection retained as a distinct actual reference")
  packed(out/"EXACT32_P8_MODEL_VIEW.json.zlib",legacy_projection)
  memory_mark("core_legacy_projection_complete_before_release")
  del legacy_semantic,legacy_projection
  memory_mark("core_legacy_projection_released")
  construction=construct_current_model35(bound,constructor,actual_groups["source82"][RP],
                  semantic,read,put,packed,out/"current-static"/"construction")
  need(construction["semantic"]==semantic,"complete actual current35 construction")
  projection_pin=construction["proof"]
  memory_mark("core_current_construction_complete_before_release")
  current_semantic=semantic
  del construction
  memory_mark("core_current_construction_released")
  child_mark("exact_current4483_projection_and157plus27_inverse_complete")
  def before_models():
   counts=barrier()
   need(counts==COUNTS,"only the actual successful complete current physical gate supplies authority")
   core_context["counts"]=dict(counts)
  result=Core.verify_current4483(core_context,current_semantic,after_rows,core_fixed,core_root,
             out/"full-semantic-core",read,put,packed,child_mark,before_models)
  return dict(core_result=result,projection=projection_pin,semantic_runtime=pin(current_semantic))
 gc.freeze()
 raw_core=read(controls["core"]["path"],controls["core"])
 need(pin(raw_core)==MODULES["Core"],"complete current Core program at the real fork")
 task=Task.CoreGroupTaskCurrent4483(core_work,
       dict(feature=feature_context,expected_counts=dict(COUNTS),M=feature_context["M"]),
       semantic,actual_groups["source82"][RP],after_rows,core_fixed,core_root,out,
       read,put,mark,source_start_ns,raw_core,source_program)
 return task

def await_owned_ready(core_task):
 """Same original v14 READY wait; cancellation reaches original outer cleanup."""
 need(core_task.parent_pid==os.getpid()and type(core_task.pid)is int and core_task.pid>0 and not core_task.collected and not core_task.authorized and not core_task.closed_write,"wait only for the same owned uncollected unauthorized Core child")
 while not(core_task.root/"READY.json").is_file():
  ready_exit=os.waitid(os.P_PID,core_task.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT)
  need(ready_exit is None,"owned Core exited before preparation readiness; original cleanup must collect it")
  time.sleep(0.005)

def authorize_actual_physical_gate(bound,core_task,gate_args,actual_groups,after_rows,out,
                                  packed,mark,memory_mark,source_start_ns):
 """Complete parent gate, then the original one-way grant. No per-stage allowance."""
 Task=bound["modules"]["CoreTask"];Gate=bound["modules"]["PhysicalGate"]
 await_owned_ready(core_task)
 shape,physical_context,gate_report=Gate.run_in_source_parent(
       gate_args,actual_groups,after_rows,out,core_task.cg,source_start_ns)
 need(physical_context["counts"]==COUNTS,"all current physical and external counts")
 need(type(core_task.limits)is dict and len(core_task.limits)==14,"all fourteen original limits")
 mark("all64_current_original14_SSA_CFG")
 proof=packed(Path(out)/"PHYSICAL_64_ABI_DAG_SSA_CFG.json.zlib",
              Task.gate_values_current4483(shape,physical_context,COUNTS,dict(core_task.limits)))
 grant=core_task.authorize(shape,physical_context,proof)
 mark("actual_parent_physical_gate_authorized_early_prepared_core")
 memory_mark("parent_actual_gate_complete_before_release")
 # The outer original v14 parent releases its own redundant prepared/context trees,
 # then emits parent_redundant_contexts_released at its existing statement.
 retained={name:physical_context[name]for name in Task.GATE_FIELDS}
 return dict(shape=shape,physical_context=retained,physical_proof=proof,
             actual_gate_report=gate_report,grant=grant)

def collect_core(bound,constructor,core_task,read,put,out):
 """After original root/inverse/model-record comparisons; every old collection check."""
 result,projection=core_task.complete()
 need(result["status"]=="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS"
      and result["all_original_populations_retained"]is True
      and result["all_original_population_results_compared"]is True
      and result["current_function_count"]==4483
      and result["owner_function_rows"]==157 and result["owner_helper_rows"]==27,
      "all five complete original Core populations actually executed")
 need(projection["decoded"]==PROJECTION,"same entire actual35 source construction proof")
 expected_rows=constructor_rows(bound["modules"]["Model35"],constructor)
 record_path=Path(out)/"current-static"/"construction"/"CURRENT4483_COMPLETE_CONSTRUCTION_INPUTS.json"
 raw=read(record_path);record=json.loads(raw)
 need(record["schema"]=="heptatorch.current4483.original35-construction-source-child.v1"
      and record["inputs"]==expected_rows and record["physical"]==PHYSICAL
      and record["semantic"]==SEMANTIC35 and record["owner_union"]==UNION157
      and record["proof"]==projection and record["actual_complete_original_derive_returned"]is True
      and record["original8_and24_and8_and12_and14_retained"]is True
      and record["no_new_resource_allowance"]is True
      and record["Core_gate_grant_issued"]is False and record["full_SOURCE_admission"]is None,
      "complete actual pure preparation remains separately bound after Core collection")
 for key,row in expected_rows.items():
  need(pin(read(row["path"],row))==ident(row),"all complete construction controls and inputs unchanged")
 receipt=put(Path(out)/"CORE_GROUP_RECEIPT.json",core_task.receipt)
 read(record["refusals"]["path"],record["refusals"])
 for role,row in bound["rows"].items():
  need(pin(read(row["path"],row))==MODULES[role],"all parent modules unchanged after original collection")
 return result,projection,receipt
