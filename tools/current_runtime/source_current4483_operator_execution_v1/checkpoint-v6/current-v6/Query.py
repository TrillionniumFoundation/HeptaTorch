#!/usr/bin/env python3
"""Run unchanged reference147 Query populations in one current917d SOURCE child.

The two complete read-primitive bodies have a separately executed, full-domain
word/address/first-trap proof. The original four groups, whole SSA main, fixtures,
result validators, wait4/EOF and cleanup remain the fixed reference programs.
This bridge adds no process, resource allowance, Core grant or SOURCE admission.
"""
from __future__ import annotations
import copy,hashlib,json,os,resource,sys,time,types
from pathlib import Path
UNIT="heptatorch-current4483-source-7d8a-v6.service"
RP="tools/current_runtime/source/runtime.hepta"
GROUPS=(("source82","source82",82),("client14","client14",14),
        ("canonical_client14","canonical-client14",14))
RESOURCE={"timeout_seconds":180,"memory_max_bytes":2147483648}
CURRENT={"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"}
REFERENCE={"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"}
CLOSURE={"bytes":6509131,"sha256":"c3ad7a605295bc31804e8074c27d70823794395cec1474b5c17d5b22e4bc2e80"}
WORD_INPUT={"bytes":6191,"sha256":"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13"}
WORD_PROOF={"bytes":230857,"sha256":"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe"}
TARGET="native_f32_graph_external_owner_r46_v1"
TARGET_PIN={"bytes":13750,"sha256":"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6"}
CONTROLS={
 "Query":{"bytes":350558,"sha256":"63a4be4e30ffc8842aff50ca078941efdfc82c3792db172c5c89d21d4d2c838f"},
 "Task":{"bytes":26639,"sha256":"c46ffaeddd74ed49d44a79fe8bbe028bcafd9eab06d76ad1e5761037a90ee55d"},
 "IO":{"bytes":56017,"sha256":"9749cf839a58f8986355f2e9e39aa6f54d5cb216b9a462954c67bcba7f51b7bf"},
 "Closure":{"bytes":9475,"sha256":"5ccd37ffe2e0ecf0ece168f54fb481e7bebec3ce8a75ab8abe0c8f4133ee5993"},
 "Primitive":{"bytes":31054,"sha256":"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614"},
 "Builder":{"bytes":18797,"sha256":"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"},
 "PhysicalGate":{"bytes":62105,"sha256":"e79b397f376f2d0b658992615606cc0a9f88423ab89521356bf0859e5deeda7a"}}
PROOF_INPUTS={"closure":CLOSURE,"word_input":WORD_INPUT,"word_proof":WORD_PROOF}
ADDED=["adam_scalar65_66_67_shared_ua_entry_v1","purescalar_argument_v1",
 "purescalar_command_v1","purescalar_complex_default_v1",
 "purescalar_default_command_value_v1","purescalar_default_get_v1",
 "purescalar_default_header_valid_v1","purescalar_default_set_v1",
 "purescalar_pair_v1","purescalar_promote_skip_undefined_v1",
 "purescalar_reply_matches_v1","purescalar_type_v1","purescalar_value_v1"]
CURRENT_COUNTS={"functions":4483,"blocks":44388,"instructions":210013,
 "external_calls":26550,"unit_count":64,"unit_function_instances":4513}
REFERENCE_COUNTS={"functions":4470,"blocks":44441,"instructions":210404}
POPULATION={"seven_controls":1302,"seven_mutations":8,"unroll_controls":202,
 "unroll_mutations":5,"loop_concrete_controls":2304,"loop_mutations":6,
 "directory_controls":338,"directory_successful":192,"directory_trapping":146,
 "directory_mutations":6}
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"complete immutable bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(items):
 result={}
 for name,value in items:need(name not in result,"unique JSON key");result[name]=value
 return result
def parse(raw):
 return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda value:need(False,"finite JSON"))
def normalized(value):
 need(type(value)is str and value and "\x00"not in value,"explicit path text")
 p=Path(value)
 need(p.is_absolute()and str(p)==value and not value.startswith("//")
      and ".."not in p.parts and "."not in p.parts,"normalized absolute path")
 return p
def fixed_row(row,want=None):
 need(type(row)is dict and set(row)=={"path","bytes","sha256"}
      and type(row["bytes"])is int and row["bytes"]>=0
      and type(row["sha256"])is str and len(row["sha256"])==64
      and all(c in"0123456789abcdef"for c in row["sha256"]),"one exact full input row")
 normalized(row["path"])
 if want is not None:need(ident(row)==want,"exact original full-byte identity")
 return dict(row)
def module(raw,name,path):
 # The original primitive checker declares dataclasses; register the actual module.
 import sys
 need(name not in sys.modules,"one isolated complete module name")
 value=types.ModuleType(name);value.__file__=str(path);sys.modules[name]=value
 try:exec(compile(raw,str(path),"exec"),value.__dict__)
 except BaseException:
  del sys.modules[name];raise
 return value
