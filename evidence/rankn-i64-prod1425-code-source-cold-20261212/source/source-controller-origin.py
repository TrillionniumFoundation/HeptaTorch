#!/usr/bin/env python3
"""Install and admit complete1419 HIA source; partition under unchanged budgets."""
from pathlib import Path
import argparse,hashlib,json,stat,subprocess,sys,time
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_argextrema_v2"
P=B/"HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
PARENT=B/"rankn-i64-dims-reduce-draft-v1/source-v1/aggregate.hepta"
REF=B/"rankn-i64-argextrema-reference-v1"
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
 need(payload["schema"]=="heptatorch.rankn-i64-argextrema.source-install.v1"and Path(payload["root"])==Q,"exact new source root")
 need(not Q.exists()and not a.output.exists(),"new immutable source and output")
 need(set(payload["files"])==set(payload["pins"])and len(payload["files"])==21,"exact source payload census")
 for name,text in payload["files"].items():
  p=Path(name);need(not p.is_absolute()and ".."not in p.parts and p.parts,"safe relative source name")
  raw=text.encode();meta=payload["pins"][name];need(len(raw)==meta["bytes"]and sha(raw)==meta["sha256"],"full source leaf pin")
  if p.suffix==".py":compile(raw,str(Q/p),"exec",dont_inherit=True,optimize=0)
 Q.mkdir(parents=True);a.output.mkdir(parents=True);start=time.monotonic()
 for name,text in payload["files"].items():
  path=Q/name;write(path,text.encode());path.chmod(0o644)
 auth_raw=read(REF/"actual-authority-raw-v1.json","6c4aad44e438bd9433354c7814dbd2390d392be78f2334c43968dd480e0d4475")
 auth=json.loads(auth_raw);st=mcp(auth["status_raw"]);logs=mcp(auth["output_raw"]);launch=mcp(auth["launch_raw"])
 need(st["job_id"]==logs["job_id"]==launch["job"]["id"]=="1a2694da6c0-10ced-d5d9","same actual independent reference")
 need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and not st["timed_out"]and not st["cancelled"],"complete actual reference terminal")
 for kind in("stdout","stderr"):
  row=logs[kind];raw=row["text"].encode()
  need(row["offset"]==0 and row["eof"]and row["size"]==row["next_offset"]==len(raw)and bytes.fromhex(row["bytes_hex"])==raw,"whole original H stream")
  need(st["log_bytes"][kind]["stored"]==st["log_bytes"][kind]["seen"]==len(raw)and st["log_synced"][kind]and not st["log_truncated"][kind]and st["log_errors"][kind]is None,"complete durable reference stream")
 ref_raw=read(REF/"report.json","4daf3dc90c4381268633193eaea4825c8b50893f1c520cd28644598c475844f8");ref=json.loads(ref_raw)
 need(json.loads(logs["stdout"]["text"].splitlines()[-1])==ref and not logs["stderr"]["text"],"actual fixed reference report binding")
 need(ref["cases"]==85072 and ref["counts"]["success"]==56076 and ref["counts"]["rejected"]==28996 and ref["custody"]["installed_before_members"]==ref["custody"]["installed_after_members"]==12567 and all(ref["custody"]["original_eleven_checks"].values()),"whole fixed reference scope/custody")
 census=json.loads(read(B/"rankn-i64-argextrema-observation-census-v1/report.json","0ba6a32ffaae36e708f08bebcf5045c41dee71a328bd18caf4be6a38af70829f"))
 need(census["cases"]==85072 and census["reference_observations_sha256"]==ref["observations"]["sha256"]and census["successful_result_versions"]=={"0":56076},"complete real reference semantic observation census")
 derivation=json.loads(read(Q/"composer-derivation.json",payload["pins"]["composer-derivation.json"]["sha256"]))
 restored=read(Q/"compose.py",payload["pins"]["compose.py"]["sha256"])
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete former composer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==read(Q/derivation["original_file"],derivation["original_sha256"]),"entire former source composer retained")
 for fname,job,code in(("origins/source-v1-actual-authority.json","1a2695f0d88-10ced-d77c",1),("origins/parent153-review-actual-authority.json","1a269603bbd-10ced-d792",0)):
  prior=json.loads(read(Q/fname,payload["pins"][fname]["sha256"]));terminal=json.loads(prior["terminal_raw"])
  need(prior["job_id"]==terminal["job_id"]==job and terminal["exit_code"]==code and terminal["output_complete"]and terminal["output_durable"],"original guard failure and full source review are preserved")
 pin=payload["pins"]["compose.py"]["sha256"];composer=module(Q/"compose.py",pin,"arg_complete_source_composer")
 candidate,proof=composer.compose()
 need(proof["functions"]==1419 and proof["complete_parent_inverse"]and proof["unchanged_parent_functions"]==1408,"complete new source structure")
 need(composer.recover_parent(candidate)==read(PARENT,composer.CONFIG["parent_source_sha256"]),"whole independent original1409 bytes")
 bodies=composer.functions(candidate);after=composer.atoms()["after/command.hepta"];cell=bodies["rankn_i64_arg_cell"]
 mutations=[
 ("wrong-public-opcode",candidate.replace(after,after.replace(b'{"value":153}',b'{"value":154}',1),1)),
 ("changed-parent-function",candidate.replace(b"fn getw(",b"fn getw_damaged(",1)),
 ("missing-final-byte",candidate[:-1]),
 ("extra-source-function",candidate+b'fn unlisted_arg() -> (u64) effects(read,write,trap) entry(start)\nblock start()\n  zero:u64 = const() {"value":0}\n  ret(zero)\nend\n'),
 ("changed-tie-comparison",candidate.replace(cell,cell.replace(b"compare.lt(candidate_order,best_order)",b"compare.le(candidate_order,best_order)",1),1)),
 ("missing-preserved-dispatcher",candidate.replace(bodies["rankn_i64_arg_previous_command"],b"",1))]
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
 argv=[sys.executable,"-I","-S","-B",str(P/"partition_portable.py"),"--runtime",str(a.output/"aggregate.hepta"),"--rng",str(P/"rng03.hepta"),"--owners",str(P/"owners.hepta"),"--name","rankn-i64-argextrema1419-v1","--prefix","rankn_i64_arg1419","--output",str(a.output/"partition")]
 proc=subprocess.run(argv,capture_output=True,timeout=120,env={"PATH":"","PYTHONDONTWRITEBYTECODE":"1"})
 write(a.output/"partition.stdout",proc.stdout);write(a.output/"partition.stderr",proc.stderr)
 write(a.output/"partition-process.json",js(dict(argv=argv,exit_code=proc.returncode,stdout_bytes=len(proc.stdout),stdout_sha256=sha(proc.stdout),stderr_bytes=len(proc.stderr),stderr_sha256=sha(proc.stderr))))
 need(proc.returncode==0 and not proc.stderr,"complete unchanged partition process")
 partition=json.loads(read(a.output/"partition/partition.json"))
 need(partition["functions"]==1419 and partition["source_sha256"]==sha(candidate)and not partition["compiler_executed"],"whole1419 source partition")
 contract=dict(schema="heptatorch.rankn-i64-argextrema.source-contract.v1",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1419,parent_source_sha256=composer.CONFIG["parent_source_sha256"],parent_project_sha256=composer.CONFIG["parent_project_sha256"],parent_contract_sha256=composer.CONFIG["parent_contract_sha256"],parent_relative_directory="../rankn_i64_dims_reduce_v1",local_inputs={n:m["sha256"]for n,m in payload["pins"].items()},added_functions=composer.CONFIG["added"],changed_parent_functions=["command"],unchanged_parent_functions=1408,complete_parent_inverse=True,previous_dispatcher_preserved=True,opcode=153,actions={"1":"argmin","2":"argmax"},finite_input_domain="existing CPU no-gradient I64 geometry rank0..64",reference_contract_sha256="9a8923ff1a33ea1014f59a2c17854e2b051de1e7e0a89d6d14437e422a6f6e78",reference_cases=85072,reference_observations_sha256=ref["observations"]["sha256"],native_executed=False,full_upstream_contract_qualified=False)
 write(Q/"source-contract.json",js(contract));write(a.output/"source-contract.json",js(contract))
 write(a.output/"source-controller.py",own);write(a.output/"reference-actual-authority.json",auth_raw)
 for path,meta in proof["inputs"].items():need(len(read(path,meta["sha256"]))==meta["bytes"],"all complete transitive source inputs")
 for path,(raw,mode)in list(WATCH.items()):need(read(path,sha(raw))==raw and WATCH[path][1]==mode,"all bytes and modes unchanged")
 write(a.output/"input-inventory.json",js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}))
 result=dict(status="PASS_COMPLETE_1419_SOURCE_INVERSE_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1419,parent_source_sha256=composer.CONFIG["parent_source_sha256"],unchanged_complete_parent_bodies=1408,added_functions=10,source_variants=len(controls),source_refusals=2*len(controls),units_planned=partition["units_planned"],blocks=partition["blocks"],instructions=partition["instructions"],source_contract_sha256=sha(js(contract)),composer_sha256=pin,all_source_bytes_and_modes_unchanged=True,fixed_reference_cases=85072,compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False,full_pytorch_rewrite_complete=False,seconds=time.monotonic()-start)
 write(a.output/"report.json",js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--expected-input-sha256",required=True);p.add_argument("--expected-self-sha256",required=True);p.add_argument("--output",type=Path,required=True);main(p.parse_args())
