#!/usr/bin/env python3
"""Independent source and small-metadata review; never execute subject modules."""
import argparse,ast,collections,decimal,hashlib,json,stat,sys
from pathlib import Path

AUDIT=dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source review cannot launch a process")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("source review cannot use a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("source review cannot import Torch")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(items):
 out={}
 for key,value in items:
  need(key not in out,"duplicate JSON key");out[key]=value
 return out
def bad_constant(value):raise ValueError("nonfinite JSON constant")
def parse(raw):return json.loads(raw,object_pairs_hook=pairs,parse_int=int,parse_float=decimal.Decimal,parse_constant=bad_constant)
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary complete review input")
 raw=path.read_bytes();after=path.lstat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"stable input")
 return raw
def function(tree,name):
 rows=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name]
 need(len(rows)==1,"one whole function "+name);return rows[0]
def segment(text,node):return ast.get_source_segment(text,node).encode()
def roundtrip(before,after,row,label):
 need(pin(before)==row["original"] and pin(after)==row["effective"],"complete inverse endpoints "+label)
 text=before.decode()
 for edit in row["edits"]:
  need(type(edit["count"]) is int and edit["count"]>0 and text.count(edit["before"])==edit["count"],"exact forward count "+label)
  text=text.replace(edit["before"],edit["after"])
 need(text.encode()==after,"whole forward bytes "+label)
 for edit in reversed(row["edits"]):
  need(text.count(edit["after"])==edit["count"],"exact inverse count "+label);text=text.replace(edit["after"],edit["before"])
 need(text.encode()==before,"whole inverse bytes "+label)
 return dict(label=label,original=pin(before),effective=pin(after),edits=len(row["edits"]),both_directions_complete=True)
def tool(raw):
 value=parse(raw);need(value.get("isError") is not True,"successful recorded tool envelope")
 blocks=value["content"];need(len(blocks)==1 and blocks[0]["type"]=="text","entire recorded tool text")
 return parse(blocks[0]["text"])