def bind(rows,own_row,read):
 need(type(rows)is dict and set(rows)==set(CONTROLS),"all seven complete current/reference controls")
 own=fixed_row(own_row)
 need(own["path"]==str(Path(__file__).absolute())and read(own["path"],own)==Path(__file__).read_bytes(),
      "actual complete executed bridge module")
 loaded={};bound={}
 for role,want in CONTROLS.items():
  row=fixed_row(rows[role],want);raw=read(row["path"],row)
  need(pin(raw)==want,"whole fixed control "+role)
  loaded[role]=module(raw,"_source4483_query_bridge_"+role,row["path"]);bound[role]=row
 need(loaded["Query"].K["unit"]==UNIT and loaded["IO"].QUERY_PIN==CONTROLS["Query"]
      and loaded["PhysicalGate"].SOURCE_PARENT_UNIT==UNIT,
      "one explicit new SOURCE identity without old qualification")
 need(loaded["Query"].K["runtime_after"]==REFERENCE
      and loaded["Builder"].LIMITS==loaded["PhysicalGate"].LIMITS,
      "original147 modeled source and all fourteen original physical limits")
 return dict(modules=loaded,rows=bound,own=own)

def profile(Task,source_start_ns):
 need(type(source_start_ns)is int and 0<source_start_ns<=time.monotonic_ns(),
      "actual original SOURCE monotonic origin")
 cg=Task.source_cgroup()
 need(UNIT in cg["path"]and cg["memory_max"].strip()=="2147483648"
      and cg["cpu_limits"]==[180,180]and cg["address_space_limits"]==[2147483648,2147483648],
      "same already supervised total180s/2GiB process; no new allowance")
 need(time.monotonic_ns()-source_start_ns<180000000000,"original total inner wall bound")
 return dict(pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),cgroup=cg)

def validate_relation(value):
 need(type(value)is dict and value["schema"]=="heptatorch.current4483.reference147.complete-query-closure-source-relation.v1"
      and value["original"]==REFERENCE and value["current"]==CURRENT,
      "complete independent original/current Query relation")
 need(value["original_counts"]==REFERENCE_COUNTS
      and value["current_counts"]=={k:CURRENT_COUNTS[k]for k in REFERENCE_COUNTS},
      "entire distinct runtime populations")
 before,after=value["original_closure"],value["current_closure"]
 need(type(before)is list and before==sorted(set(before))and len(before)==395
      and before==after and value["whole_closure_membership_equal"]is True
      and TARGET in before,"all395 reachable source functions, no new unbound callee")
 need(value["changed_in_Query_closure"]==["getw","so_uget"]and value["changed_ABI"]==[]
      and value["added_functions"]==ADDED and not(set(ADDED)&set(before)),
      "only two changed Query primitives; thirteen additions stay outside closure")
 body_rows=value["all4470_original_body_rows"]
 need(type(body_rows)is list and len(body_rows)==4470
      and [r["function"]for r in body_rows]==sorted({r["function"]for r in body_rows})
      and all(r["ABI_equal"]is True for r in body_rows),"all4470 original ABIs retained")
 changed=[r["function"]for r in body_rows if r["before"]!=r["after"]]
 need(changed==value["changed_bodies"]and len(changed)==11
      and all(r["body_equal"]is(r["before"]==r["after"])for r in body_rows),
      "all original changed/unchanged whole body identities")
 rows=value["complete_closure_rows"]
 need(type(rows)is list and [r["function"]for r in rows]==before,"entire ordered395 body census")
 by_name={r["function"]:r for r in rows};global_rows={r["function"]:r for r in body_rows}
 for row in rows:
  name=row["function"]
  need(row["in_original_closure"]is True and row["in_current_closure"]is True
       and row["ABI_equal"]is True and row["before"]["ABI"]==row["after"]["ABI"],
       "each complete actual source body has the same ABI")
  for side in("before","after"):
   body=row[side]["whole_utf8"].encode()
   need(pin(body)==ident(row[side])==global_rows[name][side],"whole complete closure body bytes")
  same=row["before"]["whole_utf8"]==row["after"]["whole_utf8"]
  need(row["whole_body_equal"]is same
       and same is(name not in("getw","so_uget")),"all393 other bodies are byte exact")
  if same:
   need(row["ordered_calls_equal"]is True
        and row["before"]["ordered_calls"]==row["after"]["ordered_calls"],"all unchanged ordered calls")
 need(ident(by_name[TARGET]["before"])==ident(by_name[TARGET]["after"])==TARGET_PIN,
      "same whole target modeled by the unchanged reference147 SSA main")
 need(value["source_only"]is True and value["semantic_equivalence_proven"]is False
      and value["original_Query_models_executed"]is False
      and value["Core_gate_grant_issued"]is False and value["full_SOURCE_admission"]is None
      and value["newer_6e6_or_where_empty_source_inherited"]is False,
      "source construction record cannot itself grant model or newer-source qualification")
 return by_name

