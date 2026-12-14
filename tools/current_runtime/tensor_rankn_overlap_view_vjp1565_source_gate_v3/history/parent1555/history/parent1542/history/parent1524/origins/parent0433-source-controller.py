#!/usr/bin/env python3
"""Create-only one-body data-alias source, exact original parser and partition; no compiler/Tensor/Torch."""
from pathlib import Path
import ast,base64,hashlib,importlib.util,json,lzma,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"tensor-data-alias1493-draft-v1/source-v1"
Q=B/"HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1"
SOURCE_CONTRACT="36ef2e3075faa57e9b9ea5104fbd8f7d64925ceb2b2320a7eaeaea622b0c4d24"
BUILD_CONTRACT="c5923730dff93e16d301a99e1e81796338bfcde95a40191675a1a3c9789f9009"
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
def one(raw, before, after):
 need(raw.count(before)==1, "one complete source-control occurrence")
 return raw.replace(before, after, 1)

def source_variants(candidate, parent, project):
 bodies=dict(project.definitions(candidate));old=dict(project.definitions(parent))
 wrapper=old["rankn_i64_dims_fill"];previous=old["rankn_i64_dims_previous_fill"]
 fast=old["rankn_i64_dims_singleton_copy"]
 before=one(previous,b"fn rankn_i64_dims_previous_fill(",b"fn rankn_i64_dims_fill(")
 parent1443=one(one(one(parent,wrapper,before),previous,b""),fast,b"")
 need(sha(parent1443)=="fc9e8c678e01c83ed104b486931b0ca2ba7dfb0ee5c4e1709171857ced452af0","whole original1443 inverse")
 command=one(old["rankn_i64_cumprod_previous_command"],b"fn rankn_i64_cumprod_previous_command(",b"fn command(")
 component=one(parent,old["command"],command)
 removed=[n for n in old if n.startswith(("rankn_i64_cumprod_","rankn_i64_cumextrema_"))]
 need(len(removed)==12,"exact twelve original156/157 definitions")
 for name in removed:component=one(component,old[name],b"")
 need(sha(component)=="87bff1d98bd790374bebaff036945ed9f5d7b0a817dfbe80ec7eff157e12e685","whole original1433 projection")
 variants=[
  ("original1443-without-fix",parent1443),
  ("remove-singleton-helper",one(candidate,fast,b"")),
  ("remove-previous-fill",one(candidate,previous,b"")),
  ("restore-old-fill",one(candidate,wrapper,before)),
  ("alter-general-alias",one(candidate,previous,previous.replace(b'"value":9',b'"value":7',1))),
  ("alter-singleton-helper",one(candidate,fast,fast.replace(b'const() {"value":1}',b'const() {"value":0}',1))),
  ("alter-wrapper",one(candidate,wrapper,wrapper.replace(b'const() {"value":1}',b'const() {"value":0}',1))),
  ("drop-cumsum-command",one(candidate,bodies["rankn_i64_cumsum_command"],b"")),
  ("drop-prod-command",one(candidate,bodies["rankn_i64_prod_command"],b"")),
  ("drop-dims-command",one(candidate,bodies["rankn_i64_dims_command"],b"")),
  ("extra-unparsed-byte",candidate+b" "),
  ("truncate-final-newline",candidate[:-1]),
  ("drop-cumprod156-command",one(candidate,bodies["rankn_i64_cumprod_command"],b"")),
  ("drop-cumextrema157-command",one(candidate,bodies["rankn_i64_cumextrema_command"],b"")),
  ("alter-inherited156-dispatch",one(candidate,bodies["rankn_i64_cumextrema_previous_command"],one(bodies["rankn_i64_cumextrema_previous_command"],b'{"value":156}',b'{"value":155}'))),
  ("alter-inherited155-dispatch",one(candidate,bodies["rankn_i64_cumprod_previous_command"],one(bodies["rankn_i64_cumprod_previous_command"],b'{"value":155}',b'{"value":154}'))),
  ("restore-component1433-outer-command",one(candidate,bodies["command"],command)),
  ("mistake-component1433-for-combined1445",component),
  ("alter-singleton-constant-word",one(candidate,fast,one(fast,b"call(rs_s,rs_at,rs_value)",b"call(rs_s,rs_at,rs_index)"))),
  ("alter-inherited157-empty-output",one(candidate,bodies["rankn_i64_cumextrema_fill"],one(bodies["rankn_i64_cumextrema_fill"],b"branch is_empty done() geometry",b"branch is_empty corrupt(em_s) geometry"))),
  ("restore-data-alias-refusal",parent),
  ("allow-private-dtype3",one(candidate,bodies["data_alias"],one(bodies["data_alias"],b'v11:u64 = const() {"value":3}',b'v11:u64 = const() {"value":4}'))),
  ("share-old-Version-in-data-alias",one(candidate,bodies["data_alias"],one(bodies["data_alias"],b'{"function":"scalar_previous_data_alias"}',b'{"function":"detach"}')))
 ]
 need(len(variants)==23 and len({n for n,_ in variants})==23 and len({sha(v)for _,v in variants})==23 and all(v!=candidate for _,v in variants),"twenty retained constructions plus three data-alias identities")
 return variants

