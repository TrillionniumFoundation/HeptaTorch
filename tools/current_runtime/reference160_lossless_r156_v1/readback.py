#!/usr/bin/env python3
"""Pure, lossless independent reading of the completed add/sub reference160; no subject execution."""
import argparse,ast,base64,collections,copy,decimal,gzip,hashlib,importlib.util,io,itertools,json,math,os,re,stat,sys,tarfile,types,zlib
from pathlib import Path
INPUT_PIN={"bytes":8577,"sha256":"fd5cc50ddb4c8a71b31e103d8f6f9cf963323bdd59feb7d62834aa38a59cc910"}
AUDIT={"process_attempts":0,"network_attempts":0,"Torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("pure reader cannot start another process")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("pure reader cannot access a network")
 if event=="import" and (args[0]=="torch" or args[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("pure reader cannot import Torch")
sys.addaudithook(audit)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(items):
 result={}
 for key,value in items:
  need(key not in result,"duplicate JSON key "+key);result[key]=value
 return result
def constant(value):raise ValueError("nonfinite JSON constant "+value)
def parse(raw):return json.loads(raw,object_pairs_hook=pairs,parse_int=int,parse_float=decimal.Decimal,parse_constant=constant)
def exact(value):
 if value is None:return "null"
 if type(value) is bool:return "true" if value else "false"
 if type(value) is int:return str(value)
 if isinstance(value,decimal.Decimal):
  need(value.is_finite(),"finite exact decimal");return str(value)
 if type(value) is str:return json.dumps(value,ensure_ascii=True)
 if type(value) is list:return "["+",".join(exact(x) for x in value)+"]"
 if type(value) is dict:return "{"+",".join(json.dumps(k,ensure_ascii=True)+":"+exact(value[k]) for k in sorted(value))+"}"
 raise ValueError("unadmitted scalar type "+type(value).__name__)
def typed_counts(value):
 counts=collections.Counter()
 def visit(x):
  if x is None:counts["nulls"]+=1
  elif type(x) is bool:counts["booleans"]+=1
  elif type(x) is int:
   counts["integers"]+=1
   if abs(x)>2**53:counts["integers_above_binary64_exact_range"]+=1
  elif isinstance(x,decimal.Decimal):need(x.is_finite(),"finite decimal");counts["exact_decimal_literals"]+=1
  elif type(x) is str:counts["strings"]+=1
  elif type(x) is list:
   counts["arrays"]+=1;counts["array_entries"]+=len(x)
   for item in x:visit(item)
  elif type(x) is dict:
   counts["objects"]+=1;counts["mapping_entries"]+=len(x)
   for key,item in x.items():need(type(key) is str,"string key");visit(item)
  else:raise ValueError("binary float or unknown object in exact JSON")
 visit(value);return dict(counts)
def read(path):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary independent input "+str(path))
 raw=path.read_bytes();after=path.lstat()
 need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns) and len(raw)==before.st_size,"stable whole input "+str(path))
 return raw
def want(raw,expected,label):need(pin(raw)==expected,"whole exact pin "+label);return raw
def single_gzip(raw,size):
 need(0<=size<=128*1024*1024,"bounded decompression")
 d=zlib.decompressobj(31);out=d.decompress(raw,size+1)
 need(len(out)<=size and not d.unconsumed_tail,"bounded single gzip output")
 out+=d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and len(out)==size,"whole single-stream gzip CRC/EOF")
 return out
def tool(raw):
 obj=parse(raw);need(obj.get("isError") is not True,"successful original tool response")
 blocks=obj["content"];need(len(blocks)==1 and blocks[0]["type"]=="text","one entire raw tool text")
 return parse(blocks[0]["text"])
