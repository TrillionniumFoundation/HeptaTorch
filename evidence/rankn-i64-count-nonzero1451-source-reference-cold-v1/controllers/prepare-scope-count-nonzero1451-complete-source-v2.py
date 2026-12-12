#!/usr/bin/env python3
"""Create-only count158 SOURCE v2 with complete typed diagnostic inverse; no compiler/native/Torch."""
from pathlib import Path
import hashlib,importlib.util,json,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
T=B/"HeptaTorch/tools/current_runtime"
PAYLOAD=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-count-nonzero158-complete-source-payload-v2.json")
PAYLOAD_SHA="0dafe1a8a64a23dfdcba3380dcb86bac481de8cd2a22b9eed262d2309a665823"
Q=T/"rankn_i64_count_nonzero_v2"
O=B/"rankn-i64-count-nonzero-draft-v1/source-v2"
READS={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
 raw=path.read_bytes();b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"complete stable input")
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(path))
 meta=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in READS or READS[str(path)]==meta,"stable input identity");READS[str(path)]=meta;return raw
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode);need(read(path,sha(raw))==raw and stat.S_IMODE(path.stat().st_mode)==mode,"published bytes and explicit mode")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def load(path,pin,name):
 raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","resource.prlimit","resource.setrlimit"):raise RuntimeError("source-only refuses execution or resource change")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("source-only refuses Torch")
def eq(a,b,message):
 need(json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False),message)
def stream_pin(item):
 path=Path(item["path"]);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==item["bytes"],"complete large input")
 h=hashlib.sha256();size=0
 with path.open("rb")as f:
  while True:
   block=f.read(1024*1024)
   if not block:break
   size+=len(block);h.update(block)
 b=path.lstat();fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(fields(a)==fields(b)and size==item["bytes"]and h.hexdigest()==item["sha256"],"entire large input SHA")
 return dict(path=str(path),bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode))
def authority(item,job,stdout_size,stderr_size,expected_request=None):
 raw=read(item["path"],item["sha256"]);need(len(raw)==item["bytes"],"complete raw H authority")
 a=json.loads(raw);need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]==job,"exact H envelope")
 need(all(type(a[x])is str for x in("launch_raw","terminal_raw"))and type(a["output_pages_raw"])is list and a["output_pages_raw"]and all(type(x)is str for x in a["output_pages_raw"]),"unmodified original H text fields")
 launch=json.loads(a["launch_raw"]);terminal=json.loads(a["terminal_raw"])
 need(launch["job"]["id"]==job and launch["job"]["launch_state"]=="launched"and launch["launch"]["ok"]is True,"actual original launch")
 need(terminal["job_id"]==job and terminal["state"]=="succeeded"and type(terminal["exit_code"])is int and terminal["exit_code"]==0 and terminal["timed_out"]is False and terminal["cancelled"]is False and terminal["output_complete"]is True and terminal["output_durable"]is True and terminal["terminal_publication_confirmed"]is True,"actual successful durable terminal")
 request=a["request"];need(launch["job"]["idempotency_key"]==request["idempotency_key"]and launch["job"]["host"]==request["host"]and launch["job"]["executable"]==request["executable"]and launch["job"]["args"]==request["args"]and launch["job"]["cwd"]==request["cwd"]and set(launch["job"]["env_keys"])==set(request["env"]),"complete original launch binding")
 if expected_request is not None:eq(request,expected_request,"approved entire original request")
 pieces={"stdout":bytearray(),"stderr":bytearray()};eof={"stdout":False,"stderr":False};sizes={"stdout":stdout_size,"stderr":stderr_size}
 for raw_page in a["output_pages_raw"]:
  page=json.loads(raw_page);need(page["job_id"]==job,"exact original output job")
  for name in("stdout","stderr"):
   part=page[name];need(type(part["text"])is str and type(part["bytes_hex"])is str,"original output text and hex")
   data=bytes.fromhex(part["bytes_hex"]);need(data==part["text"].encode(),"entire original text/hex")
   need(type(part["offset"])is type(part["next_offset"])is type(part["size"])is int and part["offset"]==len(pieces[name])and part["next_offset"]==part["offset"]+len(data)and part["size"]==sizes[name],"continuous exact original stream offsets and full size")
   need(not eof[name]or len(data)==0,"no bytes after EOF")
   pieces[name].extend(data);need(type(part["eof"])is bool and(part["eof"]is False or len(pieces[name])==sizes[name]),"EOF only at full stream")
   eof[name]=part["eof"]
 for name in("stdout","stderr"):
  need(eof[name]and len(pieces[name])==sizes[name]and terminal["log_bytes"][name]=={"seen":sizes[name],"stored":sizes[name]}and terminal["log_truncated"][name]is False and terminal["log_errors"][name]is None and terminal["log_synced"][name]is True,"complete seen/stored/EOF/error-free original stream")
 return a,bytes(pieces["stdout"]),bytes(pieces["stderr"])
