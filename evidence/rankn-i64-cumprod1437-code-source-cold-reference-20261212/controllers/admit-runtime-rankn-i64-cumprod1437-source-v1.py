#!/usr/bin/env python3
"""Install and admit complete1437 I64 cumprod source under the unchanged source budgets."""
from pathlib import Path
import argparse,hashlib,json,stat,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_v1"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
PARENT=B/"rankn-i64-cumsum-draft-v1/source-v1/aggregate.hepta"
REF=B/"rankn-i64-cumprod-fixed-reference-v1"
REFQ=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_reference_v1"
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
 need(payload["schema"]=="heptatorch.rankn-i64-cumprod.source-install.v1"and Path(payload["root"])==Q,"exact new source root")
 need(not Q.exists()and not a.output.exists(),"new immutable source and output")
 need(set(payload["files"])==set(payload["pins"])and len(payload["files"])==22,"exact source payload census")
 for name,text in payload["files"].items():
  p=Path(name);need(not p.is_absolute()and ".."not in p.parts and p.parts,"safe relative source name")
  raw=text.encode();meta=payload["pins"][name];need(len(raw)==meta["bytes"]and sha(raw)==meta["sha256"],"full source leaf pin")
  if p.suffix==".py":compile(raw,str(Q/p),"exec",dont_inherit=True,optimize=0)
 Q.mkdir(parents=True);a.output.mkdir(parents=True);start=time.monotonic()
 for name,text in payload["files"].items():
  path=Q/name;write(path,text.encode());path.chmod(0o644)
 for name,meta in payload["pins"].items():read(Q/name,meta["sha256"])
 auth_raw=read(REF/"actual-authority-raw-v1.json","4bce3b6ddca78b51658a8ab0e80a83b44e8354a54d27275ea414c5ff28f1ba9f")
 auth=json.loads(auth_raw);need(auth["schema"]=="heptatorch.original-H-authority.v1","exact reference authority schema")
 st=json.loads(auth["terminal_raw"]);launch=json.loads(auth["launch_raw"])
 job="1a26a0a9e0d-10ced-e7f6"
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
 ref_raw=read(REF/"report.json","af01fb78f355541be056a3ec58f4413ec60d3e124698d9fd8dc7823beea3218d");ref=json.loads(ref_raw)
 need(json.loads(streams["stdout"].decode().splitlines()[-1])==ref and not streams["stderr"],"actual fixed reference report binding")
 need(ref["cases"]==21422 and ref["counts"]["success"]==14758 and ref["counts"]["rejected"]==6664 and ref["custody"]["installed_before_members"]==ref["custody"]["installed_after_members"]==12567 and all(ref["custody"]["original_eleven_checks"].values()),"whole fixed reference scope/custody")
 rc=json.loads(read(REFQ/"reference-contract.json","59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c"))
 need(rc["cases"]==21422 and rc["matrix"]["geometries"]==1666 and rc["cases_sha256"]==ref["cases_sha256"],"fixed independent required-axis cumprod input matrix")
 need({p.relative_to(REFQ).as_posix()for p in REFQ.rglob("*")if p.is_file()}==set(rc["local_inputs"])|{"reference-contract.json"},"complete31 reference source census")
 for name,pin in rc["local_inputs"].items():read(REFQ/name,pin)
 observed=read(REF/"observations.jsonl","6d0732291b4cd7baebbeafe78196bbcefc1d4c039251f396a9f039b4a4617087")
 need(len(observed)==124717557==ref["observations"]["bytes"]and sha(observed)==ref["observations"]["sha256"],"whole actual cumprod reference bytes")
 census=json.loads(read(B/"cumprod156-observation-census-v2/report.json","5650bfde46d77960660449b31258f60febb1ff1f67cd3a064dc1c9becae97bbb"))
 need(census["cases"]==21422 and census["reference_observations_sha256"]==ref["observations"]["sha256"]and census["successful_result_versions"]=={"0":14758}and census["counts"]["prefix_words_checked"]==381916 and census["all_original_bytes_modes_unchanged"],"complete real reference semantic observation census")
 derivation=json.loads(read(Q/"composer-derivation.json",payload["pins"]["composer-derivation.json"]["sha256"]))
 restored=read(Q/"compose.py",payload["pins"]["compose.py"]["sha256"])
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete former composer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==read(Q/derivation["original_file"],derivation["original_sha256"]),"entire former source composer retained")
 prior_raw=read(Q/"origins/parent156-review-actual-authority.json",payload["pins"]["origins/parent156-review-actual-authority.json"]["sha256"]);prior=json.loads(prior_raw)
 terminal=json.loads(prior["terminal_raw"]);logs=json.loads(prior["output_pages_raw"][0]);census156=json.loads(read(Q/"origins/parent156-literal-review.json",payload["pins"]["origins/parent156-literal-review.json"]["sha256"]))
 need(prior["job_id"]==terminal["job_id"]==logs["job_id"]=="1a269f89e76-10ced-e600"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"]and terminal["terminal_publication_confirmed"]and not terminal["timed_out"]and not terminal["cancelled"],"actual full parent156 constant census")
 summary=json.loads(logs["stdout"]["text"]);need(summary=={k:v for k,v in census156.items()if k!="body_files"}and summary["functions"]==1431,"full real census report binding")
 need(census156["source"]["sha256"]=="64fc2b62ff5d0057be6b5718b62fc72faad097876ad5f41fcdd6adb34823034a"and census156["numeric156_literals"]=={"exha_amd_seed_group_2":{"bytes":16731,"has_calls":False,"occurrences":1,"sha256":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6"}},"whole observed parent and exact non-dispatch literal identity")
 need(census156["cumprod_named_or_operation_tokens"]=={"opt_in_integral_reduce_axis":{"bytes":16552,"sha256":"3d3666118316b577fc42e9c7e30f4f2370178b1173251f532bfbedbb3dd4ff57"}},"actual legacy rank4 cumprod retained, not an absent operation claim")
 for row in list(census156["body_files"].values())+[census156["index"]]:need(len(read(row["path"],row["sha256"]))==row["bytes"],"all actual complete parent census bodies/index")
 need(logs["stdout"]["eof"]and logs["stderr"]["eof"]and logs["stderr"]["size"]==0 and logs["stdout"]["offset"]==0 and logs["stdout"]["next_offset"]==logs["stdout"]["size"]==terminal["log_bytes"]["stdout"]["seen"]==terminal["log_bytes"]["stdout"]["stored"]and logs["stdout"]["text"].encode()==bytes.fromhex(logs["stdout"]["bytes_hex"]),"entire original parent census stream")
 census_auth=read(B/"cumprod156-observation-census-v2/actual-authority-raw-v1.json","81b1c66d8655faded80f80b93cf2f2d9919cd58d9921d2e883dd3600a3294a1d")
 write(a.output/"reference-observation-census-actual-authority.json",census_auth)
 original_wrapper=read(B/"continuation-inputs/admit-scope-rankn-i64-cumsum1431-source-v1.py","f4ccc318708a6f291cf2e8e4b64edae082459fca5e4135a55782c0754144b9a4")
 wd=json.loads(read(Path(__file__).with_name("admit-runtime-rankn-i64-cumprod1437-source-v1-derivation.json"),payload["source_controller_derivation_sha256"]))
 restored_wrapper=own
 for edit in reversed(wd["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored_wrapper.count(after)==1,"whole controller inverse occurrence");restored_wrapper=restored_wrapper.replace(after,before,1)
 need(restored_wrapper==original_wrapper and sha(own)==wd["derived_sha256"],"complete original1431 source controller inverse")
 write(a.output/"source-controller-origin.py",original_wrapper);write(a.output/"source-controller-derivation.json",js(wd))
 pin=payload["pins"]["compose.py"]["sha256"];composer=module(Q/"compose.py",pin,"cumprod_complete_source_composer")
 candidate,proof=composer.compose()
 need(proof["functions"]==1437 and proof["complete_parent_inverse"]and proof["unchanged_parent_functions"]==1430,"complete new source structure")
 need(composer.recover_parent(candidate)==read(PARENT,composer.CONFIG["parent_source_sha256"]),"whole independent original1431 bytes")
 bodies=composer.functions(candidate);after=composer.atoms()["after/command.hepta"];lane=bodies["rankn_i64_cumprod_lane"];command=bodies["rankn_i64_cumprod_command"];fill=bodies["rankn_i64_cumprod_fill"];tensor=bodies["rankn_i64_cumprod_tensor"]
 mutations=[
 ("wrong-public-opcode",candidate.replace(after,after.replace(b'{"value":156}',b'{"value":155}',1),1)),
 ("changed-parent-function",candidate.replace(b"fn getw(",b"fn getw_damaged(",1)),
 ("missing-final-byte",candidate[:-1]),
 ("extra-source-function",candidate+b'fn unlisted_cumprod() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n'),
 ("changed-prefix-operation",candidate.replace(lane,lane.replace(b"int.mul.wrap(ac_acc,word)",b"int.add.wrap(ac_acc,word)",1),1)),
 ("missing-preserved-dispatcher",candidate.replace(bodies["rankn_i64_cumprod_previous_command"],b"",1)),
 ("zero-prefix-initialization",candidate.replace(lane,lane.replace(b'identity:u64 = const() {"value":1}',b'identity:u64 = const() {"value":0}',1),1)),
 ("exclusive-instead-of-inclusive",candidate.replace(lane,lane.replace(b"call(ac_s,target_at,inclusive_product)",b"call(ac_s,target_at,ac_acc)",1),1)),
 ("reserved-words-ignored",candidate.replace(command,command.replace(b"compare.eq(all_reserved,fi_zero)",b"compare.eq(fi_zero,fi_zero)",1),1)),
 ("empty-output-rejected",candidate.replace(fill,fill.replace(b"branch is_empty done() geometry",b"branch is_empty corrupt(em_s) geometry",1),1))]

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
 argv=[sys.executable,"-I","-S","-B",str(P/"partition_portable.py"),"--runtime",str(a.output/"aggregate.hepta"),"--rng",str(P/"rng03.hepta"),"--owners",str(P/"owners.hepta"),"--name","rankn-i64-cumprod1437-v1","--prefix","rankn_i64_cumprod1437","--output",str(a.output/"partition")]
 proc=subprocess.run(argv,capture_output=True,timeout=120,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"})
 write(a.output/"partition.stdout",proc.stdout);write(a.output/"partition.stderr",proc.stderr)
 write(a.output/"partition-process.json",js(dict(argv=argv,exit_code=proc.returncode,stdout_bytes=len(proc.stdout),stdout_sha256=sha(proc.stdout),stderr_bytes=len(proc.stderr),stderr_sha256=sha(proc.stderr))))
 need(proc.returncode==0 and not proc.stderr,"complete unchanged partition process")
 partition=json.loads(read(a.output/"partition/partition.json"))
 need(partition["functions"]==1437 and partition["source_sha256"]==sha(candidate)and not partition["compiler_executed"],"whole1437 source partition")
 contract=dict(schema="heptatorch.rankn-i64-cumprod.source-contract.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1437,parent_source_sha256=composer.CONFIG["parent_source_sha256"],parent_project_sha256=composer.CONFIG["parent_project_sha256"],parent_contract_sha256=composer.CONFIG["parent_contract_sha256"],parent_relative_directory="../rankn_i64_cumsum_v1",local_inputs={n:m["sha256"]for n,m in payload["pins"].items()},added_functions=composer.CONFIG["added"],changed_parent_functions=["command"],unchanged_parent_functions=1430,complete_parent_inverse=True,previous_dispatcher_preserved=True,opcode=156,actions={"1":"cumprod"},packet_words=[156,1,1,"handle","signed_dim",0,0,0],finite_input_domain="existing CPU no-gradient I64 geometry rank0..64",required_single_signed_dimension=True,prefix_identity=1,arithmetic="inclusive int.mul.wrap modulo2^64",no_zero_short_circuit=True,legacy136_rank4_cumprod_preserved=True,every_source_logical_load_checked=True,empty_output_preserves_shape=True,same_shape_fresh_canonical_C=True,one_result_without_intermediate_tensor=True,fresh_result_version=0,reference_contract_sha256="59eb29e29d486ca177c0d805b81ce75e46d030d4f0e9a0408643b36ac648b92c",reference_cases=21422,reference_successes=14758,reference_exceptions=6664,reference_geometries=1666,reference_observations_sha256=ref["observations"]["sha256"],source_controller_sha256=sha(own),source_controller_derivation_sha256=payload["source_controller_derivation_sha256"],compiler_executed=False,native_executed=False,full_upstream_contract_qualified=False)
 write(Q/"source-contract.json",js(contract));write(a.output/"source-contract.json",js(contract))
 write(a.output/"source-controller.py",own);write(a.output/"reference-actual-authority.json",auth_raw)
 for path,meta in proof["inputs"].items():need(len(read(path,meta["sha256"]))==meta["bytes"],"all complete transitive source inputs")
 for path,(raw,mode)in list(WATCH.items()):need(read(path,sha(raw))==raw and WATCH[path][1]==mode,"all bytes and modes unchanged")
 write(a.output/"input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}))
 result=dict(status="PASS_COMPLETE_1437_SOURCE_INVERSE_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1437,parent_source_sha256=composer.CONFIG["parent_source_sha256"],unchanged_complete_parent_bodies=1430,added_functions=6,source_variants=len(controls),source_refusals=2*len(controls),units_planned=partition["units_planned"],blocks=partition["blocks"],instructions=partition["instructions"],source_contract_sha256=sha(js(contract)),composer_sha256=pin,all_source_bytes_and_modes_unchanged=True,fixed_reference_cases=21422,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-start)
 write(a.output/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