def reread(bound,proof_rows,current_groups,after_rows,read):
 for role,row in bound["rows"].items():
  need(pin(read(row["path"],row))==CONTROLS[role],"every complete bridge dependency unchanged")
 need(pin(read(bound["own"]["path"],bound["own"]))==ident(bound["own"]),"complete executed bridge unchanged")
 for role,want in PROOF_INPUTS.items():
  row=fixed_row(proof_rows[role],want);need(pin(read(row["path"],row))==want,"complete fixed proof input unchanged")
 need(set(current_groups)==set(after_rows)=={g for g,d,n in GROUPS},"complete source group names")
 for group,directory,count in GROUPS:
  need(len(current_groups[group])==len(after_rows[group])==count
       and set(current_groups[group])==set(after_rows[group]),"whole physical source group")
  for name,raw in current_groups[group].items():
   row=fixed_row(after_rows[group][name],pin(raw))
   need(read(row["path"],row)==raw,"every independently written current source member unchanged")

def pack_exact_primitive_proof(path,theorem,primitive,put,read):
 """Preserve the original theorem's canonical bytes through the two-field wire."""
 import zlib
 raw=primitive.canonical(theorem)
 need(pin(raw)==WORD_PROOF and 0<len(raw)<=134217728,
      "entire fixed original canonical primitive proof and original128MiB bound")
 data=zlib.compress(raw,1);z=zlib.decompressobj();back=z.decompress(data,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and back==raw,
      "complete canonical primitive proof compression inverse")
 row=dict(compressed=put(path,data),decoded=pin(raw))
 need(unpack_full(row,read)==raw,"original packed reader restores all canonical proof bytes")
 return row

def prepare_relation(bound,proof_rows,fresh_args,current_groups,after_rows,reference_groups,
                     source_output,source_start_ns,read,put,packed):
 """Executed inside the one original Query child, before either unchanged model layer."""
 Task=bound["modules"]["Task"];B=bound["modules"]["Builder"]
 C=bound["modules"]["Closure"];E=bound["modules"]["Primitive"];G=bound["modules"]["PhysicalGate"]
 started=profile(Task,source_start_ns)
 need(type(proof_rows)is dict and set(proof_rows)==set(PROOF_INPUTS),"all three exact whole proof inputs")
 reread(bound,proof_rows,current_groups,after_rows,read)
 current=current_groups["source82"][RP];reference=reference_groups["source82"][RP]
 need(pin(current)==CURRENT and pin(reference)==REFERENCE,"actual full new and separately modeled reference runtimes")
 proof_raw={name:read(fixed_row(row,PROOF_INPUTS[name])["path"],row)for name,row in proof_rows.items()}
 relation=C.compare(B,reference,current)
 need(C.enc(relation)==proof_raw["closure"]and pin(proof_raw["closure"])==CLOSURE,
      "actual full runtime parse, all4470 ABI rows and every395 complete body recomputed")
 closure_rows=validate_relation(relation)
 sources=E.verify_pins(E.loads(proof_raw["word_input"]))
 for name in("getw","so_uget"):
  need(closure_rows[name]["before"]["whole_utf8"]==sources["old_"+name]
       and closure_rows[name]["after"]["whole_utf8"]==sources["new_"+name],
       "the theorem consumes these exact complete runtime bodies")
 theorem=E.build_proof(sources)
 need(E.canonical(theorem)==proof_raw["word_proof"]and pin(proof_raw["word_proof"])==WORD_PROOF,
      "entire actual symbolic proof, fourteen semantic mutants and unpinned positive control")
 need(len(theorem["semantic_mutants"])==14 and set(theorem["equivalences"])=={"getw","so_uget"}
      and theorem["original_VM_or_fixture_rewritten"]is False
      and theorem["model"]["resource_and_stack_exhaustion_equivalence_claimed"]is False
      and theorem["model"]["allocation_failure_equivalence_claimed"]is False
      and theorem["model"]["internal_instruction_or_call_count_equivalence_claimed"]is False,
      "original primitive proof retains its exact observation and resource scope")
 for name in("repo","candidate_package","parent_package","origin_root","reader_report","controls","output"):
  setattr(fresh_args,name,G.absolute(getattr(fresh_args,name)))
 G.same_head(fresh_args.repo,fresh_args.head)
 controls={name:G.whole(fresh_args.controls/name,row)for name,row in G.CONTROL_PINS.items()}
 actual,physical_profile,origin_reader,fresh=G.bind_fresh(fresh_args,controls)
 bound_sources=[]
 for group,directory,count in GROUPS:
  for name in sorted(current_groups[group]):
   key=directory+"/"+name;row=after_rows[group][name]
   output_path=G.relative(Path(source_output)/"candidate"/directory,name)
   need(row["path"]==str(output_path)and current_groups[group][name]==actual[key],
        "actual110 written source equals independently observed113 production input")
   need(G.whole(output_path,row)==current_groups[group][name],
        "entire distinct current Query output entity")
   source_path=G.relative(fresh_args.candidate_package,key)
   bound_sources.append(dict(group=group,name=name,output=fixed_row(row),
      output_entity=copy.deepcopy(G.WATCH[str(output_path)]),
      production_input=copy.deepcopy(G.WATCH[str(source_path)])))
 need(len(bound_sources)==110 and len({r["output"]["path"]for r in bound_sources})==110,
      "all110 complete distinct source entities; no old inode inheritance")
 for observation in list(G.WATCH.values()):
  G.whole(Path(observation["path"]),observation)
 G.same_head(fresh_args.repo,fresh_args.head)
 out=Path(source_output)/"current4483-query-binding"
 closure=packed(out/"COMPLETE_CURRENT_REFERENCE395_SOURCE_RELATION.json.zlib",relation)
 words=pack_exact_primitive_proof(out/"COMPLETE_TWO_PRIMITIVE_SYMBOLIC_PROOF.json.zlib",theorem,E,put,read)
 need(closure["decoded"]==CLOSURE and words["decoded"]==WORD_PROOF,"complete actual relation and theorem outputs")
 inputs=put(out/"COMPLETE_CURRENT110_AND_FRESH113_BINDINGS.json",dict(
  schema="heptatorch.current4483.query.physical-inputs.v1",current_runtime=CURRENT,
  reference_runtime=REFERENCE,all110=bound_sources,fresh_origin=fresh,
  all113_original_input_entities_reobserved=True,all110_current_written_entities_reobserved=True,
  original14_limits=physical_profile["original14_limits"],fresh_reader_status=origin_reader["status"],
  physical_current64_gate_executed=False,Core_gate_grant_issued=False,full_SOURCE_admission=None))
 reread(bound,proof_rows,current_groups,after_rows,read)
 need(profile(Task,source_start_ns)==started,"same actual Query child throughout pure source and primitive checks")
 # Retain only compact pins and per-body metadata during the heavy original models.
 global_rows={r["function"]:r for r in relation["all4470_original_body_rows"]}
 compact={name:dict(before=row["before"],after=row["after"],body_equal=row["body_equal"],
                    ABI_equal=row["ABI_equal"])for name,row in global_rows.items()}
 return dict(closure=closure,words=words,inputs=inputs,complete_original_body_rows=compact,
             proof_rows=copy.deepcopy(proof_rows),before=started,
             source_total_start_ns=source_start_ns,original14_limits=copy.deepcopy(G.LIMITS))

