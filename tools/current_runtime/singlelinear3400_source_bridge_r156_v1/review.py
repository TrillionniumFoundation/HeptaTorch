"""Pure source execution of the b753 bridge with complete old observer-source inverses."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
ATTEMPTS={}
def audit(event,args):
 if event.startswith(("socket.","subprocess.","os.exec","os.spawn")) or event in ("os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","ctypes.dlopen") or (event=="import" and str(args[0]).split(".")[0]=="torch"):
  ATTEMPTS[event]=ATTEMPTS.get(event,0)+1
  raise RuntimeError("this independent source bridge review forbids runtime, network and process execution")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,wanted=None):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"whole ordinary source input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source input")
 need(wanted is None or pin(raw)==wanted,"whole exact source pin: "+str(path))
 return raw
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def save(path,value):
 raw=encoded(value)
 with path.open("xb") as stream:stream.write(raw)
 need(read(path)==raw,"full written review readback")
 return pin(raw)
def module(path,name):
 raw=read(path);spec=importlib.util.spec_from_file_location(name,path)
 result=importlib.util.module_from_spec(spec);sys.modules[name]=result;spec.loader.exec_module(result)
 need(read(path)==raw,"complete imported source remains unchanged")
 return result
def whole_apply(before,after,row,label):
 need(pin(before)==row["original"] and pin(after)==row["effective"],"complete inverse endpoints: "+label)
 text=before.decode()
 for e in row["edits"]:
  need(text.count(e["before"])==e["count"],"entire forward occurrence: "+label)
  text=text.replace(e["before"],e["after"])
 need(text.encode()==after,"complete source forward: "+label)
 for e in reversed(row["edits"]):
  need(text.count(e["after"])==e["count"],"entire reverse occurrence: "+label)
  text=text.replace(e["after"],e["before"])
 need(text.encode()==before,"complete source reverse: "+label)
 return dict(original=pin(before),effective=pin(after),edits=len(row["edits"]),whole_inverse=True,whole_forward=True)
def source_function(raw,name):
 text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(nodes)==1,"one entire source function")
 return ast.get_source_segment(text,nodes[0]).encode()
def predicate_review(before,after):
 def predicates(raw):
  text=raw.decode()
  return [dict(test=ast.dump(n.args[0],include_attributes=False),source=ast.get_source_segment(text,n),
               message=n.args[1].value if len(n.args)>1 and isinstance(n.args[1],ast.Constant) else None)
          for n in ast.walk(ast.parse(text)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="need"]
 old,new=predicates(before),predicates(after);tests={r["test"] for r in new}
 changed=[r for r in old if r["test"] not in tests]
 need({r["message"] for r in changed}=={"entire exact ordered3400 population","all parent bytes and3395 unchanged bodies","existing subtraction plus negative division seed","complete unchanged parent population"} and len(changed)==4,
      "only four actual population/extension predicates need explicit successor adaptation")
 functions={}
 for name in ("need","pin","load"):
  b,a=source_function(before,name),source_function(after,name)
  need(b==a,"complete original bridge utility unchanged "+name);functions[name]=pin(a)
 return dict(original_need_calls=len(old),current_need_calls=len(new),
             exact_original_predicate_AST_retained=[r for r in old if r["test"] in tests],
             four_explicit_population_or_added_negate_adaptations=changed,
             complete_current_predicates=new,unchanged_entire_utilities=functions)
def main(request_path):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked pure source bridge review")
 root=request_path.parent;request_raw=read(request_path);request=json.loads(request_raw)
 need(pin(read(__file__))==request["review"],"whole frozen independent review code")
 originals={name:read(root/name,want) for name,want in request["files"].items()}
 fixture=json.loads(originals["fixture-manifest.json"])
 need(fixture["root"]==str(root),"only the actual frozen review root")
 fixture_values={name:read(root/"fixture"/name,want) for name,want in fixture["files"].items()}
 actual_inputs={path:read(Path(path),want) for path,want in fixture["actual_producer_source_inputs"].items()}
 capsule=json.loads(originals["parent-native80-capsule.json"])
 parent_files={name:row["text"].encode() for name,row in capsule["files"].items()}
 need(len(parent_files)==59 and all(pin(parent_files[name])=={k:row[k] for k in ("bytes","sha256")} for name,row in capsule["files"].items()),"all complete59 original native80 source/config files")
 index_raw=parent_files["probe/source-index.json"];index=json.loads(index_raw)
 need(pin(index_raw)==capsule["source_manifest"] and len(index["files"])==53
      and all(pin(parent_files["probe/"+name])==want for name,want in index["files"].items()),"entire original53-file native80 observer source manifest")
 original277=json.loads(parent_files["probe/original277-source-pins.json"])
 need(len(original277)==277,"entire original277 helper-source census")
 binding=parent_files["probe/binding.py"]
 closure_function=source_function(binding,"source_spec")
 need(b'len(original)==277' in closure_function
      and b'for name,want in original.items():need(identity(ROOT/name)==want' in closure_function
      and b'for name,want in index["files"].items():need(identity(HERE/name)==want' in closure_function,
      "whole original277 and complete current source checks remain in the unchanged original binding")
 parent_inverses=[]
 for ledger_name in ("whole-source-inverses.json","whole-immediate-inverses.json"):
  ledger=json.loads(parent_files["probe/"+ledger_name])
  for name,row in ledger["files"].items():
   before=parent_files["probe/"+row["basis"]];after=parent_files["probe/"+name]
   parent_inverses.append(dict(ledger=ledger_name,file=name,
      **whole_apply(before,after,row,ledger_name+":"+name)))
 need(len(parent_inverses)==18,"all eighteen complete original source inverse chains")
 old=originals["basis-source-bridge.py"];new=originals["source-bridge.py"]
 need(old==parent_files["probe/source-bridge.py"],"whole bridge comes from the complete original native80 package")
 inverse=json.loads(originals["source-bridge-inverse.json"])
 need(inverse["whole_original_text"].encode()==old and inverse["whole_effective_text"].encode()==new,
      "whole explicit new bridge source endpoints")
 own_inverse=whole_apply(old,new,inverse,"actual b753 complete bridge")
 predicates=predicate_review(old,new)
 prior=json.loads(parent_files["probe/whole-source-inverses.json"])["files"]["source-bridge.py"]
 combined=dict(prior);combined["effective"]=pin(new);combined["edits"]=[*prior["edits"],*inverse["edits"]]
 combined["complete_original_inverse"]=True
 complete_chain=whole_apply(parent_files["probe/"+prior["basis"]],new,combined,"entire sub36-to-division-to-singlediv-to-linear source bridge")
 immediate=dict(basis="basis-singlediv80-source-bridge.py",original=pin(old),effective=pin(new),
                edits=inverse["edits"],whole_parent_inverse=True)
 integration=dict(schema="heptatorch.singlelinear3400.source-bridge-integration-rows.r156.v1",
    path="source-bridge.py",basis_singlediv80_file=dict(name=immediate["basis"],pin=pin(old),text=old.decode()),
    whole_source_inverse_row=combined,whole_immediate_inverse_row=immediate,
    original_native80_source_manifest=capsule["source_manifest"],
    original277_manifest=pin(parent_files["probe/original277-source-pins.json"]),
    other58_original_package_files_edited_here=False,
    consumer_runtime_config_source_index_and_complete_gate_must_be_rebound=True,
    runtime_or_numerical_qualification_transferred=False)
 # Only the source-only compose API is called. None of the old native run,
 # reference, observer, preflight or cold-builder main functions is called.
 old_bridge=module(root/"basis-source-bridge.py","review_original_singlediv80_source_bridge")
 rejection=None
 try:old_bridge.compose(Path(fixture["parent_source_path"]))
 except ValueError as error:rejection=str(error)
 need(rejection=="entire exact ordered3400 population","old source bridge actually rejects the new no-helper population")
 bridge=module(root/"source-bridge.py","review_current_singlelinear3400_source_bridge")
 generated,actual=bridge.compose(Path(fixture["parent_source_path"]))
 need(generated==fixture_values["source-out/aggregate.hepta"]==read(fixture["actual_source_path"]),
      "actual complete b753 source recomposed and all three copies equal")
 need(actual["status"]=="PASS_RECOMPOSED_ALL3400_WITH_COMPLETE_PARENT_INVERSE_AND_ORIGINAL_SOURCE_GATES"
      and actual["functions"]==3400 and actual["unchanged_parent_functions"]==3397
      and actual["changed_functions"]==["binary","f64binaryad_node_valid","f64binaryad_backward"]
      and actual["new_HIA_helpers"]==0 and actual["entire_original_constant_leaf_helper_retained"]
      and actual["all_inputs_unchanged"] and not actual["native_executed"] and not actual["Torch_executed"],
      "complete current source-only bridge result")
 need(actual["strict_parser"]==dict(functions=3400,blocks=37123,instructions=157300),
      "actual whole original dense parser population")
 need(actual["complete_inputs"]==fixture["actual_producer_source_inputs"],"all23 actual producer and parent inputs")
 need(not ATTEMPTS,"no process/network/Torch/debugger execution attempt")
 for name,raw in originals.items():need(read(root/name)==raw,"all complete source review input bytes unchanged")
 for name,raw in fixture_values.items():need(read(root/"fixture"/name)==raw,"all complete fixture bytes unchanged")
 for path,raw in actual_inputs.items():need(read(path)==raw,"all actual source input bytes unchanged")
 need(read(request_path)==request_raw and pin(read(__file__))==request["review"],"complete review and request reread")
 out=root/"actual-v1";out.mkdir(exist_ok=False)
 actual_pin=save(out/"source-bridge-proof.json",actual)
 integration_pin=save(out/"integration-inverse-rows.json",integration)
 details=dict(schema="heptatorch.singlelinear3400.source-bridge-independent-details.r156.v1",
   parent_package_files={name:pin(raw) for name,raw in parent_files.items()},
   original277_helper_source_pins=original277,original_binding_source_spec=dict(source=closure_function.decode(),pin=pin(closure_function)),
   complete18_parent_source_chains=parent_inverses,complete_new_source_bridge_inverse=own_inverse,
   complete_ancestor_bridge_chain=complete_chain,predicate_review=predicates,
   original_bridge_actual_rejection=rejection,actual_bridge_proof=actual,
   all27_fixture_files=fixture["files"],all23_actual_producer_inputs=fixture["actual_producer_source_inputs"],
   local_fixture_source_config_is_original_local_config=True,H_physical_source_admission_executed_here=False,
   original277_on_disk_source_files_reread_here=False,original277_source_guards_preserved_in_unmodified_parent_binding=True,
   observer_native_Torch_executed=False,audit=ATTEMPTS)
 details_pin=save(out/"details.json",details)
 report=dict(schema="heptatorch.singlelinear3400.source-bridge-independent-review.r156.v1",
    status="PASS_COMPLETE_SOURCE_BRIDGE_AND_ORIGINAL_SOURCE_INVERSES",
    source=pin(generated),parent=actual["parent"],source_bridge=pin(new),source_bridge_inverse=pin(originals["source-bridge-inverse.json"]),
    parent_capsule=pin(originals["parent-native80-capsule.json"]),H64_input_capsule=pin(originals["h64-input-capsule.json"]),
    original59_package_files=59,original53_source_index_files=53,original277_helper_manifest_entries=277,
    all18_original_source_chains_replayed=True,whole_new_bridge_and_ancestor_inverses=True,
    all3400_original_SSA_checks_executed=True,strict_original_parser=actual["strict_parser"],
    full_original_call_ABI_DAG_reexecuted=True,whole_original_SSA_slot_bound=2047,
    unchanged_parent_functions=3397,changed_functions=actual["changed_functions"],new_HIA_helpers=0,
    original_backward_blocks_retained=len(actual["original_backward_blocks_unchanged"]),
    new_routing_blocks=len(actual["added_routing_blocks"]),
    old_bridge_actually_rejected_new_population=True,old_rejection=rejection,
    original_predicate_AST_retained=len(predicates["exact_original_predicate_AST_retained"]),
    four_required_population_extension_adaptations=4,
    complete_proof=actual_pin,integration_rows=integration_pin,details=details_pin,
    actual_H_image_or_cold_qualification_claimed=False,original277_disk_census_reexecuted=False,
    complete160_consumer_package_integrated=False,
    original_run_reference_preflight_or_runtime_observer_executed=False,native_or_Torch_executed=False,
    physical_memory_model_executed=False,numeric_or_family_qualification_transferred=False,
    default_runtime_promoted=False,full_pytorch_rewrite_complete=False,all_inputs_unchanged=True,audit=ATTEMPTS)
 report_pin=save(out/"report.json",report)
 print(json.dumps(dict(status=report["status"],report=report_pin,details=details_pin,source_bridge=pin(new),
                       source=pin(generated),original_source_chains=18,functions=3400),sort_keys=True))
if __name__=="__main__":
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--request",type=Path,required=True)
 main(parser.parse_args().request)