def project_inverse():
 proof=json.loads(read(Q/"project-derivation.json"))
 need(proof["HIA_body_bytes_changed"]==0 and len(proof["changes"])==2,"only project/protocol freezing changes")
 for row in proof["changes"]:
  after=read(Q/row["path"],row["after_sha256"]);before=read(Q/row["before"],row["before_sha256"])
  need(len(after)==row["after_bytes"]and len(before)==row["before_bytes"],"full before/after lengths")
  forward=before
  for edit in row["edits"]:
   x=edit["before"].encode();y=edit["after"].encode();need(edit["count"]==1 and forward.count(x)==1 and x!=y,"exact forward module edit");forward=forward.replace(x,y,1)
  need(forward==after,"whole forward module")
  reverse=after
  for edit in reversed(row["edits"]):
   x=edit["before"].encode();y=edit["after"].encode();need(reverse.count(y)==1,"exact inverse module edit");reverse=reverse.replace(y,x,1)
  need(reverse==before,"whole original module inverse")
 return proof
def source_v2_inverse():
 d=json.loads(read(Q/"source-v2-derivation.json"));oldq=Path(d["original_directory"])
 need(d["HIA_changes"]==0 and d["source_sha256"]=="fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621"and d["source_controls"]==20 and d["source_refusals"]==40 and d["partition_units"]==28,"diagnostic-only successor scope")
 need(len(d["original_files"])==22 and len(d["changed"])==1 and d["changed"][0]["name"]=="source_controls.py","complete original22 source mapping")
 need({str(x.relative_to(oldq))for x in oldq.rglob("*")if x.is_file()}=={x["name"]for x in d["original_files"]},"exact original failed source directory")
 for row in d["original_files"]:
  raw=read(oldq/row["name"],row["sha256"]);need(len(raw)==row["bytes"]and stat.S_IMODE((oldq/row["name"]).stat().st_mode)==0o644,"original complete source bytes/mode")
  if row["name"]!="source_controls.py":need(read(Q/row["name"],row["sha256"])==raw,"all other original source files unchanged")
 item=d["changed"][0];before=read(Q/item["before_path"],item["before_sha256"]);after=read(Q/item["name"],item["after_sha256"])
 need(before==read(oldq/item["name"],item["before_sha256"])and len(before)==item["before_bytes"]and len(after)==item["after_bytes"],"entire original diagnostic module")
 forward=before
 for edit in item["edits"]:
  x=edit["before"].encode();y=edit["after"].encode();need(edit["count"]==1 and forward.count(x)==1,"single diagnostic forward edit");forward=forward.replace(x,y,1)
 need(forward==after,"whole diagnostic forward")
 reverse=after
 for edit in reversed(item["edits"]):
  x=edit["before"].encode();y=edit["after"].encode();need(reverse.count(y)==1,"single diagnostic inverse edit");reverse=reverse.replace(y,x,1)
 need(reverse==before,"whole diagnostic inverse")
 aitem=d["failed_original_authority"];raw=read(aitem["path"],aitem["sha256"]);need(len(raw)==aitem["bytes"],"original failure raw authority complete")
 a=json.loads(raw);need(a["schema"]=="heptatorch.original-H-authority.v1"and a["job_id"]==aitem["job_id"],"original failure job")
 st=json.loads(a["terminal_raw"]);la=json.loads(a["launch_raw"])
 need(st["job_id"]==la["job"]["id"]==a["job_id"]and st["state"]=="failed"and st["exit_code"]==1 and st["timed_out"]is False and st["cancelled"]is False and st["output_complete"]is True and st["output_durable"]is True,"actual original source failed")
 need(len(a["output_pages_raw"])==1,"whole original failure page");page=json.loads(a["output_pages_raw"][0]);need(page["job_id"]==a["job_id"],"failure page job")
 for n,size in(("stdout",0),("stderr",2754)):
  part=page[n];data=part["text"].encode();need(data==bytes.fromhex(part["bytes_hex"])and part["offset"]==0 and part["next_offset"]==part["size"]==len(data)==size and part["eof"]is True and st["log_bytes"][n]=={"seen":size,"stored":size}and st["log_errors"][n]is None and st["log_synced"][n]is True and st["log_truncated"][n]is False,"complete original failed stream")
 need(page["stderr"]["text"].endswith("TypeError: Object of type set is not JSON serializable\n"),"exact actual diagnostic failure")
 original_v1=read(B/"continuation-inputs/prepare-scope-count-nonzero1451-complete-source-v1.py","9056345ec674e0f7677cd0e397a3b4620003a9e1d3a0fbbf2cf699b517adbf73")
 old_derivation=json.loads(read(B/"continuation-inputs/prepare-scope-count-nonzero1451-complete-source-v1-derivation.json","f3fb21834d0177ea08e4e3048c591eba2eff57ddde48f172a99055dcac8d1700"))
 restored=original_v1
 for edit in reversed(old_derivation["edits"]):
  x=edit["before"].encode();y=edit["after"].encode();need(restored.count(y)==edit["count"]==1,"original v1-to1445 inverse");restored=restored.replace(y,x,1)
 need(restored==read(old_derivation["original"]["path"],old_derivation["original"]["sha256"]),"complete original controller ancestry")
 return d