def legacy_join(prepared,result,Q,Task,page_cursor,expected_pid,expected_cgroup):
 original,current=Task.checked_page_cursor_layers(result,REFERENCE,page_cursor,expected_pid,expected_cgroup)
 need(original["status"]=="PASS_ALL_ORIGINAL_QUERY_AND_SEVEN_POPULATIONS"
      and all(original[name]==count for name,count in POPULATION.items()),
      "all four original populations actually completed without reductions")
 need(current["full_original_four_groups_reexecuted"]is True
      and current["query_full_current_body_modeled"]is True
      and current["full_function_cases"]==67 and current["all_descriptors"]==65535
      and current["page_tails"]==256 and current["semantic_negative_controls"]==6,
      "original whole SSA main and all67/65535/256/6 actual cases")
 complete=original["all_actual_model_bodies_and_ABI_exact"]
 need(type(complete)is dict and TARGET in complete,"complete actual original Query model dependency set")
 rows=[]
 for name,row in sorted(complete.items()):
  need(name in prepared["complete_original_body_rows"],"all actual original model dependencies have a current body")
  meta=prepared["complete_original_body_rows"][name];raw=row["whole_utf8"].encode()
  need(pin(raw)==row["physical"]==row["reference"],"whole original executed dependency body")
  if name==TARGET:
   need(pin(raw)==Q.K["before"]and meta["before"]==meta["after"]==TARGET_PIN,
        "exact original full target inverse still precedes current whole SSA")
   relation="same full target after unchanged original twelve-step inverse and whole SSA"
  else:
   need(meta["before"]==pin(raw)and meta["ABI_equal"]is True,
        "actual legacy model dependency equals the separately modeled reference147 body")
   if name in("getw","so_uget"):
    need(meta["body_equal"]is False,"both changed primitive bodies retained explicitly")
    relation="whole source-owned address/word/first-trap theorem"
   else:
    need(meta["body_equal"]is True and meta["before"]==meta["after"],
         "every other actual model dependency is whole-byte identical")
    relation="whole-body-and-ABI-identical"
  rows.append(dict(function=name,original_model=pin(raw),reference147=meta["before"],
                   current4483=meta["after"],relation=relation))
 model=current["model"]
 need(model["byte_reader_comparisons"]==822 and model["inline_dptr_comparisons"]==117
      and model["original_38652_byte_VM_case_frontier_mutant_prefix_unchanged"]is True
      and model["only_three_source_identity_assertions_changed"]is True
      and model["original_model_identity_edits"]==3 and model["external_model_result_reused"]is False,
      "all original source identities, whole VM prefix, helper controls and actual execution")
 return rows

