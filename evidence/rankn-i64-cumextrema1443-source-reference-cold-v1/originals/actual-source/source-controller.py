#!/usr/bin/env python3
"""Install explicit1443 cumulative extrema over1437; retain complete prior157 source and all original source budgets."""
from pathlib import Path
import argparse,hashlib,json,stat,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_v2"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
PARENT=B/"rankn-i64-cumprod-draft-v1/source-v1/aggregate.hepta"
REF=B/"rankn-i64-cumextrema-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_reference_v1"
WATCH={}
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.lstat();identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(identity(a)==identity(b)and len(raw)==a.st_size,"complete stable input")
 need(pin is None or sha(raw)==pin,"complete input identity: "+str(path))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,"unchanged bytes/mode")
 WATCH[str(path)]=row;return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 need(path.read_bytes()==raw,"whole create-only output")
def module(path,pin,name):
 raw=read(path,pin);m=type(sys)(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def mcp(raw):return json.loads(next(x["text"]for x in raw["content"]if x["type"]=="text"))
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated fixed Python3.12")
 own=read(Path(__file__),a.expected_self_sha256);payload=json.loads(read(a.input,a.expected_input_sha256))
 need(payload["schema"]=="heptatorch.rankn-i64-cumextrema.source-install.v2"and Path(payload["root"])==Q,"exact new source root")
 need(not Q.exists()and not a.output.exists(),"new immutable source and output")
 need(set(payload["files"])==set(payload["pins"])and len(payload["files"])==45,"exact source payload census")
 for name,text in payload["files"].items():
  p=Path(name);need(not p.is_absolute()and ".."not in p.parts and p.parts,"safe relative source name")
  raw=text.encode();meta=payload["pins"][name];need(len(raw)==meta["bytes"]and sha(raw)==meta["sha256"],"full source leaf pin")
  if p.suffix==".py":compile(raw,str(Q/p),"exec",dont_inherit=True,optimize=0)
 Q.mkdir(parents=True);a.output.mkdir(parents=True);start=time.monotonic()
 for name,text in payload["files"].items():
  path=Q/name;write(path,text.encode());path.chmod(0o644)
 for name,meta in payload["pins"].items():read(Q/name,meta["sha256"])
 auth_raw=read(REF/"actual-authority-raw-v1.json","047a9c8440f1106b34791c7e5349bc5481c44d1a3eb8183f3f37ed6ecba250c3")
 auth=json.loads(auth_raw);need(auth["schema"]=="heptatorch.original-H-authority.v1","exact reference authority schema")
 st=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"])
 job="1a26a41b4f3-10ced-ed9a"
 need(auth["job_id"]==st["job_id"]==launch["job"]["id"]==job,"same actual independent reference")
 need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]and not st["timed_out"]and not st["cancelled"],"complete actual reference terminal")
 streams={kind:bytearray()for kind in("stdout","stderr")};finished={kind:False for kind in streams}
 need(type(auth["output_pages_raw"])is list and bool(auth["output_pages_raw"]),"all raw reference output pages")
 for page_text in auth["output_pages_raw"]:
  need(type(page_text)is str,"original H text preserved");page=json.loads(page_text);need(page["job_id"]==job,"same reference log identity")
  for kind in streams:
   row=page[kind];raw=row["text"].encode();size=st["log_bytes"][kind]["stored"]
   need(row["offset"]==len(streams[kind])and row["next_offset"]==row["offset"]+len(raw)and row["size"]==size and bytes.fromhex(row["bytes_hex"])==raw,"whole original H contiguous stream")
   need(not finished[kind]or(len(raw)==0 and row["eof"]and row["offset"]==size),"no data after original EOF")
   need(row["eof"]==(row["next_offset"]==size),"original EOF boundary");streams[kind].extend(raw);finished[kind]=row["eof"]
 for kind,data in streams.items():
  need(finished[kind]and st["log_bytes"][kind]["stored"]==st["log_bytes"][kind]["seen"]==len(data)and st["log_synced"][kind]and not st["log_truncated"][kind]and st["log_errors"][kind]is None,"complete durable reference stream")
 ref_raw=read(REF/"report.json","46dfb0d7bd924d800b50738fe46a0bec9c7d60df39d4232383f368424dd6611e");ref=json.loads(ref_raw)
 need(json.loads(streams["stdout"].decode().splitlines()[-1])==ref and not streams["stderr"],"actual fixed reference report binding")
 need(ref["cases"]==43264 and ref["counts"]["success"]==29736 and ref["counts"]["rejected"]==13528 and ref["custody"]["installed_before_members"]==ref["custody"]["installed_after_members"]==12567 and all(ref["custody"]["original_eleven_checks"].values()),"whole fixed reference scope/custody")
 rc=json.loads(read(REFQ/"reference-contract.json","373505a17318a986f606cc095ff5bfdfcf514f1c7b711593a683d9ee242bca0e"))
 need(rc["cases"]==43264 and rc["matrix"]["geometries"]==1691 and rc["cases_sha256"]==ref["cases_sha256"],"fixed independent required-axis cumulative extrema input matrix")
 need({p.relative_to(REFQ).as_posix()for p in REFQ.rglob("*")if p.is_file()}==set(rc["local_inputs"])|{"reference-contract.json"},"complete41 reference source census")
 for name,pin in rc["local_inputs"].items():read(REFQ/name,pin)
 observed=read(REF/"observations.jsonl","f977fa76d901fcee0ae171d1fd71fd0e2b7a90d24953501b947baa46b09ab883")
 need(len(observed)==348216564==ref["observations"]["bytes"]and sha(observed)==ref["observations"]["sha256"],"whole actual cumulative extrema reference bytes")
 census=json.loads(read(B/"scope-cumextrema157-observation-census-v1/report.json","ddf6e2dcf5259a03260e6f92b01732989da68f414c38f474cb988ac2f6ce6f5d"))
 need(census["cases"]==43264 and census["reference_observations"]["sha256"]==ref["observations"]["sha256"]and census["initial_result_version_pairs"]=={"(0, 0)":29736}and census["actual_result_version_deltas"]=={"(1, 1)":29736}and census["counts"]["values_words_checked"]==census["counts"]["indices_words_checked"]==766832 and census["counts"]["tied_prefix_steps"]==247010 and census["counts"]["two_output_version_witnesses"]==59472 and census["all_original_bytes_modes_unchanged"],"complete real paired-reference semantic observation census")
 derivation=json.loads(read(Q/"composer-derivation.json",payload["pins"]["composer-derivation.json"]["sha256"]))
 restored=read(Q/"compose.py",payload["pins"]["compose.py"]["sha256"])
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete former composer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==read(Q/derivation["original_file"],derivation["original_sha256"]),"entire former source composer retained")
 prior_raw=read(Q/"origins/parent157-review-actual-authority.json",payload["pins"]["origins/parent157-review-actual-authority.json"]["sha256"]);prior=json.loads(prior_raw)
 terminal=json.loads(prior["terminal_raw"]);logs=json.loads(prior["output_pages_raw"][0]);census157=json.loads(read(Q/"origins/parent157-literal-review.json",payload["pins"]["origins/parent157-literal-review.json"]["sha256"]))
 need(prior["job_id"]==terminal["job_id"]==logs["job_id"]=="1a26a28079a-10ced-eaed"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"],"actual full parent157 literal/publication closure")
 need(json.loads(logs["stdout"]["text"])==census157 and census157["opcode157_constants"]=={"exha_amd_seed_group_2":['  boundary_58:u64 = const() {"value":157}']},"complete original actual non-dispatch literal census")
 for name in("finish_command","publish_tensor","shape_command_finish"):
  row=census157[name];need(len(row["text"].encode())==row["bytes"] and sha(row["text"].encode())==row["sha256"],"complete original publication function")
 need(logs["stdout"]["eof"]and logs["stderr"]["eof"]and logs["stderr"]["size"]==0 and logs["stdout"]["offset"]==0 and logs["stdout"]["next_offset"]==logs["stdout"]["size"]==terminal["log_bytes"]["stdout"]["seen"]==terminal["log_bytes"]["stdout"]["stored"]and logs["stdout"]["text"].encode()==bytes.fromhex(logs["stdout"]["bytes_hex"]),"entire original parent census stream")
 census_auth=read(B/"scope-cumextrema157-observation-census-v1/actual-authority-raw-v1.json","b31f7c3a7d0d454623715e98cbb9b3d7f4d572b9a701ab0cee43e5ddbcd8f241")
 write(a.output/"reference-observation-census-actual-authority.json",census_auth)
 original_wrapper=read(B/"continuation-inputs/admit-scope-rankn-i64-cumextrema1437-source-v1.py","32c00fc010969f72b62f01488c0890fb10dc14301cf367ccd99de32182e2d485")
 wd=json.loads(read(Path(__file__).with_name("admit-scope-rankn-i64-cumextrema1443-source-v2-derivation.json"),payload["source_controller_derivation_sha256"]))
 restored_wrapper=own
 for edit in reversed(wd["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored_wrapper.count(after)==1,"whole controller inverse occurrence");restored_wrapper=restored_wrapper.replace(after,before,1)
 need(restored_wrapper==original_wrapper and sha(own)==wd["derived_sha256"],"complete prior157 source controller inverse")
 write(a.output/"source-controller-origin.py",original_wrapper);write(a.output/"source-controller-derivation.json",js(wd))
 pin=payload["pins"]["compose.py"]["sha256"];composer=module(Q/"compose.py",pin,"cumextrema_complete_source_composer")
 candidate,proof=composer.compose()
 need(proof["functions"]==1443 and proof["complete_parent_inverse"]and proof["unchanged_parent_functions"]==1436,"complete new source structure")
 need(composer.recover_parent(candidate)==read(PARENT,composer.CONFIG["parent_source_sha256"]),"whole independent original1437 bytes")
 historical=composer.recover_prior157(candidate)
 need(historical==read(B/"rankn-i64-cumextrema-draft-v1/source-v1/aggregate.hepta","c5d752c4e6e04ba17c208c045289a2686cd0206ada5fa434921d80447ee7bdc0")and proof["whole_prior157_inverse_sha256"]==sha(historical),"whole prior157 source bytes retained")
 prior_report=json.loads(read(Q/"origins/prior157-source-report.json",payload["pins"]["origins/prior157-source-report.json"]["sha256"]))
 prior_auth=json.loads(read(Q/"origins/prior157-source-actual-authority.json",payload["pins"]["origins/prior157-source-actual-authority.json"]["sha256"]))
 prior_terminal=json.loads(prior_auth["terminal_raw"]);prior_launch=json.loads(prior_auth["launch_raw"]);prior_job="1a26a4a2761-10ced-ee5d"
 need(prior_auth["job_id"]==prior_terminal["job_id"]==prior_launch["job"]["id"]==prior_job and prior_terminal["state"]=="succeeded"and prior_terminal["exit_code"]==0 and prior_terminal["output_complete"]and prior_terminal["output_durable"]and not prior_terminal["timed_out"]and not prior_terminal["cancelled"],"complete historicalSOURCE terminal only; no qualification transfer")
 prior_streams={kind:bytearray()for kind in("stdout","stderr")};prior_eof={kind:False for kind in prior_streams}
 for page_text in prior_auth["output_pages_raw"]:
  page=json.loads(page_text);need(page["job_id"]==prior_job,"same historicalSOURCE log identity")
  for kind in prior_streams:
   row=page[kind];raw=row["text"].encode();total=prior_terminal["log_bytes"][kind]["stored"]
   need(row["offset"]==len(prior_streams[kind])and row["next_offset"]==row["offset"]+len(raw)and row["size"]==total and bytes.fromhex(row["bytes_hex"])==raw and row["eof"]==(row["next_offset"]==total),"complete contiguous historicalSOURCE stream")
   need(not prior_eof[kind]or(not raw and row["eof"]),"no later historicalSOURCE bytes");prior_streams[kind].extend(raw);prior_eof[kind]=row["eof"]
 for kind,raw in prior_streams.items():
  need(prior_eof[kind]and len(raw)==prior_terminal["log_bytes"][kind]["stored"]==prior_terminal["log_bytes"][kind]["seen"]and prior_terminal["log_synced"][kind]and not prior_terminal["log_truncated"][kind]and prior_terminal["log_errors"][kind]is None,"complete historicalSOURCE durable output")
 need(not prior_streams["stderr"]and json.loads(prior_streams["stdout"])==prior_report and prior_report["source_sha256"]==sha(historical)and prior_report["functions"]==1437 and prior_report["source_variants"]==18 and prior_report["source_refusals"]==36,"exact historicalSOURCE report preserved")
 bodies=composer.functions(candidate);after=composer.atoms()["after/command.hepta"];lane=bodies["rankn_i64_cumextrema_lane"];command=bodies["rankn_i64_cumextrema_command"];fill=bodies["rankn_i64_cumextrema_fill"];output=bodies["rankn_i64_cumextrema_output"];emit=bodies["rankn_i64_cumextrema_emit_response"]
 parent_bodies=composer.functions(composer.recover_parent(candidate))
 for name in("finish_command","publish_tensor","shape_command_finish"):need(parent_bodies[name]==census157[name]["text"].encode(),"complete actual publication closure equals this parent")
 mutations=[
 ("wrong-public-opcode",candidate.replace(after,after.replace(b'{"value":157}',b'{"value":156}',1),1)),
 ("changed-parent-function",candidate.replace(b"fn getw(",b"fn getw_damaged(",1)),
 ("missing-final-byte",candidate[:-1]),
 ("extra-source-function",candidate+b'fn unlisted_cumextrema() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n'),
 ("changed-prefix-operation",candidate.replace(lane,lane.replace(b"compare.ge(current_order,best_order)",b"compare.le(current_order,best_order)",1),1)),
 ("missing-preserved-dispatcher",candidate.replace(bodies["rankn_i64_cumextrema_previous_command"],b"",1)),
 ("first-prefix-selection-disabled",candidate.replace(lane,lane.replace(b"bool.or(first_word,later_extreme)",b"bool.and(first_word,later_extreme)",1),1)),
 ("cummax-first-instead-of-last-tie",candidate.replace(lane,lane.replace(b"compare.ge(current_order,best_order)",b"compare.gt(current_order,best_order)",1),1)),
 ("reserved-words-ignored",candidate.replace(command,command.replace(b"compare.eq(all_reserved,fi_zero)",b"compare.eq(fi_zero,fi_zero)",1),1)),
 ("empty-output-rejected",candidate.replace(fill,fill.replace(b"branch is_empty done() geometry",b"branch is_empty corrupt(em_s) geometry",1),1)),
 ("cummin-first-instead-of-last-tie",candidate.replace(lane,lane.replace(b"compare.le(current_order,best_order)",b"compare.lt(current_order,best_order)",1),1)),
 ("flattened-index-instead-of-axis",candidate.replace(lane,lane.replace(b"select(chosen,ac_position,ac_best_index)",b"select(chosen,ac_linear,ac_best_index)",1),1)),
 ("indices-write-overwrites-values",candidate.replace(lane,lane.replace(b"int.add.wrap(ac_indices,output_delta)",b"int.add.wrap(ac_values,output_delta)",1),1)),
 ("pair-payload-truncated",candidate.replace(emit,emit.replace(b'pair_bytes:u64 = const() {"value":16}',b'pair_bytes:u64 = const() {"value":8}',1),1)),
 ("second-output-reuses-first",candidate.replace(command,command.replace(b'indices:u64 = call(ai_s,ai_source,ai_dim) {"function":"rankn_i64_cumextrema_output"}',b'indices:u64 = int.add.wrap(ai_values,ai_zero)',1),1)),
 ("skip-first-output-error",candidate.replace(command,command.replace(b"compare.ne(values,av_zero)",b"compare.eq(values,av_zero)",1),1)),
 ("skip-second-output-error",candidate.replace(command,command.replace(b"compare.ne(indices,ai_zero)",b"compare.eq(indices,ai_zero)",1),1)),
 ("signed-order-disabled",candidate.replace(lane,lane.replace(b'const() {"value":9223372036854775808}',b'const() {"value":0}',1),1)),
 ("lost-inherited156-dispatch",candidate.replace(bodies["rankn_i64_cumextrema_previous_command"],read(Q/"origins/prior157/added/rankn_i64_cumextrema_previous_command.hepta","a4771b2d35aed4c46a4aeb49585b563e2e4649019c2f9615a35be7368c3fa20a"),1)),
 ("inherited156-product-changed-to-sum",candidate.replace(parent_bodies["rankn_i64_cumprod_lane"],parent_bodies["rankn_i64_cumprod_lane"].replace(b"int.mul.wrap(ac_acc,word)",b"int.add.wrap(ac_acc,word)",1),1))]

 controls=[]
 for name,changed in mutations:
  need(changed!=candidate,"actual complete source variant");reasons=[]
  for checker in(composer.recover_parent,composer.verify_source):
   try:checker(changed)
   except(ValueError,AssertionError)as e:reasons.append(str(e))
   else:raise AssertionError("unbound source accepted "+name)
  controls.append(dict(name=name,bytes=len(changed),sha256=sha(changed),refusals=reasons))
 write(a.output/"aggregate.hepta",candidate);write(a.output/"source-proof.json",js(proof));write(a.output/"source-controls.json",js(controls))
 read(P/"partition_portable.py","ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de")
 read(P/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
 read(P/"rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
 read(P/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 argv=[sys.executable,"-I","-S","-B",str(P/"partition_portable.py"),"--runtime",str(a.output/"aggregate.hepta"),"--rng",str(P/"rng03.hepta"),"--owners",str(P/"owners.hepta"),"--name","rankn-i64-cumextrema1443-v2","--prefix","rankn_i64_cumextrema1443","--output",str(a.output/"partition")]
 proc=subprocess.run(argv,capture_output=True,timeout=120,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"})
 write(a.output/"partition.stdout",proc.stdout);write(a.output/"partition.stderr",proc.stderr)
 write(a.output/"partition-process.json",js(dict(argv=argv,exit_code=proc.returncode,stdout_bytes=len(proc.stdout),stdout_sha256=sha(proc.stdout),stderr_bytes=len(proc.stderr),stderr_sha256=sha(proc.stderr))))
 need(proc.returncode==0 and not proc.stderr,"complete unchanged partition process")
 partition=json.loads(read(a.output/"partition/partition.json"))
 need(partition["functions"]==1443 and partition["source_sha256"]==sha(candidate)and not partition["compiler_executed"],"whole1443 source partition")
 contract=dict(schema="heptatorch.rankn-i64-cumextrema.source-contract.v2",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1443,parent_source_sha256=composer.CONFIG["parent_source_sha256"],parent_project_sha256=composer.CONFIG["parent_project_sha256"],parent_contract_sha256=composer.CONFIG["parent_contract_sha256"],parent_relative_directory="../rankn_i64_cumprod_v1",local_inputs={n:m["sha256"]for n,m in payload["pins"].items()},added_functions=composer.CONFIG["added"],changed_parent_functions=["command"],unchanged_parent_functions=1436,complete_parent_inverse=True,complete_prior157_inverse_sha256=sha(historical),five_prior157_kernel_bodies_unchanged=True,parent_qualification_transferred=False,prior157_qualification_transferred=False,previous_dispatcher_preserved=True,opcode=157,actions={"1":"cummax","2":"cummin"},packet_words=[157,1,"action1or2","handle","signed_dim",0,0,0],finite_input_domain="existing CPU no-gradient I64 geometry rank0..64",required_single_signed_dimension=True,inclusive_axis_scan=True,signed_comparison="xor2^63 then inclusive unsigned comparator",ties="last selected-axis index",every_source_logical_load_checked=True,empty_outputs_preserve_shape=True,same_shape_fresh_canonical_C=True,result_tensor_count=2,independent_output_Storage_and_Version=True,payload_words=["values_handle","indices_handle"],each_payload_handle_owns_one_reference=True,header_result_nonowning_duplicate=True,no_intermediate_arithmetic_tensor=True,no_allocations_after_fill_cache=True,fresh_result_versions=[0,0],reference_version_mutation_deltas=[1,1],reference_contract_sha256="373505a17318a986f606cc095ff5bfdfcf514f1c7b711593a683d9ee242bca0e",reference_cases=43264,reference_successes=29736,reference_exceptions=13528,reference_geometries=1691,reference_observations_sha256=ref["observations"]["sha256"],reference_observations_bytes=348216564,reference_values_words=766832,reference_indices_words=766832,reference_tied_prefix_steps=247010,source_controller_sha256=sha(own),source_controller_derivation_sha256=payload["source_controller_derivation_sha256"],compiler_executed=False,native_executed=False,full_upstream_contract_qualified=False)
 write(Q/"source-contract.json",js(contract));write(a.output/"source-contract.json",js(contract))
 write(a.output/"source-controller.py",own);write(a.output/"reference-actual-authority.json",auth_raw)
 for path,meta in proof["inputs"].items():need(len(read(path,meta["sha256"]))==meta["bytes"],"all complete transitive source inputs")
 for path,(raw,mode)in list(WATCH.items()):need(read(path,sha(raw))==raw and WATCH[path][1]==mode,"all bytes and modes unchanged")
 write(a.output/"input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}))
 result=dict(status="PASS_COMPLETE_1443_SOURCE_AND_PRIOR157_INVERSES_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1443,parent_source_sha256=composer.CONFIG["parent_source_sha256"],unchanged_complete_parent_bodies=1436,added_functions=6,complete_prior157_inverse_sha256=sha(historical),old_source_variants_retained=18,new_parent_variants=2,source_variants=len(controls),source_refusals=2*len(controls),units_planned=partition["units_planned"],blocks=partition["blocks"],instructions=partition["instructions"],source_contract_sha256=sha(js(contract)),composer_sha256=pin,all_source_bytes_and_modes_unchanged=True,fixed_reference_cases=43264,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-start)
 write(a.output/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
