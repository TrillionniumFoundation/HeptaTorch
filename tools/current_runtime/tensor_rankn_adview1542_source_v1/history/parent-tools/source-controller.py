#!/usr/bin/env python3
"""Create-only unified1524 SOURCE with whole parent/branch inverses and fixed parser/partition; no compiler/Tensor/Torch."""
from pathlib import Path
import ast,base64,hashlib,importlib.util,json,lzma,re,stat,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-unified-leaf-where1524-draft-v1/source-v2")
Q=Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_unified_leaf_where1524_source_v2")
PAYLOAD=B/"continuation-inputs/unified-leaf-where1524-complete-source-payload-v2.json"
SOURCE_CONTRACT="b69e1563464457ce0a11315ddeb8d177b2a06d2b9cc7272e8ae2c86ac90e39db"
BUILD_CONTRACT="a36d87540da289688f58b2fe763fb73b422ffe835af1295ce1435c95128cfd18"
EXPECTED_COPIES=json.loads(r'''{"history/parent0433/origin/parent1493.hepta":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493.hepta","bytes":4886611,"sha256":"69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c","git_blob_sha1":"23c1ebc8c1d4649514ec20d148c461544781c081","mode":420},"history/parent0433/origin/published-fixed1445.hepta":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/published-fixed1445.hepta","bytes":4707552,"sha256":"73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278","git_blob_sha1":"ccaaf3fc1077c27e5f3efc4a2b3b318a9b998c09","mode":420},"history/parent0433/origin/parent1493-source-payload.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-payload.json","bytes":5477797,"sha256":"e99f700bae445b9e1f835239ddf30d6ebfd03c1ea720475cb2c69aafb7b11c6c","git_blob_sha1":"0e67a71563619b4f7f25ede60138374b72212f28","mode":420},"history/parent0433/origin/parent1493-source-report.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-report.json","bytes":29450,"sha256":"4ebd41014f8c4d4623ba749dccf2902f85832937dfa43d333d63a9931233e1d1","git_blob_sha1":"cd97772d63b9185ed80378b898856166080543d4","mode":420},"history/parent0433/origin/parent1493-source-contract.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-contract.json","bytes":54275,"sha256":"f26d5d8663794fb842cb905235b62826f4a89766f3ed50fc4316e47ba75e1929","git_blob_sha1":"5bc2d90c8f08ba78b35b4c561489ff2e2b70b04d","mode":420},"history/parent0433/origin/parent1493-source-authority.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/origin/parent1493-source-authority.json","bytes":83900,"sha256":"2df45582c571f9cddd08dfc8db8601841430a223170a2b156a5bbc720a2efa4b","git_blob_sha1":"989569e8d00b886c307c7b1988ca92398edda57b","mode":420},"history/parent0433/before/data_alias.hepta":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/before/data_alias.hepta","bytes":981,"sha256":"e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a","git_blob_sha1":"487f2a903ef7b63172ba6d073674b05cc7fb5bcd","mode":420},"history/parent0433/after/data_alias.hepta":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/after/data_alias.hepta","bytes":981,"sha256":"baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad","git_blob_sha1":"dbc32dafbeaeda3e0f5d02f0580412f49a232753","mode":420},"history/parent0433/ancestry.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/ancestry.py","bytes":5933,"sha256":"83fe0fbd5d61dc5828a760acda6334e99476bc0099110df8b459005e91caf17b","git_blob_sha1":"4e4915b674677bbe170d02c0e0f551a3a8911fd0","mode":420},"history/parent0433/project.py":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/project.py","bytes":7989,"sha256":"895e2d0185d75f07ede51af25f2f79532d4f8af3d6903a6dbe443135e3a6ec25","git_blob_sha1":"ec8b8ab53cea4875991d01d7c72c25e081bf3022","mode":420},"history/parent0433/composition.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/composition.json","bytes":5440,"sha256":"8a4c52ceb432ee52da65575b68f83ca7d4d12280c992490a0ff263c5e6be7d40","git_blob_sha1":"16124645e492e7f24b4b8f7fdec8048ff0310c5f","mode":420},"history/parent0433/README.md":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/README.md","bytes":2358,"sha256":"cf0f8968b3c3f85b65f120b65b71e4e03b4b682dfa1e196a80d6192817f201f0","git_blob_sha1":"c271ae115abb466961c8dad0df0a5138d37764ff","mode":420},"history/parent0433/source-contract.json":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_data_alias1493_v1/source-contract.json","bytes":3141,"sha256":"36ef2e3075faa57e9b9ea5104fbd8f7d64925ceb2b2320a7eaeaea622b0c4d24","git_blob_sha1":"4f8d57c2f701813754ea25ae146c2e8a3e6cc283","mode":420},"origin/common0433.hepta":{"path":"/home/qq/heptatorch-work/20261210-96be4b2d/tensor-data-alias1493-draft-v1/source-v1/aggregate.hepta","bytes":4886611,"sha256":"0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9","git_blob_sha1":"28854607c07c251218a7f051f70d98fcdc2a0891","mode":420}}''')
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
 need(len(cfg_raw)<=1048576 and len(sys.argv)==2 and sha(cfg_raw)==sys.argv[1],"complete exact configuration below original stdin limit")
 cfg=json.loads(cfg_raw)
 need(cfg["schema"]=="heptatorch.unified-leaf-where1524.source-preparation-config.v1"and cfg["output"]==str(O)and cfg["package_directory"]==str(Q)and cfg["source_contract_sha256"]==SOURCE_CONTRACT and cfg["source_build_contract_sha256"]==BUILD_CONTRACT,"exact independent1524 source scope")
 need(not O.exists()and not Q.exists(),"fresh separate output and source package")
 materialization=cfg["materialization"];payload_path=Path(materialization["path"])
 need(payload_path==PAYLOAD and materialization["mode"]==0o600 and stat.S_IMODE(payload_path.lstat().st_mode)==0o600,"exact create-only SOURCE payload input")
 payload_raw=read(payload_path,materialization["sha256"])
 need(len(payload_raw)==materialization["bytes"]and len(payload_raw)<=4194304 and hashlib.sha1(b"blob "+str(len(payload_raw)).encode()+b"\0"+payload_raw).hexdigest()==materialization["git_blob_sha1"],"whole bounded source payload bytes/SHA/Git")
 payload=json.loads(payload_raw)
 need(payload["schema"]=="heptatorch.unified-leaf-where1524.complete-source-payload.v1"and set(payload)=={"schema","inline_files","auxiliary_files"},"complete exact payload schema")
 copies=cfg["copy_files"];need(copies==EXPECTED_COPIES and len(copies)==14,"all14 exact complete parent source copies")
 srcfiles={}
 for name,row in copies.items():
  path=Path(row["path"])
  need(all(not part.is_symlink()for part in(path,*path.parents))and stat.S_IMODE(path.lstat().st_mode)==row["mode"],"original copy path and mode "+name)
  raw=read(path,row["sha256"])
  need(len(raw)==row["bytes"]and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"],"complete old source bytes/Git "+name)
  srcfiles[name]=dict(text=raw.decode("utf-8"),bytes=len(raw),sha256=sha(raw),git_blob_sha1=row["git_blob_sha1"],mode=row["mode"])
 need(len(payload["inline_files"])==82 and not(set(srcfiles)&set(payload["inline_files"])),"exact82 independent source texts")
 srcfiles.update(payload["inline_files"])
 need(len(srcfiles)==96,"whole96 source denominator including contract")
 source_contract=json.loads(srcfiles["source-contract.json"]["text"])
 need(sha(srcfiles["source-contract.json"]["text"].encode())==SOURCE_CONTRACT and set(srcfiles)==set(source_contract["local_inputs"])|{"source-contract.json"}and set(source_contract["local_inputs"])==set(source_contract["local_modes"]),"complete95 locals plus exact source contract")
 need(source_contract["planned_namespace"]==str(Q)and source_contract["planned_output"]==str(O)and source_contract["source_sha256"]=="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"and source_contract["functions"]==1524,"exact planned candidate")
 for name,row in srcfiles.items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"normalized complete local source path")
  raw=row["text"].encode()
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]and row["mode"]==0o644,"whole local source bytes/mode/Git "+name)
  if name!="source-contract.json":need(source_contract["local_inputs"][name]==sha(raw)and source_contract["local_modes"][name]==row["mode"],"whole local source contract row")
  if name.endswith(".py"):compile(raw,str(Q/name),"exec",dont_inherit=True,optimize=0)
 files=payload["auxiliary_files"]
 expected={"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py","portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/partition_portable.py","portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2/owners.hepta","portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta","portable/HeptaTorch/tools/stack_budget/inspect_stack.py","source-build-contract.json","source-controller.py","source-controller-derivation.json","source-controller-origin.py"}
 need(set(files)==expected,"all9 complete auxiliary controller/tools/contract files")
 for name,row in files.items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts and rel.as_posix()==name,"normalized auxiliary source path")
  raw=row["text"].encode()
  need(len(raw)==row["bytes"]and sha(raw)==row["sha256"]and row["mode"]==0o644,"whole frozen auxiliary source "+name)
  if name.endswith(".py"):compile(raw,str(O/name),"exec",dont_inherit=True,optimize=0)
 need(sha(files["source-build-contract.json"]["text"].encode())==BUILD_CONTRACT,"whole own source/build contract")
 derivations=[json.loads(files["source-controller-derivation.json"]["text"]),json.loads(srcfiles["project-complete-derivation.json"]["text"]),json.loads(srcfiles["source-controls-complete-derivation.json"]["text"])]
 endpoints=[(files["source-controller-origin.py"]["text"],files["source-controller.py"]["text"]),(srcfiles["origins/fill1493-project.py"]["text"],srcfiles["project.py"]["text"]),(srcfiles["origins/fill1493-source-controls.py"]["text"],srcfiles["source_controls_complete.py"]["text"])]
 for derivation,(original,current)in zip(derivations,endpoints):
  need(derivation["before_text"]==original and derivation["after_text"]==current,"whole derivation endpoints")
  restored=original
  for edit in derivation["edits"]:
   need(restored.count(edit["before"])==1,"unique entire forward edit");restored=restored.replace(edit["before"],edit["after"],1)
  need(restored==current,"complete module forward equality")
  for edit in reversed(derivation["edits"]):
   need(restored.count(edit["after"])==1,"unique entire inverse edit");restored=restored.replace(edit["after"],edit["before"],1)
  need(restored==original,"complete module inverse equality")
 need(sha(files["source-controller-origin.py"]["text"].encode())=="0226d57658c3c2186df6b9df0118e425a29bf41062932bf86aecee32c3aeef28","whole actual15233 controller ancestor")
 O.mkdir(parents=True,exist_ok=False)
 try:
  Q.mkdir(parents=True,exist_ok=False)
  write(O/"source-config.json",cfg_raw,0o600)
  for name,row in srcfiles.items():write(Q/name,row["text"].encode(),row["mode"])
  for name,row in files.items():write(O/name,row["text"].encode(),row["mode"])
  read(Path(sys.executable),"4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d")
  bounded=load(Q/"bounded_source_evidence.py","229a384751fd4b6a921f94ddb987a5469175b7166dc19b45dec63b2c8a071f19","unified1524_original_bounded_evidence")
  bounded.configure(O,READS)
  p=load(Q/"project.py",source_contract["local_inputs"]["project.py"],"unified1524_complete_project")
  inputs=p.verify_inputs(read);candidate,proof=p.compose();checked_proof=p.verify_source(candidate,read)
  parent=read(Q/"origin/common0433.hepta","0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9")
  need(p.recover_parent(candidate,read)==parent and len(candidate)==4991576 and sha(candidate)=="9c0a59b100f20802542da564dc0f70af326bcc6b1e62a634d276fd0f5ba71807"and proof==checked_proof and proof["unchanged_parent_functions"]==1482 and proof["complete_leaf1505_inverse"]and proof["complete_where1512_inverse"],"whole common/leaf/where byte inverses with actual parent admission")
  bounded.phase("complete-parent-and-three-inverses",release=True)
  old_actual_parent=read(Q/"history/parent0433/origin/parent1493.hepta","69caa8db34ff3719730d3cc7a748e6dc9aa1964a4820b0ca764d6b3b4c64d93c")
  component=read(Q/"history/parent0433/origin/published-fixed1445.hepta","73647b6b74b4aab90c79e50e1e3a883d989847e668320f8c3b82786ff117c278")
  old_body=read(Q/"history/parent0433/before/data_alias.hepta");new_body=read(Q/"history/parent0433/after/data_alias.hepta")
  historical1445=one(component,new_body,old_body)
  need(len(historical1445)==4707552 and sha(historical1445)=="a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08","complete original1445 ancestor for unchanged control constructors")
  bridge=type("CompleteDefinitionBridge",(),{"definitions":staticmethod(p.functions)})
  variants=source_variants(candidate,historical1445,bridge)
  variants.append(("restore-actual1493-data-alias-refusal",old_actual_parent))
  need(len(variants)==24,"all original24 retained parent constructions")
  variants.append(("omit-both-complete-branches",parent))
  for field,changed,added,label in(("leaf","leaf_changed","leaf_added","omit-complete-where1512-branch"),("where","where_changed","where_added","omit-complete-leaf1505-branch")):
   branch_source=parent
   for name in p.CONFIG[changed]:
    before=inputs[Q/"before"/(name+".hepta")];after=inputs[Q/"after"/(name+".hepta")]
    branch_source=one(branch_source,before,after)
   branch_source+=b"".join(inputs[Q/"added"/(name+".hepta")]for name in p.CONFIG[added])
   need(len(branch_source)==p.CONFIG[field]["bytes"]and sha(branch_source)==p.CONFIG[field]["sha256"],"whole exact separate branch source")
   variants.append((label,branch_source))
  need(len(variants)==27 and len({label for label,bad in variants})==27 and len({sha(bad)for label,bad in variants})==27 and all(bad!=candidate for label,bad in variants),"all24 retained plus3 whole branch omissions")
  refusals=[]
  for label,bad in variants:
   records=[]
   for name,checker in(("verify_source",p.verify_source),("recover_parent",p.recover_parent)):
    try:checker(bad,read)
    except (ValueError,AssertionError)as error:records.append(dict(checker=name,type=type(error).__name__,message=str(error)))
    else:raise AssertionError("bad complete source accepted: "+label+" "+name)
   need(len(records)==2,"two actual whole source refusals")
   refusals.append(dict(label=label,bytes=len(bad),sha256=sha(bad),refused=True,refusals=records))
  need(len(refusals)==27 and sum(len(row["refusals"])for row in refusals)==54,"all27 exact complete variants/54 refusals")
  retained=dict(schema="heptatorch.unified1524.retained-source-identities.v1",status="PASS_27_COMPLETE_SOURCE_VARIANTS_54_IDENTITY_REFUSALS_ONLY",original_parent_variants=24,new_whole_branch_omissions=3,source_identity_refusals=54,controls=refusals,semantic_mutation_kills_claimed=False)
  bounded.dump(O/"retained-source-controls.json",retained)
  del variants,bad,branch_source,component,historical1445,old_actual_parent,old_body,new_body
  bounded.phase("all27-whole-parent-and-branch-refusals",release=True)
  toolkit=O/"portable/HeptaTorch/tools/current_runtime/tensor_rankn_unified1396_v2"
  build=load(toolkit/"build_portable.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead","unified1524_original_fixed_builder")
  part=load(toolkit/"partition_portable.py","ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de","unified1524_original_fixed_partitioner")
  rng=read(O/"portable/HeptaTorch/tools/current_runtime/source/units/rng03.hepta","7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865")
  owners=read(toolkit/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
  read(O/"portable/HeptaTorch/tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
  parsed=build.parse_source(candidate);units=part.partition(candidate,rng,owners,"leaf_where1524")
  partition=O/"partition";partition.mkdir()
  write(O/"aggregate.hepta",candidate);write(O/"parent0433.hepta",parent);write(partition/"runtime.hepta",candidate);entries=[]
  for name,raw in units:
   write(partition/(name+".hepta"),raw);entries.append(dict(name=name,path=name+".hepta",sha256=sha(raw)))
  manifest=dict(schema="heptatorch.complete-runtime-source.v1",name="leaf_where1524",runtime=dict(path="runtime.hepta",sha256=sha(candidate),**{k:parsed[k]for k in("functions","blocks","instructions")}),units=entries)
  bounded.dump(partition/"manifest.json",manifest);checked,checked_units,summary=build.check_sources(manifest,partition,read)
  contract=json.loads(read(O/"source-build-contract.json",BUILD_CONTRACT))
  need(checked==candidate and len(checked_units)==len(units)==29 and summary["complete_core_bodies_matched"]==1524 and summary["functions"]==1524 and build.LIMITS==contract["limits"]and manifest==contract["expected_manifest"],"original fixed parser/import signatures/29 complete units/all original limits")
  need(contract["expected_source_variants"]==97 and contract["expected_identity_refusals"]==194 and contract["expected_actual_typed_parser_roundtrips"]==71 and contract["own_fresh_object_count"]==29 and contract["own_tool_processes"]==30,"exact independent SOURCE and future cold denominators")
  bounded.dump(partition/"partition.json",dict(status="PASS_FIXED_SOURCE_ENVELOPE_AND_PARTITION_ONLY",summary=summary,limits=build.LIMITS,compiler_executed=False,full_HIA_SSA_and_semantics_claimed=False))
  del checked,checked_units,units,parsed
  bounded.phase("complete-fixed-parser-and29-units",release=True)
  controls=load(Q/"source_controls_complete.py",source_contract["local_inputs"]["source_controls_complete.py"],"unified1524_full_source_controls")
  catalog=json.loads(read(Q/"mutation-catalog.json",source_contract["local_inputs"]["mutation-catalog.json"]))
  need(controls.MUTATIONS==catalog["mutations"]and catalog["total"]==70,"all frozen complete body variants")
  own=controls.run(p,inputs,proof["parent_proof"],candidate,O/"leaf-where-controls",build,write,bounded.dump,bounded)
  need(own["summary"]["variants"]==70 and own["summary"]["refusals"]==140 and own["summary"]["actual_typed_parser_diagnostic_roundtrips"]==71,"all new and retained70 complete diagnostics")
  bounded.dump_object(O/"source-controls.json",dict(schema="heptatorch.unified1524.complete-source-controls.v1",status="PASS_97_SOURCE_VARIANTS_194_IDENTITY_REFUSALS",source_variants=97,source_identity_refusals=194,retained_parent_and_branch_controls=bounded.frozen(O/"retained-source-controls.json"),whole_body_controls=own["complete_report"],full_parser_diagnostic_roundtrips=71,semantic_mutation_kills_claimed=False,native_executed=False,HIA_executed=False))
  del own
  bounded.phase("complete70-full-body-controls",release=True)
  bounded.dump(O/"source-proof.json",proof)
  old_bodies=p.functions(parent);new_bodies=p.functions(candidate)
  identities=[]
  for name,body in new_bodies.items():
   previous=old_bodies.get(name)
   identities.append(dict(name=name,before_bytes=None if previous is None else len(previous),before_sha256=None if previous is None else sha(previous),after_bytes=len(body),after_sha256=sha(body),unchanged=previous==body,added=previous is None))
  need(len(identities)==1524 and sum(row["unchanged"]for row in identities)==1482 and sum(row["added"]for row in identities)==31,"all complete function identities and exact deltas")
  bounded.dump(O/"function-identities.json",identities)
  package_manifest=[]
  for name,row in srcfiles.items():
   path=Q/name;raw=read(path,row["sha256"]);mode=stat.S_IMODE(path.lstat().st_mode)
   need(len(raw)==row["bytes"]and mode==row["mode"],"all96 current source bytes and modes")
   package_manifest.append(dict(path=name,source_path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),mode=mode))
  need(len(package_manifest)==96 and {row["path"]for row in package_manifest}==set(srcfiles),"all96 actual source manifest entries")
  bounded.dump(O/"package-source-manifest.json",package_manifest)
  for spelling,row in list(READS.items()):bounded.recheck(spelling,row)
  bounded.dump(O/"input-inventory.json",READS)
  outputs={}
  for relative in("source-build-contract.json","source-proof.json","source-controls.json","retained-source-controls.json","function-identities.json","package-source-manifest.json","input-inventory.json","partition/manifest.json","partition/partition.json","aggregate.hepta","parent0433.hepta","source-config.json"):
   path=O/relative;row=bounded.scan(path);outputs[relative]=dict(path=str(path),**row)
  result=dict(schema="heptatorch.unified1524.source-admission-result.v1",status="PASS_UNIFIED1524_COMPLETE_PARENT_BRANCH_INVERSES_FIXED_PARSER_PARTITION_SOURCE_IDENTITIES_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=1524,source_contract_sha256=SOURCE_CONTRACT,source_build_contract_sha256=BUILD_CONTRACT,source_files=96,source_local_inputs=95,source_modes_all_exact=True,unchanged_parent_functions=1482,changed_parent_functions=p.CONFIG["changed"],added_functions=p.CONFIG["added"],complete_parent_inverse=True,complete_leaf1505_inverse=True,complete_where1512_inverse=True,source_variants=97,source_identity_refusals=194,retained_parent_variants=24,new_whole_branch_omissions=3,own_whole_body_variants=70,own_whole_body_identity_refusals=140,retained_fill_body_variants=32,new_leaf_body_variants=17,new_where_body_variants=21,complete_typed_parser_diagnostic_roundtrips=71,partition_units=len(manifest["units"]),partition_summary=summary,fixed_limits=build.LIMITS,outputs=outputs,all_inputs_unchanged=True,AD_view_cases_unimplemented=[36,37,38,39],compiler_executed=False,native_executed=False,Torch_executed=False,reference_executed=False,HIA_interpreted=False,old_qualification_transferred=False,full_HIA_SSA_and_semantics_claimed=False,full_upstream_contract_qualified=False,bounded_evidence=bounded.evidence_summary(),seconds=time.monotonic()-started)
  need(result["partition_units"]==29,"exact own29 source units; future29 objects and30 tools")
  bounded.dump(O/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_UNIFIED1524_SOURCE_ONLY",traceback=traceback.format_exc(),compiler_executed=False,native_executed=False,Torch_executed=False));raise
if __name__=="__main__":main()