def finish_relation(bound,prepared,proof_rows,current_groups,after_rows,reference_groups,
                    result,page_cursor,source_output,read,put,packed):
 Task=bound["modules"]["Task"];Q=bound["modules"]["Query"];G=bound["modules"]["PhysicalGate"]
 now=profile(Task,prepared["source_total_start_ns"])
 need(now==prepared["before"],"same actual Query child before/after both original model layers")
 need(pin(current_groups["source82"][RP])==CURRENT
      and pin(reference_groups["source82"][RP])==REFERENCE,"distinct whole source endpoints unchanged")
 joined=legacy_join(prepared,result,Q,Task,page_cursor,now["pid"],now["cgroup"])
 reread(bound,proof_rows,current_groups,after_rows,read)
 for observation in list(G.WATCH.values()):
  G.whole(Path(observation["path"]),observation)
 out=Path(source_output)/"current4483-query-binding"
 role_rows=copy.deepcopy(bound["rows"])
 original_result=put(out/"REFERENCE147_COMPLETE_QUERY_RESULT.json",enc(result))
 summary=dict(schema="heptatorch.current4483.actual-reference147-query-and-complete-source-bridge.v1",
  status="PASS_CURRENT4483_BOUND_FOUR_QUERY_GROUPS_AND_WHOLE_SSA",
  controller=bound["own"],complete_controls=role_rows,proof_inputs=copy.deepcopy(proof_rows),
  source_invocation=prepared["source_invocation"],
  current_physical_runtime=CURRENT,actual_model_runtime=REFERENCE,
  actual_original_result=original_result,complete395_source_relation=prepared["closure"],
  actual_two_primitive_proof=prepared["words"],all110_and_fresh113_bindings=prepared["inputs"],
  complete_actual_original_model_body_join=joined,
  complete_target=TARGET_PIN,complete_closed_call_functions=395,unchanged_whole_callee_bodies=393,
  changed_whole_callee_bodies=["getw","so_uget"],full_original_population=dict(POPULATION),
  whole_SSA_population=dict(cases=67,descriptors=65535,page_tails=256,semantic_mutants=6,
                           byte_readers=822,inline_dptr=117),
  original_reference_model_main_executed_in_this_Query_child=True,
  all_original_Query_and_SSA_algorithms_and_fixtures_unchanged=True,
  actual_original_23_read_IO_proof_required=True,
  source_owned_symbolic_proof_executed_in_this_Query_child=True,
  original_four_group_cut_scopes_preserved=True,full_Owner_lifecycle_scope_promoted=False,
  actual_model_source_is_reference147=True,current_source_bound_by_full_body_and_two_primitive_theorem=True,
  first_trap_and_sequential_buffer_observations_preserved=True,
  internal_instruction_or_call_count_equivalence_claimed=False,
  allocation_or_stack_or_resource_exhaustion_equivalence_claimed=False,
  original14_limits=prepared["original14_limits"],outer_SOURCE_resource=RESOURCE,
  new_process_or_resource_allowance=False,source_total_start_ns=prepared["source_total_start_ns"],
  initial_process=prepared["before"],final_process=now,physical_current64_gate_still_required=True,
  Core_gate_grant_issued=False,Core_models_started=False,native_executed=False,
  full_SOURCE_admission=None,newer_source_identity_inherited=False)
 row=put(out/"REPORT.json",summary)
 # The original QueryTask subsequently writes and validates the same complete result.
 return row

def unpack_full(row,read):
 import zlib
 need(type(row)is dict and set(row)=={"compressed","decoded"},"original two-field packed contract")
 want=row["decoded"];need(type(want["bytes"])is int and 0<want["bytes"]<=134217728,
                          "original128MiB decoded bound")
 raw=read(row["compressed"]["path"],row["compressed"]);z=zlib.decompressobj()
 decoded=z.decompress(raw,want["bytes"]+1)
 need(len(decoded)<=want["bytes"]and not z.unconsumed_tail,"bounded complete original packed bytes")
 decoded+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==want,
      "one entire packed stream, no trailing data or incomplete EOF")
 return decoded