def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"fixed isolated Python312")
 sys.addaudithook(deny);started=time.monotonic()
 cfg_raw=sys.stdin.buffer.read(1048577)
 need(len(cfg_raw)<=1048576 and len(sys.argv)==2 and sha(cfg_raw)==sys.argv[1],"entire exact frozen source-transport configuration")
 cfg=json.loads(cfg_raw)
 need(cfg["schema"]=="heptatorch.data-alias1493.source-preparation-config.v1"and cfg["output"]==str(O)and cfg["package_directory"]==str(Q)and cfg["source_contract_sha256"]==SOURCE_CONTRACT,"exact standalone source scope")
 need(not O.exists()and not Q.exists(),"fresh independent generated output and source package")
 packed_row=cfg["materialization"]
 need(packed_row==dict(path="/home/qq/heptatorch-work/20261210-96be4b2d/runtime-publications/nativeops-data-alias1493-published13-source-package-v1.json.xz",compressed_bytes=927044,compressed_sha256="868bbfa24696b4b5635a783ee68bfcba2b1527d1de9e9e8067c58257852e5ef2",mode=0o600),"exact one create-only compressed source input")
 packed_path=Path(packed_row["path"]);need(stat.S_IMODE(packed_path.lstat().st_mode)==0o600,"exact compressed source input mode")
 packed=read(packed_path,packed_row["compressed_sha256"])
 need(len(packed)==927044 and sha(packed)=="868bbfa24696b4b5635a783ee68bfcba2b1527d1de9e9e8067c58257852e5ef2"and packed_row["compressed_bytes"]==len(packed)and packed_row["compressed_sha256"]==sha(packed),"whole exact compressed source package")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=67108864)
 material=decoder.decompress(packed,max_length=16287460)
 need(decoder.eof and not decoder.unused_data and len(material)==16287459 and sha(material)=="866e1293a9c4141c0306034ee759ec222ccc52cc36508b96a15f41bfd9be27ef","bounded exact complete13 source package")
 package=json.loads(material)
 need(package["schema"]=="heptatorch.data-alias1493.exact-source-materialization.v1","fixed source materialization schema")
 srcfiles=package["files"]
 source_contract=json.loads(srcfiles["source-contract.json"]["text"])
 need(len(srcfiles)==13 and set(srcfiles)==set(source_contract["local_inputs"])|{"source-contract.json"}and sha(srcfiles["source-contract.json"]["text"].encode())==SOURCE_CONTRACT,"all thirteen published source files and frozen contract")
 need(source_contract["planned_namespace"]==str(Q)and source_contract["planned_output_root"]==str(O)and source_contract["source_sha256"]=="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"and source_contract["functions"]==1493,"published namespace and candidate identity")
 for name,row in srcfiles.items():
  need(not Path(name).is_absolute()and".."not in Path(name).parts and str(Path(name))==name,"normalized relative package path")
  raw=row["text"].encode()
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==0o644,"whole published source bytes and mode "+name)
  if name!="source-contract.json":need(row["sha256"]==source_contract["local_inputs"][name]and row["mode"]==source_contract["local_modes"][name],"all twelve original local contract bindings")
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 files=cfg["files"]
 expected={
  "portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py",
  "portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/partition_portable.py",
  "portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/owners.hepta",
  "portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta",
  "portable/HeptaTorch/tools/stack_budget/inspect_stack.py",
  "source-build-contract.json","source-controller.py","source-controller-derivation.json","source-controller-origin.py"
 }
 need(set(files)==expected,"all nine exact complete controller/tool/contract files")
 for name,row in files.items():
  need(not Path(name).is_absolute()and".."not in Path(name).parts and str(Path(name))==name,"normalized auxiliary source path")
  raw=row["text"].encode()
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==0o644,"whole frozen auxiliary source "+name)
  if name.endswith(".py"):compile(raw,str(O/name),"exec",dont_inherit=True,optimize=0)
 need(sha(files["source-build-contract.json"]["text"].encode())==BUILD_CONTRACT,"exact own source/build contract")
 derivation=json.loads(files["source-controller-derivation.json"]["text"])
 original=files["source-controller-origin.py"]["text"].encode();current=files["source-controller.py"]["text"].encode()
 need(sha(original)=="c582f8f7df5952780996b1b0905e25d3a1e941617c689fe6e2878aff82fed9bc"and derivation["before_text"].encode()==original and derivation["after_text"].encode()==current,"entire original14589 controller endpoints")
 restored=original
 for edit in derivation["edits"]:
  a,z=edit["before"].encode(),edit["after"].encode()
  need(restored.count(a)==1,"unique source-controller forward edit");restored=restored.replace(a,z,1)
 need(restored==current,"complete source-controller forward equality")
 for edit in reversed(derivation["edits"]):
  a,z=edit["before"].encode(),edit["after"].encode()
  need(restored.count(z)==1,"unique source-controller inverse edit");restored=restored.replace(z,a,1)
 need(restored==original,"entire original source-controller inverse")
 O.mkdir(parents=True,exist_ok=False)
 try:
  Q.mkdir(parents=True,exist_ok=False)
  write(O/"source-config.json",cfg_raw,0o600)
  for name,row in srcfiles.items():write(Q/name,row["text"].encode(),row["mode"])
  for name,row in files.items():write(O/name,row["text"].encode(),row["mode"])
  read(Path(sys.executable),"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d")
  p=load(Q/"project.py","895e2d0185d75f07ede51af25f2f79532d4f8af3d6903a6dbe443135e3a6ec25","data_alias1493_published_project")
  p.verify_inputs(read);candidate,proof=p.compose();checked_proof=p.verify_source(candidate,read)
  parent=read(Q/"origin/parent1493.hepta","69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c")
  need(p.recover_parent(candidate,read)==parent and len(candidate)==4886611 and sha(candidate)=="0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"and proof==checked_proof and proof["unchanged_parent_functions"]==1492 and proof["changed_parent_functions"]==["data_alias"],"whole new source, actual1493 inverse and all1492 unchanged bodies")
  component=read(Q/"origin/published-fixed1445.hepta","73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278")
  old_body=read(Q/"before/data_alias.hepta");new_body=read(Q/"after/data_alias.hepta")
  historical1445=one(component,new_body,old_body)
  need(len(historical1445)==4707552 and sha(historical1445)=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08","exact original1445 for unchanged historical control constructors")
  bridge=type("CompleteDefinitionBridge",(),{"definitions":staticmethod(p.functions)})
  variants=source_variants(candidate,historical1445,bridge)
  variants.append(("restore-actual1493-data-alias-refusal",parent))
  need(len(variants)==24 and len({label for label,bad in variants})==24 and len({sha(bad)for label,bad in variants})==24,"all23 retained plus exact actual1493 parent identity")
  refusals=[]
  for label,bad in variants:
   records=[]
   for name,checker in(("verify_source",p.verify_source),("recover_parent",p.recover_parent)):
    try:checker(bad,read)
    except (ValueError,AssertionError)as error:records.append(dict(checker=name,type=type(error).__name__,message=str(error)))
    else:raise AssertionError("bad complete source accepted: "+label+" "+name)
   refusals.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refused=True,refusals=records))
  need(len(refusals)==24 and sum(len(row["refusals"])for row in refusals)==48,"all24 complete variants and48 source identity refusals")
  toolkit=O/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
  build=load(toolkit/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","data_alias1493_original_fixed_builder")
  part=load(toolkit/"partition_portable.py","ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","data_alias1493_original_fixed_partitioner")
  rng=read(O/"portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  read(O/"portable/HeptaTorch/tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
  parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,"data_alias1493")
  partition=O/"partition";partition.mkdir()
  write(O/"aggregate.hepta",candidate);write(O/"parent1493.hepta",parent);write(partition/"runtime.hepta",candidate);entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="data_alias1493",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=entries)
  dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  contract=json.loads(read(O/"source-build-contract.json",BUILD_CONTRACT))
  need(checked==candidate and len(checked_units)==len(units)==28 and summary["complete_core_bodies_matched"]==1493 and summary["functions"]==1493 and build.LIMITS==contract["limits"]and manifest==contract["expected_manifest"],"exact original parser/import signatures/partition/limits and own28 units")
  dump(partition/"partition.json",dict(status="PASS_FIXED_SOURCE_ENVELOPE_AND_PARTITION_ONLY",summary=summary,limits=build.LIMITS,compiler_executed=False,full_HIA_SSA_and_semantics_claimed=False))
  dump(O/"source-proof.json",proof)
  dump(O/"source-controls.json",dict(status="PASS_24_COMPLETE_SOURCE_VARIANTS_48_IDENTITY_REFUSALS_ONLY",historical1445_constructions=20,published_data_alias_constructions=3,new_actual1493_parent_restoration_constructions=1,controls=refusals,source_identity_refusals=48,semantic_mutation_kills_claimed=False))
  old_bodies=dict(p.functions(parent));new_bodies=dict(p.functions(candidate))
  dump(O/"function-identities.json",[dict(name=name,before_bytes=len(old_bodies[name]),before_sha256=sha(old_bodies[name]),after_bytes=len(body),after_sha256=sha(body),unchanged=body==old_bodies[name])for name,body in new_bodies.items()])
  for spelling,row in list(READS.items()):need(len(read(spelling,row["sha256"]))==row["bytes"],"all complete physical source inputs unchanged")
  dump(O/"input-inventory.json",READS);outputs={}
  for relative in("source-build-contract.json","source-proof.json","source-controls.json","function-identities.json","input-inventory.json","partition/manifest.json","partition/partition.json","aggregate.hepta","parent1493.hepta","source-config.json"):
   raw=read(O/relative);outputs[relative]=dict(path=str(O/relative),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE((O/relative).stat().st_mode))
  result=dict(schema="heptatorch.data-alias1493.source-admission-result.v1",status="PASS_OWN_DATA_ALIAS1493_SOURCE_AND_PARTITION_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1493,source_contract_sha256=SOURCE_CONTRACT,source_build_contract_sha256=BUILD_CONTRACT,unchanged_parent_functions=1492,changed_parent_functions=["data_alias"],complete_parent_inverse=True,source_variants=24,source_identity_refusals=48,inherited_source_constructions=20,published_data_alias_constructions=3,new_actual_parent_constructions=1,partition_units=len(units),fixed_limits=build.LIMITS,outputs=outputs,all_inputs_unchanged=True,compiler_executed=False,native_executed=False,Torch_executed=False,old_qualification_transferred=False,full_HIA_SSA_and_semantics_claimed=False,seconds=time.monotonic()-started)
  dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_OWN_DATA_ALIAS1493_SOURCE_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