def terminal(status_raw,streams_raw,job):
 state=tool(status_raw);streams=tool(streams_raw)
 need(state["job_id"]==streams["job_id"]==job and state["state"]=="succeeded" and state["exit_code"]==0,"original recorded terminal")
 for field in ("output_complete","output_durable","terminal_publication_confirmed"):need(state[field] is True,"recorded durable completion "+field)
 need(state["cancelled"] is False and state["timed_out"] is False,"original request not cancelled or timed out")
 result={}
 for channel in ("stdout","stderr"):
  row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"] is True and row["next_offset"]==row["size"]==len(raw) and row["text"].encode()==raw,"whole original stream")
  need(state["log_bytes"][channel]==dict(seen=len(raw),stored=len(raw)) and state["log_synced"][channel] is True and state["log_truncated"][channel] is False and state["log_errors"][channel] is None,"whole untruncated durable stream")
  result[channel]=pin(raw)
 need(result["stderr"]==pin(b""),"original empty stderr")
 return dict(job=job,exit_code=0,streams=result,all_durable_flags=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--inputs",type=Path,required=True);p.add_argument("--input-index",type=Path,required=True);p.add_argument("--input-index-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated static review")
 index_raw=read(a.input_index);need(pin(index_raw)["sha256"]==a.input_index_sha256,"whole frozen review index")
 index=parse(index_raw);need(index["subject_commit"]=="297f097a89bff4f5856f8b4dfc27b4fcbcecee73" and len(index["files"])==27,"entire bounded review scope")
 raw={}
 for row in index["files"]:
  name=row["name"];need(Path(name).name==name and name not in raw,"one input name")
  value=read(a.inputs/name);need(pin(value)=={k:row[k] for k in ("bytes","sha256")},"whole input "+name)
  need(hashlib.sha1(b"blob "+str(len(value)).encode()+b"\0"+value).hexdigest()==row["blob"],"Git blob identity "+name);raw[name]=value
 need({p.name for p in a.inputs.iterdir()}==set(raw),"exact 27-file input population")
 subject=parse(raw["subject-report.json"]);subject_index=parse(raw["subject-index.json"]);scope=parse(raw["scope.json"])
 for row in index["files"]:
  if row["name"]=="subject-index.json":continue
  matches=[v for v in subject_index["files"] if v["path"]==row["repository_path"]]
  need(len(matches)==1 and all(matches[0][k]==row[k] for k in ("blob","bytes","sha256")),"whole published subject index relation")
 need(pin(raw["subject-report.json"])=={k:subject_index["actual_report"][k] for k in ("bytes","sha256")}=={k:scope["whole_report"][k] for k in ("bytes","sha256")},"same whole claimed result")
 reader_text=raw["readback.py"].decode();reader_tree=ast.parse(reader_text);main_node=function(reader_tree,"main")
 parse_node=function(reader_tree,"parse");parse_call=parse_node.body[0].value
 need(isinstance(parse_call,ast.Call) and ast.unparse(parse_call.func)=="json.loads","whole strict parser call")
 need({k.arg:ast.unparse(k.value) for k in parse_call.keywords}==dict(object_pairs_hook="pairs",parse_int="int",parse_float="decimal.Decimal",parse_constant="constant"),"int Decimal duplicate-key and nonfinite routes")
 need('raise ValueError("binary float or unknown object in exact JSON")' in reader_text and 'raise ValueError("unadmitted scalar type "+type(value).__name__)' in reader_text,"whole scalar rejection branches retained")
 for literal in ("9007199254740993","0.1000000000000000000000000000000001","parse(exact(control))==control"):
  need(literal in reader_text,"exact-number sentinel retained")
 source_package=parse(raw["source-package.json"]);source={}
 need(len(source_package["files"])==34,"entire actual source package")
 manifest=parse(raw["manifest.json"]);need(len(manifest["files"])==46 and manifest["file_count"]==46 and manifest["payload_bytes"]==30888964,"original archive population")
 for name,row in source_package["files"].items():
  value=row["text"].encode();need(pin(value)==row["pin"],"whole actual source "+name);source[name]=value
  need(pin(value)=={k:manifest["files"]["source/"+name][k] for k in ("bytes","sha256")},"source included in full original archive")
 source_index=parse(source["source-index.json"])
 need(pin(source["source-index.json"])==source_package["source_manifest"] and set(source_index["files"])==set(source)-{"source-index.json"},"whole 34-member source index")
 for name,want in source_index["files"].items():need(pin(source[name])==want,"whole source index binding")
 ast_pins={name:pin(value) for name,value in source.items() if name.endswith(".py")}
 for name in ast_pins:ast.parse(source[name],filename=name)
 need(ast_pins==subject["complete_source_ast"],"all reported source AST identities")
 source_admission=parse(raw["source-admission.json"])
 need(pin(raw["source-admission.json"])==subject["original_source_admission"] and source_admission["source_manifest"]==pin(source["source-index.json"]),"whole actual original source admission relation")
 proof_tree=ast.parse(source["source-proof.py"]);baseline_nodes=[n for n in proof_tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="BASELINE"]
 need(len(baseline_nodes)==1,"one complete basis census")
 baseline=parse(ast.literal_eval(baseline_nodes[0].value.args[0]))
 for name,want in baseline.items():need(pin(source[name])==want,"complete original basis "+name)
 source_roundtrips=[]
 for proof_name,prefix in (("whole-source-inverses.json",""),("basis-div48-source-parent-inverses.json","basis-div48-"),("source-parent-inverses.json","")):
  proof=parse(source[proof_name])
  expected={"cases.py","worker.py","run.py"} if proof_name=="whole-source-inverses.json" else {"cases.py","driver.py","worker.py","run.py","source-proof.py"}
  need(set(proof["files"])==expected,"complete source inverse census")
  for name,row in proof["files"].items():source_roundtrips.append(roundtrip(source[row["basis"]],source[prefix+name],row,proof_name+":"+name))
 need(len(source_roundtrips)==13,"all 13 original declared whole inverses")
 native=parse(raw["native-package.json"]);need(len(native["files"])==59,"same immutable whole native source carrier")
 nfiles={}
 for name,row in native["files"].items():
  value=row["text"].encode();need(pin(value)=={k:row[k] for k in ("bytes","sha256")},"whole original pure source carrier");nfiles[name]=value
 model_proof=parse(nfiles["probe/model-derivation.json"]);model_basis=nfiles["probe/basis-model105.py"];model=model_basis.decode()
 for edit in model_proof["edits"]:
  need(model.count(edit["before"])==edit["count"],"whole model derivation count");model=model.replace(edit["before"],edit["after"])
 model_raw=model.encode();model_roundtrip=roundtrip(model_basis,model_raw,model_proof,"whole-model")
 native_reader=nfiles["probe/reader.py"].decode();native_tree=ast.parse(native_reader)
 pure_nodes={name:function(native_tree,name) for name in ("clean","same_object","validate_rows")};pure_nodes["reference_value"]=function(ast.parse(model),"reference_value")
 pure_pins={name:pin(segment(model if name=="reference_value" else native_reader,node)) for name,node in pure_nodes.items()}
 need(pure_pins==subject["pure_function_sources"] and pin(native_reader.encode())==subject["whole_reader"] and pin(model_raw)==subject["whole_model"],"every entire extracted pure function pin")
 allowed={"clean":{"binding","set","model"},"same_object":{"all"},"validate_rows":{"binding","len","cases","dict","zip","set","all","enumerate","sum","clean","same_object","int","STATE_KEYS"},"reference_value":{"binding","set","len","bytes","math","all","itertools","range","sum","zip"}}
 dependencies={}
 for name,node in pure_nodes.items():
  need(not node.decorator_list,"whole undecorated function "+name)
  bound={arg.arg for arg in node.args.args}|{n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}
  loaded={n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
  dependencies[name]=sorted(loaded-bound)
  need(loaded-bound<=allowed[name],"complete supplied pure function globals "+name)
  need(not any(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ("float","eval","exec","open","__import__") for n in ast.walk(node)),"no float conversion or effects in extracted function "+name)
 keys=[n for n in native_tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="STATE_KEYS" for t in n.targets)]
 need(len(keys)==1 and ast.literal_eval(keys[0].value)=={"left","right","target","left_gradient","right_gradient","target_gradient"},"whole original state-key census")
 statements=[ast.get_source_segment(reader_text,n) for n in main_node.body]
 need(any('reader_names={"clean","same_object","validate_rows"}' in s for s in statements),"exact entire-function selection")
 need('ast.Module(body=model_nodes,type_ignores=[])' in reader_text and 'ast.Module(body=reader_nodes,type_ignores=[])' in reader_text,"whole AST function compilation without body slicing")
 loops={}
 for node in main_node.body:
  if not isinstance(node,ast.For) or not isinstance(node.iter,ast.Call):continue
  method=node.iter.func
  if not isinstance(method,ast.Attribute) or method.attr!="items" or not isinstance(method.value,ast.Subscript):continue
  sub=method.value
  if isinstance(sub.value,ast.Name) and sub.value.id=="custody" and isinstance(sub.slice,ast.Constant) and sub.slice.value in ("whole_private_installation","whole_official_member_comparisons","whole_source_inputs"):
   need(not node.iter.args and not node.iter.keywords,"unfiltered full mapping iteration")
   loops[sub.slice.value]=dict(source=segment(reader_text,node).decode(),pin=pin(segment(reader_text,node)))
 need(len(loops)==3,"three complete unfiltered custody loops")
 need('sum(v["bytes"] for v in custody["whole_private_installation"].values())==custody["logical_bytes"]' in reader_text,"complete exact integer extent sum")
 need((subject["private_records"],subject["official_member_comparisons"],subject["custody_source_records"],subject["private_logical_bytes"])==(17467,12567,499,1143467578),"recorded complete custody coverage")
 provenance=parse(raw["provenance.json"]);oracle=provenance["oracle_provenance"];expected=oracle["expected"];observed=oracle["observed"];wheel=expected["wheel"];direct=observed["direct_url"];install=observed["install_report"];download=install["download_info"]
 eleven=dict(direct_url_archive_sha256_matches=(direct["archive_info"]["hashes"]["sha256"]==wheel["sha256"] and direct["archive_info"]["hash"]=="sha256="+wheel["sha256"]),direct_url_matches=direct["url"]==wheel["url"],distribution_version_matches=observed["distribution_version"]==expected["version"],git_matches_oracle_build_pin=observed["git_commit"]==expected["git_commit"],pip_report_archive_sha256_matches=(download["archive_info"]["hashes"]["sha256"]==wheel["sha256"] and download["archive_info"]["hash"]=="sha256="+wheel["sha256"]),pip_report_requested=install["requested"] is True,pip_report_url_matches=download["url"]==wheel["url"],pip_report_version_matches=(install["metadata_name"]==expected["distribution"] and install["metadata_version"]==expected["version"]),platform_matches=observed["platform"]==expected["platform"],python_matches=all(observed["python"][k]==v for k,v in expected["python"].items()),version_backend_matches=(observed["version"]==expected["version"] and observed["backend_versions"]==expected["backend_versions"]))
 need(len(eleven)==11 and all(v is True for v in eleven.values()) and eleven==oracle["checks"]==subject["original_eleven_recorded_metadata_predicates_recomputed"],"all 11 recorded provenance equations")
 worker=parse(raw["worker.json"]);outer=parse(raw["outer.json"]);receipt=parse(raw["runner.json"]);intent=parse(raw["intent.json"])
 prefix="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private";repository="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository";root="/data/heptatorch-ng6-singlediv80-fixed-reference-r155-v1";environment="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json"
 environment_pin=dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0")
 command=[prefix+"/bin/python3.12","-B",root+"/source/worker.py","--environment",environment,"--environment-sha256",environment_pin["sha256"],"--output",root+"/actual/actual-provenance"]
 need(receipt["started"] is True and receipt["exit_code"]==0 and receipt["pid"]==2938267 and receipt["argv"]==command and receipt["timeout_seconds"]==1200 and receipt["forced_cleanup"] is False and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],"entire recorded original worker completion")
 need(intent==dict(argv=command,cwd=repository,timeout_seconds=1200) and outer["request_intent"]==intent and outer["process"]==receipt,"same whole receipt and intent")
 for channel in ("stdout","stderr"):
  need(receipt[channel+"_EOF"] is True and pin(raw["runner."+channel])==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete recorded original worker stream")
 need(raw["runner.stderr"]==b"","empty original stderr")
 for actual in (worker["actual_process"],provenance["actual_process"]):
  need(actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==repository and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"same source process identity")
 need(worker["actual_process"]["entry_argv"]==command[2:] and worker["rng_unchanged"] is True and worker["rng_before_hex"]==worker["rng_after_hex"],"whole recorded worker entry and RNG bytes")
 need(provenance["environment"]==outer["environment"]==environment_pin==subject["original_environment"],"same captured fixed environment")
 terminals=[terminal(raw["original-status.json"],raw["original-streams.json"],"1a289af51c1-774e-5a86"),terminal(raw["copy-status.json"],raw["copy-streams.json"],"1a289bdb6aa-774e-5af0")]
 for name in ("reader-terminal.json","portable-terminal.json"):
  terminal_result=parse(raw[name]);need(terminal_result["exit_code"]==0,"actual published pure-review terminal "+name)
 plan=parse(raw["portable-plan.json"]);portable=parse(raw["portable-report.json"])
 bindings=plan["recovery_files_in_original_order"]+plan["custody_parts"]+[dict(name="readback.py",**plan["reader"])]
 need(len(bindings)==72 and len({r["blob"] for r in bindings})==71 and len(plan["recovery_files_in_original_order"])==28 and len(plan["custody_parts"])==43,"complete 72 bindings and 71 objects")
 need(len({r["name"] for r in plan["recovery_files_in_original_order"]})==28 and len({r["name"] for r in plan["custody_parts"]})==43,"no overwritten transport names")
 need(pin(raw["readback.py"])=={k:plan["reader"][k] for k in ("bytes","sha256")} and plan["reader"]["blob"]=="8eec327ff41ab75cacccf80e16045118574fde74","portable plan uses final reader")
 need(portable["unique_Git_blobs"]==71 and portable["object_bindings"]==72 and portable["recovery_input"]==plan["recovery_input"] and portable["custody_input"]==plan["custody_input"],"whole portable output equations")
 need(len(portable["complete_objects"])==72 and all(all(got[k]==wanted[k] for k in ("name","blob","bytes","sha256")) for got,wanted in zip(portable["complete_objects"],bindings,strict=True)),"every portable binding retained in original order")
 need(plan["recovery_input"]==dict(bytes=1777252,sha256="4918b6d7fbeebdf404f0fc3a615cbffe895ee755278cfc803f89568fcc02f715") and plan["custody_input"]==dict(bytes=2572971,sha256="e49669557b1f194fa77caeab81fe37e0d337d3f47857964f26371ab4f102c9a2"),"portable outputs exactly match reader frozen inputs")
 need(len(subject["rows"])==80 and [r["id"] for r in subject["rows"]]==list(range(80)),"complete per-case report")
 totals={k:sum(r[k] for r in subject["rows"]) for k in ("events","backwards","errors","mutations","releases")}
 need(totals==dict(events=240,backwards=204,errors=20,mutations=24,releases=12),"every reported row counted")
 need(set(subject["files"])==set(manifest["files"]) and sum(r["bytes"] for r in manifest["files"].values())==30888964,"whole 46-member report metadata")
 for name,row in manifest["files"].items():need(subject["files"][name]==dict(pin={k:row[k] for k in ("bytes","sha256")},mode=row["mode"]),"every reported artifact pin and mode")
 for key in ("original_read_reference_function_executed","complete_original_validation_block_reexecuted","new_private_installation_scan","native_qualification","new_reference_or_native_execution","full_pytorch_rewrite_complete"):need(subject[key] is False,"explicit subject limitation "+key)
 for key in ("native_executed","current_private_installation_rescanned","original_read_reference_executed","full_original_validation_block_reexecuted","native_qualified","full_pytorch_rewrite_complete"):need(scope[key] is False,"explicit publication limitation "+key)
 text=raw["README.md"].decode()
 for phrase in ("does not execute the original `read_reference` function","rescan the present private installation","local restored files have new inodes","original reference was not repeated"):need(phrase in text,"README bounded qualification scope")
 need(all(read(a.inputs/name)==value for name,value in raw.items()) and read(a.input_index)==index_raw,"all complete review inputs reread unchanged")
 need(AUDIT==dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0) and "torch" not in sys.modules,"no unrelated execution")
 need(not a.output.exists(),"fresh independent review output");a.output.mkdir(mode=0o700,parents=True)
 details=dict(source_roundtrips=source_roundtrips,model_roundtrip=model_roundtrip,pure_function_pins=pure_pins,pure_function_globals=dependencies,custody_loop_source=loops,eleven_recorded_equations=eleven,recorded_terminals=terminals,source_AST_pins=ast_pins)
 detail_raw=encode(details);(a.output/"details.json").write_bytes(detail_raw)
 result=dict(schema="heptatorch.reference80.independent-source-and-small-metadata-review.r155.v1",status="PASS_INDEPENDENT_SOURCE_AND_SMALL_METADATA_REVIEW_ONLY",subject_commit=index["subject_commit"],subject_index_blob=index["subject_index_blob"],subject_report=pin(raw["subject-report.json"]),input_files=len(raw),input_bytes=sum(map(len,raw.values())),all_input_Git_blobs_and_SHA256_verified=True,all_inputs_unchanged=True,exact_original_source_files=34,source_AST_files=len(ast_pins),complete_source_inverses_checked=13,whole_model_forward_and_inverse=True,whole_original_pure_functions=pure_pins,strict_int_Decimal_parser_checked_by_AST=True,original_numeric_data_converted_or_reencoded_here=False,all_original_11_recorded_metadata_relations_recomputed=True,receipt_PID_argv_cwd_and_complete_stream_relations_recomputed=True,reported_case_totals=totals,portable_input_bindings=72,unique_portable_Git_blobs=71,portable_input_envelope_pins_checked=True,subject_pure_terminals_verified=True,confirmed_new_source_or_claim_errors=[],source_scope_conclusions_supported=True,large_30MB_reference_payload_replayed=False,large_custody_or_numerical_payload_decoded=False,subject_program_or_original_pure_functions_executed=False,original_read_reference_executed=False,full_current215_validation_executed=False,private_installation_rescanned=False,native_Torch_observer_or_debugger_executed=False,global_family_source_qualification=False,details=pin(detail_raw),audit=AUDIT,
  interpretation_limits=["The exact-int/Decimal claim concerns parsed recorded JSON; validate_rows compares the exact decimal 1.25 to the exactly representable source literal 1.25 without converting a recorded value to binary float.","The custody claim is exhaustive validation of the recorded 17467/12567/499 inventories and their relationships; it is not a new read of the private installation or wheel.","The eleven relationships compare complete recorded expected/observed metadata; the original read_reference and complete current215 validation block remain explicitly unexecuted by the subject reader.","This independent review reads only 27 frozen source/metadata inputs totaling about 1.54 MB. The subject's 30.89 MB payload and two large custody snapshots were not reconstructed or replayed here."])
 report_raw=encode(result);(a.output/"report.json").write_bytes(report_raw)
 print(json.dumps(dict(status=result["status"],inputs=len(raw),source_files=34,whole_source_inverses=13,pure_functions=4,eleven_relations=11,report=pin(report_raw),audit=AUDIT),sort_keys=True),flush=True)
if __name__=="__main__":main()