class CurrentQueryHandle:
 """Delegate the existing real child lifecycle; validate its one added current sidecar."""
 def __init__(self,task,bound,proof_rows,current_groups,after_rows,reference_groups,
              fresh_args,input_row,input_raw,source_output,source_start_ns,read,put):
  self.original=task;self.bound=bound;self.proof_rows=proof_rows
  self.current_groups=current_groups;self.after_rows=after_rows;self.reference_groups=reference_groups
  self.fresh_args=fresh_args;self.input_row=input_row;self.input_raw=input_raw
  self.output=Path(source_output);self.source_start_ns=source_start_ns;self.read=read;self.put=put
  self.receipt=None;self.current_report=None;self.current_report_row=None
 @property
 def collected(self):return self.original.collected
 def cleanup(self):return self.original.cleanup()
 def complete(self):
  original=self.original;bound=self.bound;read=self.read
  result=original.complete()
  current=result["current_page_cursor"]
  need("current4483_source_bridge"in current,"actual old child result anchors its full current-source report")
  bridge_row=fixed_row(current["current4483_source_bridge"])
  need(bridge_row["path"]==str(self.output/"current4483-query-binding"/"REPORT.json"),
       "one exact complete current-source result path")
  report=parse(read(bridge_row["path"],bridge_row))
  need(report["schema"]=="heptatorch.current4483.actual-reference147-query-and-complete-source-bridge.v1"
       and report["status"]=="PASS_CURRENT4483_BOUND_FOUR_QUERY_GROUPS_AND_WHOLE_SSA"
       and report["controller"]==bound["own"]and report["complete_controls"]==bound["rows"]
       and report["proof_inputs"]==self.proof_rows and report["source_invocation"]==self.input_row,
       "whole actual current/source control and fixed input join")
  need(read(self.input_row["path"],self.input_row)==self.input_raw,"complete real fork invocation unchanged")
  need(report["current_physical_runtime"]==CURRENT and report["actual_model_runtime"]==REFERENCE
       and report["complete_target"]==TARGET_PIN and report["complete_closed_call_functions"]==395
       and report["unchanged_whole_callee_bodies"]==393
       and report["changed_whole_callee_bodies"]==["getw","so_uget"],
       "fixed exact current/reference source and complete Query closure")
  need(report["initial_process"]==report["final_process"]
       and report["initial_process"]["pid"]==original.pid
       and report["initial_process"]["ppid"]==original.parent_pid
       and report["initial_process"]["cgroup"]==original.cg
       and report["source_total_start_ns"]==self.source_start_ns
       and report["outer_SOURCE_resource"]==RESOURCE,"actual same-child and original total-budget identity")
  for name in("original_reference_model_main_executed_in_this_Query_child",
              "all_original_Query_and_SSA_algorithms_and_fixtures_unchanged",
              "actual_original_23_read_IO_proof_required",
              "source_owned_symbolic_proof_executed_in_this_Query_child",
              "original_four_group_cut_scopes_preserved","actual_model_source_is_reference147",
              "current_source_bound_by_full_body_and_two_primitive_theorem",
              "first_trap_and_sequential_buffer_observations_preserved",
              "physical_current64_gate_still_required"):
   need(report[name]is True,"complete actual true predicate "+name)
  for name in("full_Owner_lifecycle_scope_promoted","internal_instruction_or_call_count_equivalence_claimed",
              "allocation_or_stack_or_resource_exhaustion_equivalence_claimed",
              "new_process_or_resource_allowance","Core_gate_grant_issued","Core_models_started",
              "native_executed","newer_source_identity_inherited"):
   need(report[name]is False,"complete retained scope boundary "+name)
  need(report["full_SOURCE_admission"]is None and report["full_original_population"]==POPULATION
       and report["whole_SSA_population"]==dict(cases=67,descriptors=65535,page_tails=256,
             semantic_mutants=6,byte_readers=822,inline_dptr=117),"all whole original populations and null SOURCE grant")
  unextended=dict(result);unextended["current_page_cursor"]=dict(current)
  del unextended["current_page_cursor"]["current4483_source_bridge"]
  reference_row=fixed_row(report["actual_original_result"])
  need(reference_row["path"]==str(self.output/"current4483-query-binding"/"REFERENCE147_COMPLETE_QUERY_RESULT.json")
       and read(reference_row["path"],reference_row)==enc(unextended),
       "entire original returned result unchanged except one explicitly added report pointer")
  closure_raw=unpack_full(report["complete395_source_relation"],read)
  word_raw=unpack_full(report["actual_two_primitive_proof"],read)
  need(pin(closure_raw)==CLOSURE and pin(word_raw)==WORD_PROOF
       and closure_raw==read(self.proof_rows["closure"]["path"],self.proof_rows["closure"])
       and word_raw==read(self.proof_rows["word_proof"]["path"],self.proof_rows["word_proof"]),
       "both complete actual source theorem records, same full pinned bytes")
  relation=parse(closure_raw);validate_relation(relation)
  compact={r["function"]:r for r in relation["all4470_original_body_rows"]}
  need(legacy_join(dict(complete_original_body_rows=compact),unextended,bound["modules"]["Query"],
        bound["modules"]["Task"],original.q["page_cursor"],original.pid,original.cg)
       ==report["complete_actual_original_model_body_join"],"complete parent recomputation of all original modeled body relations")
  G=bound["modules"]["PhysicalGate"]
  need(report["original14_limits"]==G.LIMITS,"all fourteen original source limits")
  controls={name:G.whole(self.fresh_args.controls/name,row)for name,row in G.CONTROL_PINS.items()}
  actual,_,_,fresh=G.bind_fresh(self.fresh_args,controls)
  physical_row=fixed_row(report["all110_and_fresh113_bindings"])
  need(physical_row["path"]==str(self.output/"current4483-query-binding"/"COMPLETE_CURRENT110_AND_FRESH113_BINDINGS.json"),
       "complete source input proof has its fixed output role")
  physical=parse(read(physical_row["path"],physical_row))
  need(physical["schema"]=="heptatorch.current4483.query.physical-inputs.v1"
       and physical["current_runtime"]==CURRENT and physical["reference_runtime"]==REFERENCE
       and physical["fresh_origin"]==fresh and len(physical["all110"])==110
       and physical["original14_limits"]==G.LIMITS
       and physical["fresh_reader_status"]=="PASS_INDEPENDENT_COMPLETE_FRESH_ORIGIN_AND113_ACTIVE_INPUTS"
       and physical["all113_original_input_entities_reobserved"]is True
       and physical["all110_current_written_entities_reobserved"]is True
       and physical["physical_current64_gate_executed"]is False
       and physical["Core_gate_grant_issued"]is False and physical["full_SOURCE_admission"]is None,
       "original113 source lineage and separately written110 entities, no physical gate inheritance")
  seen=set()
  for row in physical["all110"]:
   group,name=row["group"],row["name"];need((group,name)not in seen,"unique current source binding")
   seen.add((group,name));output=self.after_rows[group][name]
   need(row["output"]==output and G.whole(output["path"],output)==self.current_groups[group][name]
        and G.WATCH[output["path"]]==row["output_entity"],"same whole actual SOURCE output entity")
   source=row["production_input"];G.whole(source["path"],source)
   need(G.WATCH[source["path"]]==source,"same original fresh production input entity")
   directory=next(d for g,d,n in GROUPS if g==group)
   need(source["path"]==str(G.relative(self.fresh_args.candidate_package,directory+"/"+name))
        and actual[directory+"/"+name]==self.current_groups[group][name],"whole current/fresh source-role equality")
  need(seen=={(g,n)for g,d,c in GROUPS for n in self.current_groups[g]},"entire110 exact source member set")
  reread(bound,self.proof_rows,self.current_groups,self.after_rows,read)
  need(profile(bound["modules"]["Task"],self.source_start_ns)["cgroup"]==original.cg,
       "same original parent aggregate after actual Query collection")
  self.receipt=original.receipt;self.current_report=report;self.current_report_row=bridge_row
  return result