def load_pure(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def path_safe(name):
 need(type(name) is str and name and not name.startswith("/") and all(p not in ("",".","..") for p in name.split("/")),"bounded relative filename")
 return name
def captured_identity(root,name,row):
 dev,ino,mode,nlink,size,mtime,ctime=row["identity"]
 need(row["bytes"]==size and row["mode"]==stat.S_IMODE(mode) and nlink==1 and stat.S_ISREG(mode),"complete captured file identity")
 return dict(bytes=size,sha256=row["sha256"],identity=[dev,ino,size,mode,mtime,ctime],mode=row["mode"],nlink=nlink,path=root+"/"+name)
def private_row(name,row,prefix):
 need(set(row)=={"bytes","sha256","identity","mode","nlink","path"} and type(row["bytes"]) is int and row["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",row["sha256"]),"entire physical custody row")
 need(type(row["mode"]) is int and row["nlink"]==1 and len(row["identity"])==6 and all(type(v) is int and v>=0 for v in row["identity"]),"exact inode/mode/timestamps")
 dev,ino,size,mode,mtime,ctime=row["identity"]
 need(size==row["bytes"] and stat.S_ISREG(mode) and stat.S_IMODE(mode)==row["mode"] and row["path"]==prefix+"/"+path_safe(name),"custody path/extent/mode")
def eleven_checks(provenance):
 oracle=provenance["oracle_provenance"];expected=oracle["expected"];observed=oracle["observed"];wheel=expected["wheel"]
 direct=observed["direct_url"];install=observed["install_report"];download=install["download_info"]
 actual={
  "direct_url_archive_sha256_matches":direct["archive_info"]["hashes"]["sha256"]==wheel["sha256"] and direct["archive_info"]["hash"]=="sha256="+wheel["sha256"],
  "direct_url_matches":direct["url"]==wheel["url"],
  "distribution_version_matches":observed["distribution_version"]==expected["version"],
  "git_matches_oracle_build_pin":observed["git_commit"]==expected["git_commit"],
  "pip_report_archive_sha256_matches":download["archive_info"]["hashes"]["sha256"]==wheel["sha256"] and download["archive_info"]["hash"]=="sha256="+wheel["sha256"],
  "pip_report_requested":install["requested"] is True,
  "pip_report_url_matches":download["url"]==wheel["url"],
  "pip_report_version_matches":install["metadata_name"]==expected["distribution"] and install["metadata_version"]==expected["version"],
  "platform_matches":observed["platform"]==expected["platform"],
  "python_matches":all(observed["python"][k]==v for k,v in expected["python"].items()),
  "version_backend_matches":observed["version"]==expected["version"] and observed["backend_versions"]==expected["backend_versions"]
 }
 need(oracle["status"]=="PASS" and oracle["metadata_error"] is None and set(actual)==set(oracle["checks"]) and all(actual.values()) and actual==oracle["checks"],"all11 exact recorded raw metadata relations independently recomputed")
 return actual
def terminal(status_raw,streams_raw,job):
 state=tool(status_raw);streams=tool(streams_raw)
 need(state["job_id"]==streams["job_id"]==job and state["state"]=="succeeded" and state["exit_code"]==0 and state["output_complete"] and state["output_durable"] and state["terminal_publication_confirmed"] and not state["cancelled"] and not state["timed_out"],"authoritative original successful job "+job)
 for channel in ("stdout","stderr"):
  row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"] is True and row["next_offset"]==row["size"]==len(raw) and row["text"].encode()==raw,"entire original "+channel+" EOF")
  need(state["log_bytes"][channel]==dict(seen=len(raw),stored=len(raw)) and state["log_errors"][channel] is None and state["log_synced"][channel] is True and state["log_truncated"][channel] is False,"untruncated durable original stream")
 need(streams["stderr"]["bytes_hex"]=="","original zero stderr")
 return dict(job_id=job,state=state["state"],exit_code=0,stdout=pin(bytes.fromhex(streams["stdout"]["bytes_hex"])),stderr=pin(b""),durable=True,output_complete=True)

def reconstruct_transport(descriptor):
 parts=[];offset=0;version=None;rows=[]
 for row in descriptor["parts"]:
  raw=want(read(row["path"]),row["pin"],"whole original transport response")
  chunk=tool(raw);data=base64.b64decode(chunk["data_base64"],validate=True)
  if version is None:version=chunk["version"]
  need(chunk["path"]==descriptor["remote_path"] and chunk["version"]==version==row["version"] and chunk["size"]==descriptor["gzip"]["bytes"],"same complete immutable compressed original")
  need(chunk["offset"]==row["offset"]==offset and chunk["next_offset"]==row["next_offset"]==offset+len(data) and pin(data)["sha256"]==chunk["chunk_sha256"],"exact original transport extent and SHA")
  offset+=len(data);need(chunk["eof"]==(offset==descriptor["gzip"]["bytes"]),"exact original fragment EOF")
  parts.append(data);rows.append(dict(path=row["path"],response=pin(raw),decoded=pin(data),offset=chunk["offset"],next_offset=offset,version=version,blob=row["blob"]))
 compressed=want(b"".join(parts),descriptor["gzip"],"whole original gzip")
 raw=want(single_gzip(compressed,descriptor["raw"]["bytes"]),descriptor["raw"],"whole original raw payload")
 return compressed,raw,rows

def retired_reference_addresses(samples,observed):
 records=[];retired_count=0
 for sample,row in zip(samples,observed,strict=True):
  retired=[]
  for index,event in enumerate(row["results"]):
   if not event["action"].startswith("release_"):continue
   for side,label in enumerate(("left","right")):
    before,after=event["before"][label],event["after"][label]
    if before is None or after is not None:continue
    need(sample["requires_grad"][side] is False and event["public_variables_before"][side] is True and event["public_variables_after"][side] is False,"actual ended no-gradient public source lifetime")
    need(event["action"] in ("release_"+label,"release_both") and event["status"]=="success" and event["actual_Torch_operator_calls"]==0,"literal successful release of this source")
    retired.append(dict(event=index,label=label,value=before));retired_count+=1
  for created in row["held_gradient_creation"]:
   first=created["first"];identity=first["identity"]
   for old in retired:
    if created["event"]<=old["event"] or identity["tensor_impl"]!=old["value"]["identity"]["tensor_impl"]:continue
    event=row["results"][created["event"]];previous=row["results"][old["event"]]
    need(event["before"][old["label"]] is None and event["after"][old["label"]] is None,"old public source remains absent during the new gradient allocation")
    need(event["after"][created["label"]]==first and identity["storage_impl"]!=old["value"]["identity"]["storage_impl"],"same TensorImpl address is a new gradient with different complete Storage identity")
    records.append(dict(case=sample["id"],name=sample["name"],old_label=old["label"],release_event=old["event"],release_action=previous["action"],new_label=created["label"],new_gradient_event=created["event"],new_gradient_action=event["action"],tensor_impl=identity["tensor_impl"],old_storage_impl=old["value"]["identity"]["storage_impl"],new_storage_impl=identity["storage_impl"],old_complete_observation=old["value"],new_complete_observation=first,old_public_observation_remains_None=True))
 expected={126:1015793056,128:981067648,132:1015793056,134:1005839344}
 need(len(records)==4 and {r["case"]:r["tensor_impl"] for r in records}==expected and all(r["old_label"]=="right" and r["new_label"]=="left_gradient" for r in records),"all four exact independently captured address reuse events")
 need(retired_count==16,"all16 actual ended no-gradient reference lifetimes")
 return dict(status="PASS_EXACT_ENDED_REFERENCE_LIFETIME_AND_ADDRESS_REUSE",ended_source_lifetimes=retired_count,address_reuse_events=records,raw_TensorImpl_address_is_permanent_identity=False,observer_or_native_executed=False)

def main():
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--inputs",type=Path,required=True);parser.add_argument("--custody",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated exact data reader")
 input_raw=want(read(args.inputs),INPUT_PIN,"all frozen reconstruction inputs");config=parse(input_raw);raws={}
 need(config["schema"]=="heptatorch.singlelinear160.complete-reference-independent-reader.r156.v1" and len(config["frozen_records"])==6,"closed reader configuration")
 for name,row in config["frozen_records"].items():path_safe(name);raws[name]=want(read(row["path"]),row["pin"],"whole frozen record "+name)
 archive_report=parse(raws["archive-report.json"]);root=config["original_root"]
 need(root=="/data/heptatorch-ng6-singlelinear160-fixed-reference-r156-v1","literal original physical reference root")
 need(archive_report["status"]=="PASS_COMPLETE_EXISTING_COLD_AND_REFERENCE_DATA_READBACK" and archive_report["reference_files"]==60 and archive_report["reference_total_bytes"]==36349269 and archive_report["all_inputs_whole_reread"] and not archive_report["native_executed"] and not archive_report["Torch_executed"],"whole original completed data transport scope")
 captured={path[len(root)+1:]:row for path,row in archive_report["complete_inputs"].items() if path.startswith(root+"/")}
 need(len(captured)==60 and sum(r["bytes"] for r in captured.values())==36349269,"entire60 original file census")
 small_gzip,small_raw,small_parts=reconstruct_transport(config["transports"]["reference"])
 numeric_gzip,numeric_raw,numeric_parts=reconstruct_transport(config["transports"]["numeric"])
 need(read(config["small_packet_path"])==small_raw and read(config["small_gzip_path"])==small_gzip and read(config["numeric_path"])==numeric_raw and read(config["numeric_gzip_path"])==numeric_gzip,"both complete restored transport payloads unchanged")
 need(pin(small_raw)==archive_report["reference_small_files"]["raw"] and pin(small_gzip)==archive_report["reference_small_files"]["gzip"] and pin(numeric_raw)==archive_report["reference_numeric"] and pin(numeric_gzip)==archive_report["reference_numeric_transport"]["gzip"],"exact archive and numeric transport identity join")
 small=parse(small_raw);need(small["root"]==root and small["schema"]=="heptatorch.singlelinear160.complete-small-reference-files.r156.v1" and len(small["files"])==57,"entire57 original small-file capsule")
 files={}
 for name,row in small["files"].items():
  path_safe(name)
  if "text" in row:raw=row["text"].encode()
  elif row["encoding"]=="utf-8":raw=row["content"].encode()
  else:need(row["encoding"]=="base64","known original byte encoding");raw=base64.b64decode(row["content"],validate=True)
  files[name]=want(raw,row["pin"],"whole original reference file "+name)
  path=Path(config["recovered_root"])/name
  need(read(path)==raw and stat.S_IMODE(path.stat().st_mode)==row["mode"]==captured[name]["mode"],"whole independently restored original bytes/mode")
 custody_input_raw=want(read(args.custody),dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"),"whole original custody")
 custody_raw=custody_input_raw
 files["actual/actual-provenance/native-reference.json"]=numeric_raw
 files["actual/complete-private-before.json"]=custody_raw;files["actual/complete-private-after.json"]=custody_raw
 need(set(files)==set(captured) and sum(map(len,files.values()))==36349269,"every original60 file reconstructed without omission")
 packet_raw=files["frozen-package.json"];packet=parse(packet_raw)
 need(packet["root"]==root and len(packet["files"])==46,"whole original46-source materialization")
 need(single_gzip(files["frozen-package.json.gz"],len(packet_raw))==packet_raw,"complete compressed source package equals original raw package")
 for name,row in packet["files"].items():need(files["source/"+path_safe(name)]==want(row["text"].encode(),row["pin"],"whole actual source "+name),"source materialization exactly matches frozen package")
 manifest=dict(schema="heptatorch.reference160.independent-complete-original-file-census.r156.v1",source_root=root,file_count=60,payload_bytes=36349269,files=captured)
 manifest_raw=encode(manifest)
 output=args.output;need(not output.exists(),"fresh bounded restoration output");output.mkdir(mode=0o700,parents=True);artifacts=output/"artifacts";artifacts.mkdir(mode=0o700)
 reconstructed={};known={}
 for name,row in captured.items():
  path_safe(name);want(files[name],{k:row[k] for k in ("bytes","sha256")},"entire original artifact "+name)
  original=captured_identity(root,name,row);known[original["path"]]=original
  path=artifacts/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True);path.write_bytes(files[name]);path.chmod(row["mode"])
  need(read(path)==files[name] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"whole restored bytes and mode "+name);reconstructed[name]=dict(pin=pin(files[name]),mode=row["mode"])
 need({p.relative_to(artifacts).as_posix() for p in artifacts.rglob("*") if p.is_file()}==set(files),"exact restored complete file population")
 archive_path=output/"complete-reference.tar.gz"
 with archive_path.open("xb") as destination:
  with gzip.GzipFile(fileobj=destination,mode="wb",filename="",mtime=0,compresslevel=9) as zipped:
   with tarfile.open(fileobj=zipped,mode="w|",format=tarfile.PAX_FORMAT) as tar:
    for name in sorted(files,key=lambda name:Path(name).parts):
     info=tarfile.TarInfo(name);info.size=len(files[name]);info.mode=captured[name]["mode"];info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;tar.addfile(info,io.BytesIO(files[name]))
 rebuilt_archive=read(archive_path);tar_raw=single_gzip(rebuilt_archive,len(gzip.decompress(rebuilt_archive)))
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:") as tar:
  members=tar.getmembers();need(len(members)==60 and [m.name for m in members]==sorted(files,key=lambda name:Path(name).parts),"whole rebuilt tar ordering")
  for member in members:need(member.isfile() and member.mode==captured[member.name]["mode"] and tar.extractfile(member).read()==files[member.name],"complete rebuilt original file "+member.name)
 source=artifacts/"source";source_index=parse(files["source/source-index.json"])
 need(pin(files["source/source-index.json"])==packet["source_manifest"] and set(source_index["files"])==set(packet["files"])-{"source-index.json"},"closed actual reference source manifest")
 for name,wanted in source_index["files"].items():want(files["source/"+name],wanted,"whole indexed reference source")
 source_module=load_pure(source/"source-proof.py","reference80_original_pure_source_admission")
 source_report=source_module.verify(source)
 need(source_report==parse(files["source-admission.json"]),"actual original full source proof independently repeated")
 source_ast={}
 for name in source_index["files"]:
  if name.endswith(".py"):ast.parse(files["source/"+name],filename=name);source_ast[name]=pin(files["source/"+name])
 native_packet_raw=raws["final-native160-packet.json"];native_packet=parse(native_packet_raw)
 want(native_packet_raw,dict(bytes=1074218,sha256="2f4c5ffed531f0232233068df9aa90335f0fd828280fc0006a1ae847a75b62b4"),"original74-file native160 capsule used only as pure-source basis")
 need(len(native_packet["files"])==74,"whole original74-source population")
 corrected_packet=parse(raws["corrected-native160-packet.json"])
 unchanged_pure_basis={name:native_packet["files"][name]["text"]==corrected_packet["files"][name]["text"] for name in ("probe/reader.py","probe/model.py","probe/basis-model105.py","probe/model-derivation.json")}
 need(all(unchanged_pure_basis.values()),"whole four original pure basis files are unchanged by later observer correction")
 for name,row in native_packet["files"].items():want(row["text"].encode(),{k:row[k] for k in ("bytes","sha256")},"whole pure source capsule "+name)
 native_files={n:r["text"] for n,r in native_packet["files"].items()}
 reader_text=native_files["probe/reader.py"];model_basis=native_files["probe/basis-model105.py"];model_proof=parse(native_files["probe/model-derivation.json"])
 want(model_basis.encode(),model_proof["original"],"whole original model")
 model_text=model_basis
 for edit in model_proof["edits"]:
  need(model_text.count(edit["before"])==edit["count"],"whole model forward occurrence");model_text=model_text.replace(edit["before"],edit["after"])
 want(model_text.encode(),model_proof["effective"],"whole exact derived model")
 inverse=model_text
 for edit in reversed(model_proof["edits"]):
  need(inverse.count(edit["after"])==edit["count"],"whole model inverse occurrence");inverse=inverse.replace(edit["after"],edit["before"])
 need(inverse==model_basis,"whole original model inverse")
 pure=types.SimpleNamespace(need=need);scope=dict(binding=pure,math=math,itertools=itertools)
 model_tree=ast.parse(model_text);model_nodes=[node for node in model_tree.body if isinstance(node,ast.FunctionDef) and node.name=="reference_value"]
 need(len(model_nodes)==1,"one unchanged complete reference_value definition")
 exec(compile(ast.Module(body=model_nodes,type_ignores=[]),"whole-pinned-model:pure-reference-value","exec",dont_inherit=True,optimize=0),scope)
 case_module=load_pure(source/"cases.py","reference80_whole_literal_cases")
 reader_tree=ast.parse(reader_text);reader_names={"clean","same_object","validate_rows"};reader_nodes=[node for node in reader_tree.body if isinstance(node,ast.FunctionDef) and node.name in reader_names]
 need(len(reader_nodes)==3 and {n.name for n in reader_nodes}==reader_names,"all three whole original pure reference functions")
 keys=[n for n in reader_tree.body if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="STATE_KEYS"]
 need(len(keys)==1,"one literal whole state-key census");state_keys=ast.literal_eval(keys[0].value)
 pure_scope=dict(binding=pure,cases=case_module,model=types.SimpleNamespace(reference_value=scope["reference_value"]),STATE_KEYS=state_keys)
 exec(compile(ast.Module(body=reader_nodes,type_ignores=[]),"whole-pinned-reader:pure-reference-functions","exec",dont_inherit=True,optimize=0),pure_scope)
 numerical=parse(numeric_raw);outer=parse(files["actual/report.json"]);worker=parse(files["actual/actual-provenance/singlelinear160-report.json"]);provenance=parse(files["actual/actual-provenance/report.json"]);receipt=parse(files["actual/process/runner.json"]);intent=parse(files["actual/process/request-intent.json"])
 rows=case_module.cases();counts=pure_scope["validate_rows"](rows,numerical["rows"])
 need(numerical["status"]=="PASS" and numerical["failed"]==[] and numerical["cases"]==worker["cases"]==outer["cases"]==160 and numerical["events"]==worker["actual_events"]==480 and numerical["backwards"]==worker["actual_backward_calls"]==408,"same complete original numerical census")
 need(numerical["actual_PyTorch_reference_executed"] is True and numerical["native_executed"] is False and numerical["host_expected_numeric_values_computed"] is False and numerical["full_pytorch_rewrite_complete"] is False,"original strict numerical scope")
 need(outer["status"]=="PASS_COMPLETE_FIXED_TORCH160_F64_ADD_SUB_AND_FULL_CUSTODY" and outer["error"] is None and outer["Torch_executed"] and not outer["native_executed"] and not outer["native_qualified"] and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"] and outer["lock_released_before_join"],"whole original coordinator result")
 need(worker["status"]=="OBSERVED_ALL160_ACTUAL_FIXED_TORCH_F64_ADD_SUB" and worker["error"] is None and worker["observed_successes"]==160 and worker["observed_exceptions"]==0 and worker["Torch_executed"] is True and worker["native_executed"] is False and worker["native_qualified"] is False and worker["host_expected_numeric_values_computed"] is False and worker["audit"]==worker["original_audit"]==dict(process_attempts=0),"whole original worker result")
 need(worker["rng_unchanged"] is True and worker["rng_before_hex"]==worker["rng_after_hex"] and worker["all_inputs_unchanged"],"all complete RNG bytes unchanged")
 need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and provenance["audit"]==dict(process_attempts=0) and provenance["all_complete_source_inputs_unchanged"],"whole original provenance record")
 need(numerical["oracle_provenance"]==provenance["oracle_provenance"],"same entire original11 provenance")
 eleven=eleven_checks(provenance)
 environment_pin=dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0")
 environment_path="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json"
 prefix="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private";repository="/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/reference-repository"
 command=[prefix+"/bin/python3.12","-B",root+"/source/worker.py","--environment",environment_path,"--environment-sha256",environment_pin["sha256"],"--output",root+"/actual/actual-provenance"]
 need(receipt["started"] is True and receipt["exit_code"]==0 and receipt["pid"]==3248903 and receipt["argv"]==command and receipt["timeout_seconds"]==1200 and not receipt["forced_cleanup"] and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[] and receipt["terminated_process_groups"]==[],"exact original completed worker process")
 need(intent==dict(argv=command,cwd=repository,timeout_seconds=1200) and outer["process"]==receipt and outer["request_intent"]==intent,"same full original request and receipt")
 for channel in ("stdout","stderr"):
  need(receipt[channel+"_EOF"] is True and pin(files["actual/process/runner."+channel])==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"entire worker stream")
 need(files["actual/process/runner.stderr"]==b"","zero original worker stderr")
 for actual in (provenance["actual_process"],worker["actual_process"],numerical["actual_process"]):
  need(actual["pid"]==receipt["pid"] and actual["argv"]==command and actual["cwd"]==repository and actual["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"same actual PID/argv/flags/cwd")
 need(worker["actual_process"]==numerical["actual_process"] and worker["actual_process"]["entry_argv"]==command[2:],"whole worker/normalized actual process")
 need(provenance["environment"]==outer["environment"]==environment_pin and provenance["environment_path"]==environment_path and provenance["actual_sys_prefix"]==prefix,"same fixed private environment")
 need(provenance["actual_cpu_capability"]==worker["actual_cpu_capability"]==numerical["cpu_capability"]=="AVX2" and provenance["torch_threads"]==worker["torch_threads"]==numerical["threads"]==1 and worker["runtime_profile"]==outer["runtime_profile"]==numerical["runtime_profile"] and worker["runtime_profile"]["cpu"] and worker["runtime_profile"]["torch_build_config"],"whole math runtime identity")
 for key,relative in (("original_eleven_report","actual/actual-provenance/report.json"),("source_manifest","source/source-index.json"),("case_source","source/cases.json"),("application_driver","source/driver.py"),("original_tensor_observer","source/original-snapshot.py")):
  need(worker[key]==numerical[key]==pin(files[relative]),"whole worker/normalized source or result "+key)
 need(worker["native_reference"]==outer["actual_native_reference"]==pin(numeric_raw) and outer["actual_singlelinear160_report"]==pin(files["actual/actual-provenance/singlelinear160-report.json"]) and outer["actual_eleven_report"]==pin(files["actual/actual-provenance/report.json"]) and outer["source_manifest"]==pin(files["source/source-index.json"]),"complete coordinator result pins")
 driver=load_pure(source/"driver.py","reference80_original_collector_source_only")
 need(worker["collector_derivation"]==numerical["collector_derivation"]==driver.DERIVATION and numerical["original_eleven_observe_unchanged"] and numerical["original_tensor_observer_functions_unchanged"] and numerical["original_f64_collector_only_operation_graph_name_and_action_seed_routing_changed"],"whole original collector/source predicates")
 need(worker["row_names"]==[r["name"] for r in rows],"every original case name")
 custody=parse(custody_raw);before=parse(files["actual/complete-private-before.json"]);after=parse(files["actual/complete-private-after.json"])
 need(before==after==custody and files["actual/complete-private-before.json"]==files["actual/complete-private-after.json"],"every complete original before/after custody scalar and byte")
 need(custody["status"]=="PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX" and custody["files"]==len(custody["whole_private_installation"])==17467 and custody["official_members"]==len(custody["whole_official_member_comparisons"])==12567 and custody["logical_bytes"]==1143467578 and custody["all_complete_inputs_unchanged"] and custody["original_file_modes_and_all_single_links_checked"] and custody["config_path"]==environment_path and custody["config_sha256"]==environment_pin["sha256"] and custody["private_prefix"]==prefix and custody["reference_repository"]==repository and custody["processes_started"]==0 and not custody["Torch_executed"] and not custody["native_executed"],"entire original physical custody scope")
 for name,row in custody["whole_private_installation"].items():private_row(name,row,prefix);known[row["path"]]=row
 need(sum(v["bytes"] for v in custody["whole_private_installation"].values())==custody["logical_bytes"],"all17467 byte counts summed exactly")
 for name,row in custody["whole_official_member_comparisons"].items():
  path_safe(name);installed=custody["whole_private_installation"]["lib/python3.12/site-packages/"+name]
  need(set(row)=={"bytes","sha256","installed_original_CI_mode","wheel_mode"} and {k:installed[k] for k in ("bytes","sha256")}=={k:row[k] for k in ("bytes","sha256")} and installed["mode"]==row["installed_original_CI_mode"] and type(row["wheel_mode"]) is int,"every official wheel member compared against whole private snapshot")
 need(len(custody["whole_source_inputs"])==499,"entire499 original custody source census")
 for path,row in custody["whole_source_inputs"].items():
  private_row(Path(path).name,row,str(Path(path).parent))
  if path in known:need(known[path]==row,"same exact overlapping original identity")
  known[path]=row
 need(provenance["actual_process"]["python"]==custody["whole_private_installation"]["bin/python3.12"],"actual private interpreter whole recorded inode/hash")
 environment_identity=outer["inputs"][environment_path];need({k:environment_identity[k] for k in ("bytes","sha256")}==environment_pin,"whole environment pin")
 if environment_path in known:need(known[environment_path]==environment_identity,"environment whole original custody identity")
 known[environment_path]=environment_identity
 input_counts={}
 for label,inputs in (("outer",outer["inputs"]),("worker",worker["inputs"]),("eleven",provenance["inputs"]),("fixed_sources",outer["fixed_sources"])):
  for path,row in inputs.items():
   need(path in known,"original input covered by whole archive/custody "+path)
   expected=known[path];need(row==expected if "identity" in row else row=={k:expected[k] for k in ("bytes","sha256")},"entire declared original input "+path)
  input_counts[label]=len(inputs)
 for name in ("before","after"):need(outer[name]==known[root+"/actual/complete-private-"+name+".json"],"exact original custody file device/inode/mode/size/nanosecond identity")
 need(outer["private_files"]==17467 and outer["official_members"]==12567,"same whole coordinator custody census")
 original_terminal=terminal(raws["original-reference-terminal.json"],raws["original-reference-streams.json"],"1a28a1e452d-774e-5eb3")
 reuse=retired_reference_addresses(rows,numerical["rows"])
 reuse_raw=(exact(reuse)+"\n").encode();need(parse(reuse_raw)==reuse,"all captured address reuse values remain exact");(output/"reference-address-reuse.json").write_bytes(reuse_raw)
 controls=[]
 def rejected(label,fn):
  try:fn()
  except (ValueError,zlib.error,json.JSONDecodeError):controls.append(dict(name=label,rejected=True));return
  raise ValueError("negative control accepted: "+label)
 rejected("duplicate JSON key",lambda:parse(b'{"a":1,"a":2}'))
 rejected("nonfinite JSON constant",lambda:parse(b'{"a":NaN}'))
 rejected("truncated original numerical gzip",lambda:single_gzip(numeric_gzip[:-1],9051342))
 rejected("extra bytes after original gzip",lambda:single_gzip(numeric_gzip+b"x",9051342))
 control=parse(b'{"a":9007199254740993,"b":0.1000000000000000000000000000000001}')
 need(control["a"]==9007199254740993 and control["b"]==decimal.Decimal("0.1000000000000000000000000000000001") and parse(exact(control))==control,"exact integer/decimal sentinel")
 row_results=[];all_counts=typed_counts(numerical)
 for sample,row in zip(rows,numerical["rows"],strict=True):
  raw=(exact(row)+"\n").encode();need(parse(raw)==row,"whole exact independently reencoded row")
  row_results.append(dict(id=sample["id"],name=sample["name"],input_sha256=row["input_sha256"],events=len(row["results"]),backwards=row["actual_backward_calls"],errors=sum(e["status"]=="error" for e in row["results"]),mutations=row["actual_mutation_calls"],releases=sum(a.startswith("release_") for a in sample["actions"]),whole_exact_row=pin(raw),typed_counts=typed_counts(row)))
 need(sum(r["releases"] for r in row_results)==24 and len(row_results)==160,"all160 rows and24 original release events")
 original_none=[dict(case=sample["id"],event=i,side=side) for sample,row in zip(rows,numerical["rows"],strict=True) for i,event in enumerate(row["results"]) if event["action"].startswith("release_") for side,label in enumerate(("left","right")) if event["before"][label] is not None and event["after"][label] is None]
 need(len(original_none)==16,"all16 real no-gradient public absences preserved")
 source_functions={n.name:pin(ast.get_source_segment(reader_text,n).encode()) for n in reader_nodes};source_functions["reference_value"]=pin(ast.get_source_segment(model_text,model_nodes[0]).encode())
 for name,raw in files.items():need(read(artifacts/name)==raw and stat.S_IMODE((artifacts/name).stat().st_mode)==manifest["files"][name]["mode"],"every restored artifact reread unchanged")
 need(read(args.inputs)==input_raw and read(args.custody)==custody_input_raw,"whole immutable reconstruction inputs reread")
 for name,row in config["frozen_records"].items():need(read(row["path"])==raws[name],"all whole external frozen records unchanged")
 for descriptor in config["transports"].values():
  for row in descriptor["parts"]:want(read(row["path"]),row["pin"],"all original transport responses unchanged")
 for name in small["files"]:need(read(Path(config["recovered_root"])/name)==files[name],"all57 original recovery inputs unchanged")
 need(read(config["numeric_path"])==numeric_raw and read(config["numeric_gzip_path"])==numeric_gzip and read(config["small_packet_path"])==small_raw and read(config["small_gzip_path"])==small_gzip,"both complete original transport outputs unchanged")
 need(AUDIT==dict(process_attempts=0,network_attempts=0,Torch_import_attempts=0) and "torch" not in sys.modules,"pure independent completed-data reader")
 report=dict(schema="heptatorch.singlelinear160.complete-reference-independent-lossless-readback.r156.v1",status="PASS_COMPLETE_REFERENCE160_LOSSLESS_TYPED_ROWS_AND_CUSTODY",
  original_reference_terminal=original_terminal,original_data_transport_terminal_independently_joined=False,original_reference_root=root,restored_root=str(artifacts),
  file_count=60,payload_bytes=36349269,all60_original_bytes_and_modes_reconstructed=True,all60_restored_files_reread=True,files=reconstructed,
  independent_complete_census=pin(manifest_raw),original_transport_report=pin(raws["archive-report.json"]),independently_reconstructed_archive=pin(rebuilt_archive),whole_reconstructed_tar=pin(tar_raw),
  original_transport_was_single_tar=False,all60_reconstructed_tar_members_and_modes_reread=True,original_empty_directory_census_claimed=False,
  content_addressed_reconstruction=True,numeric=pin(numeric_raw),numeric_gzip=pin(numeric_gzip),numeric_transport_fragments=numeric_parts,small_packet=pin(small_raw),small_gzip=pin(small_gzip),small_transport_fragments=small_parts,
  custody=pin(custody_raw),private_records=17467,official_member_comparisons=12567,custody_source_records=499,private_logical_bytes=1143467578,
  complete_before_after_all_entries_equal=True,all_original_captured_nanosecond_integers_preserved=True,whole_original_actual_input_census=input_counts,
  actual_worker_pid=receipt["pid"],actual_worker_argv=command,actual_worker_receipt_raw=pin(files["actual/process/runner.json"]),original_worker_stdout=pin(files["actual/process/runner.stdout"]),original_worker_stderr=pin(files["actual/process/runner.stderr"]),
  original_eleven_recorded_metadata_predicates_recomputed=eleven,original_environment=environment_pin,original_source_admission=pin(files["source-admission.json"]),original_source_admission_reexecuted_pure=True,complete_source_ast=source_ast,
  whole_original_native_source_capsule=pin(native_packet_raw),whole_reader=pin(reader_text.encode()),whole_model=model_proof["effective"],whole_model_inverse_exact=True,pure_function_sources=source_functions,whole_pure_basis_unchanged_in_corrected_observer=unchanged_pure_basis,
  original_read_reference_function_executed=False,complete_original_validation_block_reexecuted=False,recorded_provenance_and_all11_relations_recomputed=True,
  cases=160,events=counts["events"],backwards=counts["backwards"],errors=counts["errors"],mutations=counts["mutations"],releases=24,rows=row_results,original_released_constant_None=original_none,
  ended_reference_lifetimes=reuse["ended_source_lifetimes"],reference_address_reuse=pin(reuse_raw),reference_address_reuse_cases=[r["case"] for r in reuse["address_reuse_events"]],raw_TensorImpl_address_is_permanent_identity=False,observer_address_mapping_correctness_proved=False,
  exact_numeric_json=all_counts,exact_custody_json=typed_counts(custody),exact_manifest_json=typed_counts(manifest),parser_negative_controls=controls,
  Python_int_and_Decimal_only=True,numerical_record_binary_float_conversions=0,all_actual_version_object_lifetime_and_logical_physical_bytes_read=True,
  new_reference_or_native_execution=False,new_private_installation_scan=False,native_qualification=False,full_pytorch_rewrite_complete=False,
  scope="Only the original completed160-reference artifacts. Original physical identities remain captured data; restored files have new inodes. No read_reference/current-installation verification or observer execution. Four source lifetimes ended before their addresses were reused by new gradient objects.",audit=AUDIT)
 (output/"report.json").write_bytes(encode(report));(output/"manifest.json").write_bytes(manifest_raw)
 (output/"original-source-admission-reread.json").write_bytes(encode(source_report))
 print(json.dumps(dict(status=report["status"],report=pin(encode(report)),cases=160,events=counts["events"],files=60,payload_bytes=36349269,archive=pin(rebuilt_archive),address_reuse_cases=report["reference_address_reuse_cases"],audit=AUDIT),sort_keys=True),flush=True)
if __name__=="__main__":main()