def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic();controller=read(Path(__file__));payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
 need(payload["schema"]=="heptatorch.count158.complete-source-payload.v1"and payload["directory"]==str(Q)and payload["output"]==str(O)and payload["expected_functions"]==1451 and payload["expected_parent_functions"]==1445,"exact new source scope")
 derivation_path=B/"continuation-inputs/prepare-scope-count-nonzero1451-complete-source-v2-derivation.json"
 derivation=json.loads(read(derivation_path));restored=controller
 for edit in reversed(derivation["edits"]):
  x=edit["before"].encode();y=edit["after"].encode();need(edit["count"]==1 and restored.count(y)==1,"entire source-controller inverse occurrences");restored=restored.replace(y,x,1)
 original_controller=read(B/"continuation-inputs/prepare-scope-count-nonzero1451-complete-source-v1.py","9056345ec674e0f7677cd0e397a3b4620003a9e1d3a0fbbf2cf699b517adbf73")
 need(restored==original_controller and derivation["original_complete_text"].encode()==restored and derivation["derived"]["sha256"]==sha(controller),"complete failed-v1 source-controller inverse")
 Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["files"]:
   name=row["name"];need(name not in names and not Path(name).is_absolute()and".."not in Path(name).parts,"unique relative source path");names.add(name)
   raw=row["text"].encode();need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"complete source payload")
   if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
   need(type(row["mode"])is int and row["mode"]==0o644,"fixed source mode");write(Q/name,raw,row["mode"])
  need(len(names)==25,"all25 complete preparation files")
  diagnostic_source_inverse=source_v2_inverse()
  need({str(x.relative_to(Q))for x in Q.rglob("*")if x.is_file()}==names and all(not x.is_symlink()for x in Q.rglob("*")),"exact whole source directory")
  pins={r["name"]:r["sha256"]for r in payload["files"]};binding=json.loads(read(Q/"reference-binding.json",pins["reference-binding.json"]))
  intent=json.loads(read(Q/"reference-intent.json",pins["reference-intent.json"]))
  refauth,refout,referr=authority(binding["reference_authority"],"1a26af8257c-10ced-f6c5",6851,0,intent["request"])
  report=json.loads(read(binding["reference_report"]["path"],binding["reference_report"]["sha256"]))
  eq(json.loads(refout.decode().splitlines()[-1]),report,"actual final reference report and physical report")
  censusauth,censusout,censuserr=authority(binding["census_authority"],"1a26b09c25c-10ced-f75d",5038,0)
  census=json.loads(read(binding["census_report"]["path"],binding["census_report"]["sha256"]));eq(json.loads(censusout),census,"actual full census output and physical report")
  need(census["cases"]==82274 and census["success"]==55382 and census["rejected"]==26892 and census["actual_output_initial_versions"]=={"0":55382}and census["actual_output_mutation_version_deltas"]=={"1":55382}and census["actual_observation_refusals"]==20 and census["actual_observation_positive_controls"]==2 and census["bound_original_custody_11_and12567"]is True and census["HIA_executed"]is False and census["native_executed"]is False,"actual complete fixed observation scope")
  reference_contract=json.loads(read(binding["reference_contract"]["path"],binding["reference_contract"]["sha256"]));refq=Path(binding["reference_contract"]["path"]).parent
  need(len(reference_contract["local_inputs"])==10 and reference_contract["cases"]==82274 and reference_contract["cases_sha256"]==intent["cases_sha256"],"all10 fixed reference source inputs")
  for name,pin in reference_contract["local_inputs"].items():read(refq/name,pin)
  need(all(x is True for x in report["custody"]["original_eleven_checks"].values())and len(report["custody"]["original_eleven_checks"])==11 and report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567,"actual original11 and12567 custody")
  large=[stream_pin(binding[role])for role in("observations","all_case_census")]
  project_inverse_proof=project_inverse()
  p=load(Q/"project.py",pins["project.py"],"count1451_frozen_composer")
  inputs,parent_proof=p._inputs(read);parent=inputs[p.PARENT];candidate=p._construct(parent,inputs);proof=p._proof(candidate,inputs,parent_proof)
  need(len(candidate)==payload["expected_source_bytes"]and sha(candidate)==payload["expected_source_sha256"]and len(p.functions(candidate))==1451,"source length/count/fullSHA")
  need(p._recover(candidate,inputs)==parent and proof["complete_parent_inverse"]is True and proof["unchanged_parent_functions"]==1444,"entire1445 inverse and1444 unchanged bodies")
  need(proof["old138_and_155_156_157_unchanged"]is True and proof["whole_singleton_copy_component_unchanged"]is True and proof["direct_count_no_singleton_copy_branch"]is True and proof["native_qualification_transferred"]is False,"existing public core and direct count retained")
  toolkit=T/"tensor_rankn_unified1396_v2";build_path=toolkit/"build_portable.py";part_path=toolkit/"partition_portable.py"
  build=load(build_path,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","count1451_original_fixed_builder")
  part=load(part_path,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","count1451_original_fixed_partitioner")
  rng=read(T/"source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,"rankn_count_nonzero1451")
  need(len(units)==28,"same complete28 partition denominator")
  partition=O/"partition";partition.mkdir();write(O/"aggregate.hepta",candidate);write(partition/"runtime.hepta",candidate)
  entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="rankn_count_nonzero1451",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  need(checked==candidate and len(checked_units)==len(units)and summary["complete_core_bodies_matched"]==1451,"fixed parser/import-signature/unit coverage")
  maximum=0
  for name,body in p.functions(candidate).items():
   for match in re.finditer(rb"^block \w+\(([^)]*)\)",body,re.M):
    count=0 if not match[1]else len(match[1].split(b","));maximum=max(maximum,count);need(count<=16,"fixed16 block parameter ceiling")
  controls=load(Q/"source_controls.py",pins["source_controls.py"],"count1451_exact_source_controls")
  baseline_diagnostic=controls.complete_diagnostic_roundtrip(parsed)
  dump(O/"complete-baseline-parser-diagnostic.json",dict(encoding="typed-python-diagnostic.v1",whole_roundtrip=True,diagnostic=baseline_diagnostic))
  control_report=controls.run(p,inputs,parent_proof,candidate,O/"controls",build,write,dump)
  need(control_report["variants"]==20 and control_report["refusals"]==40 and control_report["mutant_native_execution"]is False and control_report["mutant_HIA_execution"]is False,"full20/40 identity controls only")
  need(all(row["parser_whole_roundtrip"]is True and row["parser_encoding"]=="typed-python-diagnostic.v1"for row in control_report["outcomes"]),"all20 complete typed parser diagnostics")
  dump(O/"source-controls.json",control_report)
  dump(O/"source-v2-diagnostic-inverse.json",diagnostic_source_inverse)
  dump(partition/"partition.json",dict(status="PASS_FIXED_COMPLETE_SOURCE_PARTITION_ONLY",summary=summary,limits=build.LIMITS,maximum_block_arguments=maximum,compiler_executed=False,full_HIA_semantics_claimed=False))
  contract=dict(schema="heptatorch.rankn-i64-count-nonzero1451.source-contract.v2",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1451,parent_source_sha256=sha(parent),parent_source_bytes=len(parent),parent_functions=1445,parent_directory=str(p.PARENT_DIRECTORY),parent_project_sha256=p.CONFIG["parent_project_sha256"],parent_contract_sha256=p.CONFIG["parent_contract_sha256"],local_inputs=pins,local_modes={row["name"]:row["mode"]for row in payload["files"]},changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],unchanged_parent_functions=1444,complete_parent_inverse=True,whole_existing_function_inverses=5,all138_155_156_157_bodies_unchanged=True,whole_singleton_component_unchanged=True,direct_count_not_value_copy=True,opcode=158,wire_version=1,wire_action=1,input_dtype=2,output_dtype=2,rank_domain=[0,64],noAD=True,keepdim=False,reference_cases=82274,reference_successes=55382,reference_rejections=26892,reference_binding_sha256=pins["reference-binding.json"],compiler_executed=False,native_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,whole_schema_qualification=0,whole_schema_denominator=2590,source_only_controls=20,source_identity_refusals=40,units_planned=len(units),unit_limits=build.LIMITS,full_HIA_semantics_claimed=False)
  contract["complete_parser_diagnostic_roundtrips"]=21;contract["diagnostic_encoding"]="typed-python-diagnostic.v1";contract["failed_source_v1_preserved"]=True;contract["HIA_changes_from_v1"]=0;contract["source_v2_derivation_sha256"]=pins["source-v2-derivation.json"]
  contract["source_controller_sha256"]=sha(controller);contract["source_controller_derivation_sha256"]=sha(read(derivation_path));contract["source_payload_sha256"]=PAYLOAD_SHA
  dump(Q/"source-contract.json",contract);dump(O/"source-contract.json",contract);dump(O/"source-proof.json",proof)
  dump(O/"large-reference-inputs.json",large);dump(O/"inactive-project-complete-inverse.json",project_inverse_proof)
  write(O/"source-controller.py",controller);write(O/"source-controller-origin.py",original_controller);write(O/"source-controller-derivation.json",read(derivation_path));write(O/"source-payload.json",read(PAYLOAD,PAYLOAD_SHA))
  dump(O/"parent-proof.json",dict(parent_contract=json.loads(read(p.PARENT_DIRECTORY/"source-contract.json",p.CONFIG["parent_contract_sha256"])),whole_parent_inverse_sha256=sha(p._recover(candidate,inputs)),all_old_qualifications_transferred=False))
  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all physical inputs unchanged")
  need({str(x.relative_to(Q))for x in Q.rglob("*")if x.is_file()}==names|{"source-contract.json"},"exact26 production files including contract")
  dump(O/"input-inventory.json",READS)
  result=dict(status="PASS_COUNT_NONZERO1451_COMPLETE_SOURCE_WHOLE1445_INVERSE_PARTITION_AND20_SOURCE_VARIANTS_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1451,parent_source_sha256=sha(parent),parent_functions=1445,project_sha256=pins["project.py"],source_contract_sha256=sha(read(Q/"source-contract.json")),whole1445_inverse=True,unchanged_parent_functions=1444,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],whole_existing_function_inverses=5,inactive_project_protocol_inverses=2,all138_155_156_157_unchanged=True,source_variants=20,source_identity_refusals=40,source_inputs=len(proof["inputs"]),production_files=26,complete_parser_diagnostic_roundtrips=21,failed_source_v1_preserved=True,HIA_changes_from_v1=0,partition_units=len(units),maximum_block_arguments=maximum,fixed_limits=build.LIMITS,source_proof_sha256=sha(read(O/"source-proof.json")),input_inventory_sha256=sha(read(O/"input-inventory.json")),manifest_sha256=sha(read(partition/"manifest.json")),controls_sha256=sha(read(O/"source-controls.json")),actual_reference_cases_bound=82274,actual_reference_successes=55382,actual_reference_rejections=26892,reference_observations_reexecuted=False,compiler_executed=False,native_executed=False,Torch_executed=False,native_qualification_transferred=False,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  if not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_SOURCE_COMPOSITION_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False))
  raise
if __name__=="__main__":main()