def observe_query_virtual_memory(phase,Task,source_output,source_start_ns,put):
 """Side-only actual virtual/resident maps; no model or admission predicate is replaced."""
 need(phase in("parent_before_original_query_fork","child_before_current_source_relation",
               "child_after_current_source_relation","child_original_query_failed",
               "child_original_query_complete"),"fixed allocator observation")
 need(os.environ.get("MALLOC_ARENA_MAX")=="1","explicit one-arena startup configuration")
 raw_status=Path("/proc/self/status").read_text()
 raw_maps=Path("/proc/self/maps").read_text()
 fields={}
 for line in raw_status.splitlines():
  if ":"in line:
   name,value=line.split(":",1)
   if name in("VmPeak","VmSize","VmRSS","VmData","VmStk","Threads"):
    need(name not in fields,"unique actual process memory field");fields[name]=value.strip()
 need(set(fields)=={"VmPeak","VmSize","VmRSS","VmData","VmStk","Threads"},"complete actual process memory fields")
 cg=Task.source_cgroup()
 row=dict(schema="heptatorch.current4483.query.actual-virtual-memory.v1",phase=phase,
  source_elapsed_ns=time.monotonic_ns()-source_start_ns,pid=os.getpid(),ppid=os.getppid(),
  allocator_environment={"MALLOC_ARENA_MAX":os.environ.get("MALLOC_ARENA_MAX")},
  fields=fields,complete_proc_status=raw_status,complete_proc_maps=raw_maps,
  original_cgroup=cg,actual_cgroup_memory=Task.source_memory(cg),
  original_resource=RESOURCE,diagnostic_only=True,original_six_memory_observations_replaced=False,
  model_result_inferred=False,full_SOURCE_admission=None)
 return put(Path(source_output)/"query-virtual-memory"/(phase+".json"),row)

def start_current_query(bound,proof_rows,fresh_args,current_groups,after_rows,
                        C,reference_context,reference_joint,reference_groups,reference_parsed,
                        reference_physical_context,reference_after_rows,reference_child_context,
                        query_fixed,query_root,reference_endpoint,page_inputs,AIIO,
                        source_output,source_start_ns,source_control,read,put,packed,mark):
 """One original QueryGroupTask fork, unchanged reference call and exact added join."""
 Q=bound["modules"]["Query"];Task=bound["modules"]["Task"];G=bound["modules"]["PhysicalGate"]
 initial=profile(Task,source_start_ns)
 need(type(AIIO)is bound["modules"]["IO"].AliasIO
      and AIIO.settings["original_query"]==bound["rows"]["Query"]
      and AIIO.settings["current_endpoint"]==reference_endpoint,
      "actual exact IO class and fixed separately modeled original147 endpoint")
 need(reference_physical_context["after"]==reference_groups
      and reference_physical_context["ci_source_endpoint"]["endpoint"]==reference_endpoint
      and pin(reference_groups["source82"][RP])==REFERENCE
      and pin(current_groups["source82"][RP])==CURRENT,
      "old physical context retained; fixed917d source has an independent identity")
 need(len(query_fixed)==163 and set(reference_child_context)=={"parent","counts"},
      "all163 original Query inputs and unchanged child-context role")
 need(page_inputs["integration"]==bound["rows"]["Query"],"one explicit whole original Query controller with new unit only")
 source_control=fixed_row(source_control)
 need(pin(read(source_control["path"],source_control))==ident(source_control),
      "actual full current SOURCE entry control")
 need(type(proof_rows)is dict and set(proof_rows)==set(PROOF_INPUTS),"all exact source theorem roles")
 reread(bound,proof_rows,current_groups,after_rows,read)
 for name in("repo","candidate_package","parent_package","origin_root","reader_report","controls","output"):
  setattr(fresh_args,name,G.absolute(getattr(fresh_args,name)))
 source_output=normalized(str(source_output))
 need(fresh_args.output==source_output/"physical-current64","same later actual physical gate output role")
 invocation=dict(schema="heptatorch.current4483.source-query-complete-invocation.v1",
  source=source_control,controller=bound["own"],controls=copy.deepcopy(bound["rows"]),
  proof_inputs=copy.deepcopy(proof_rows),current_source110=copy.deepcopy(after_rows),
  current_runtime=CURRENT,reference_runtime=REFERENCE,reference_endpoint=copy.deepcopy(reference_endpoint),
  reference_page_inputs=copy.deepcopy(page_inputs),reference_source110=copy.deepcopy(reference_after_rows),
  current_fresh_origin_parameters={name:str(getattr(fresh_args,name))for name in
    ("repo","candidate_package","parent_package","origin_root","reader_report","controls","output")},
  head=fresh_args.head,reader_report_bytes=fresh_args.reader_report_bytes,
  reader_report_sha256=fresh_args.reader_report_sha256,source_start_ns=source_start_ns,
  original_resource=RESOURCE,original_parent=initial,Core_gate_grant_issued=False,
  native_executed=False,full_SOURCE_admission=None)
 raw=enc(invocation)
 input_row=put(source_output/"current4483-query-binding"/"SOURCE_INVOCATION.json",raw)
 page_cursor=dict(current_endpoint=reference_endpoint,page_inputs=page_inputs)
 AIIO.bind_current_query_context(reference_physical_context)
 def work(child_mark):
  need(read(input_row["path"],input_row)==raw,"complete original fork invocation before source binding")
  observe_query_virtual_memory("child_before_current_source_relation",Task,source_output,source_start_ns,put)
  prepared=prepare_relation(bound,proof_rows,fresh_args,current_groups,after_rows,reference_groups,
                            source_output,source_start_ns,read,put,packed)
  prepared["source_invocation"]=input_row
  observe_query_virtual_memory("child_after_current_source_relation",Task,source_output,source_start_ns,put)
  try:
   with AIIO.query_scope(Q,read(bound["rows"]["Query"]["path"],bound["rows"]["Query"]),
                        bound["rows"]["Query"],reference_physical_context)as io_scope:
    result=Q.replay(C,reference_context,reference_joint,query_fixed,query_root,
                   source_output/"query-models",read,put,packed,child_mark,
                   reference_endpoint,reference_groups,reference_parsed,page_inputs,
                   reference_physical_context)
  except BaseException:
   try:observe_query_virtual_memory("child_original_query_failed",Task,source_output,source_start_ns,put)
   except BaseException as diagnostic_error:
    print(json.dumps(dict(query_memory_observation_error=type(diagnostic_error).__name__)),file=sys.stderr,flush=True)
   raise
  observe_query_virtual_memory("child_original_query_complete",Task,source_output,source_start_ns,put)
  put(source_output/"AI_QUERY_IO.json",io_scope.report())
  sidecar=finish_relation(bound,prepared,proof_rows,current_groups,after_rows,reference_groups,
                         result,page_cursor,source_output,read,put,packed)
  need("current4483_source_bridge"not in result["current_page_cursor"],
       "one new explicit source-binding field without replacing any original result")
  extended=dict(result);extended["current_page_cursor"]=dict(result["current_page_cursor"])
  extended["current_page_cursor"]["current4483_source_bridge"]=sidecar
  need(read(input_row["path"],input_row)==raw
       and pin(read(source_control["path"],source_control))==ident(source_control),
       "entire invocation and fixed full source unchanged before original terminal checks")
  return extended
 observe_query_virtual_memory("parent_before_original_query_fork",Task,source_output,source_start_ns,put)
 import gc
 gc.freeze()
 task=Task.QueryGroupTask(work,reference_child_context,reference_groups["source82"][RP],
        reference_after_rows,query_fixed,query_root,source_output,read,put,mark,page_cursor=page_cursor)
 return CurrentQueryHandle(task,bound,proof_rows,current_groups,after_rows,reference_groups,
              fresh_args,input_row,raw,source_output,source_start_ns,read,put)
