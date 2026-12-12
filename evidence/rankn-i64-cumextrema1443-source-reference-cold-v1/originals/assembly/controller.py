#!/usr/bin/env python3
"""Assemble explicit1443 source inputs; preserve the complete already-frozen157 source."""
from pathlib import Path
import ast,hashlib,json,re,stat,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";WATCH={}
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def need(value,message):
 if not value:raise AssertionError(message)
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.lstat();identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)
 need(identity(a)==identity(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete stable source identity: "+str(path))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,"whole bytes and mode unchanged")
 WATCH[str(path)]=row;return raw
def write(path,raw):
 with path.open("xb")as stream:stream.write(raw)
 need(path.read_bytes()==raw,"complete create-only write")
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def table(raw):
 matches=list(re.finditer(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",raw,re.M));values={m[1].decode():m[0]for m in matches}
 need(len(matches)==len(values)==len(re.findall(rb"^fn ",raw,re.M)),"complete distinct function population");return values
def config(raw):
 node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="CONFIG"for t in n.targets))
 need(isinstance(node.value,ast.Call)and len(node.value.args)==1 and isinstance(node.value.args[0],ast.Constant),"complete literal configuration")
 return json.loads(node.value.args[0].value)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated Python")
plan=json.loads(read("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/scope-cumextrema157-explicit1443-source-assembly-plan-v2.json","e4e7a230c3af747c841a2e5447bc60df0db6206b43614a7e7ee8fce08e59b05a"));prior=Path(plan["prior_root"])
contract_raw=read(prior/"source-contract.json",plan["prior_contract_sha256"]);contract=json.loads(contract_raw)
need(contract["source_sha256"]==plan["prior_source"]["sha256"]and contract["functions"]==1437,"exact frozen prior157 contract")
need({p.relative_to(prior).as_posix()for p in prior.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"whole22 prior157 sources")
originals={name:read(prior/name,pin).decode()for name,pin in contract["local_inputs"].items()};need(len(originals)==21,"all21 original payload sources")
original_source=read(plan["prior_source"]["path"],plan["prior_source"]["sha256"]);need(len(original_source)==plan["prior_source"]["bytes"],"entire prior157 source")
old_report_raw=read(plan["prior_report"]["path"],plan["prior_report"]["sha256"]);old_report=json.loads(old_report_raw)
old_authority_raw=read(plan["prior_authority"]["path"],plan["prior_authority"]["sha256"]);old_auth=json.loads(old_authority_raw);terminal=json.loads(old_auth["terminal_raw"])
need(old_auth["job_id"]==terminal["job_id"]=="1a26a4a2761-10ced-ee5d"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]and terminal["output_durable"],"actual historicalSOURCE terminal preserved")
need(old_report["source_sha256"]==sha(original_source)and old_report["source_variants"]==18 and old_report["source_refusals"]==36,"actual original SOURCE report only")
files=dict(originals)
for name,text in plan["overrides"].items():
 raw=text.encode();row=plan["pins"][name];need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"all exact explicit revision leaves");files[name]=text
for name,text in originals.items():files["origins/prior157/"+name]=text
files["origins/prior157/source-contract.json"]=contract_raw.decode()
files["origins/prior157-source-report.json"]=old_report_raw.decode()
files["origins/prior157-source-actual-authority.json"]=old_authority_raw.decode()
need(len(files)==plan["expected_payload_files"]==45,"complete new payload count")
for name,text in files.items():
 path=Path(name);need(not path.is_absolute()and ".."not in path.parts,"safe relative source")
 if name.endswith(".py"):ast.parse(text);compile(text,name,"exec",dont_inherit=True,optimize=0)
derivation=json.loads(files["composer-derivation.json"]);restored=files["compose.py"]
for edit in reversed(derivation["edits"]):
 need(edit["count"]==1 and restored.count(edit["after"])==1,"complete composer inverse occurrence")
 restored=restored.replace(edit["after"],edit["before"],1)
need(restored==originals["compose.py"]and sha(restored.encode())==derivation["original_sha256"],"entire original157 composer inverse")
cfg=config(files["compose.py"]);parent=read(plan["parent"]["path"],plan["parent"]["sha256"])
need(len(parent)==plan["parent"]["bytes"]and cfg["parent_source_sha256"]==sha(parent),"whole actual1437 parent")
old_bodies=table(parent);need(len(old_bodies)==1437 and old_bodies["command"]==files["before/command.hepta"].encode(),"complete inherited dispatcher")
before=files["before/command.hepta"].encode();after=files["after/command.hepta"].encode();tail=b"".join(files["added/"+n+".hepta"].encode()for n in cfg["added"])
need(parent.count(before)==1,"one complete parent dispatcher")
candidate=parent.replace(before,after,1)+tail;new_bodies=table(candidate)
need(len(new_bodies)==1443 and set(new_bodies)-set(old_bodies)==set(cfg["added"]),"exact1443/6 function population")
need([name for name in old_bodies if old_bodies[name]!=new_bodies[name]]==["command"],"all1436 non-dispatcher bodies unchanged")
need(candidate[:-len(tail)].replace(after,before,1)==parent,"entire1437 source inverse")
need(new_bodies["rankn_i64_cumextrema_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_cumextrema_previous_command(",1),"whole new previous dispatcher")
prior_bodies=table(original_source)
for name in cfg["added"]:
 if name!="rankn_i64_cumextrema_previous_command":need(new_bodies[name]==prior_bodies[name],"all five original157 kernel bodies unchanged")
need(new_bodies["command"]==prior_bodies["command"],"outer157 dispatcher unchanged")
parent_project=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumprod_v1/compose.py"
parent_config=config(read(parent_project,cfg["parent_project_sha256"]));parent_atoms={name:read(parent_project.parent/name,pin)for name,pin in parent_config["atoms"].items()}
parent_tail=b"".join(parent_atoms["added/"+n+".hepta"]for n in parent_config["added"])
need(parent.endswith(parent_tail),"complete actual156 suffix")
common=parent[:-len(parent_tail)].replace(parent_atoms["after/command.hepta"],parent_atoms["before/command.hepta"],1)
need(sha(common)==cfg["common1431_source_sha256"],"entire actual1431 common source inverse")
prior_tail=b"".join(originals["added/"+n+".hepta"].encode()for n in contract["added_functions"])
recovered=common.replace(originals["before/command.hepta"].encode(),originals["after/command.hepta"].encode(),1)+prior_tail
need(recovered==original_source,"whole prior157 source projection")
controller=read(plan["source_controller"]["path"],plan["source_controller"]["sha256"]);ast.parse(controller);compile(controller,"source-controller.py","exec",dont_inherit=True,optimize=0)
wd=json.loads(read(plan["source_controller_derivation"]["path"],plan["source_controller_derivation"]["sha256"]));r=controller
for edit in reversed(wd["edits"]):
 before_edit=edit["before"].encode();after_edit=edit["after"].encode()
 need(edit["count"]==1 and r.count(after_edit)==1,"whole source-controller inverse occurrence");r=r.replace(after_edit,before_edit,1)
need(r==read(wd["original_path"],wd["original_sha256"]),"entire preceding SOURCE controller inverse")
payload=dict(schema="heptatorch.rankn-i64-cumextrema.source-install.v2",root=plan["root"],files=files,
 pins={name:dict(bytes=len(text.encode()),sha256=sha(text.encode()))for name,text in files.items()},
 source_controller_derivation_sha256=plan["source_controller_derivation"]["sha256"])
raw=encoded(payload);target=C/"scope-cumextrema157-complete-source-inputs-v2.json";write(target,raw)
O=B/"scope-cumextrema1443-source-assembly-v2";O.mkdir()
for path,(data,mode)in list(WATCH.items()):need(read(path,sha(data))==data and WATCH[path][1]==mode,"all original bytes and modes preserved")
write(O/"input-inventory.json",encoded({path:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for path,v in WATCH.items()}))
report=dict(status="PASS_EXPLICIT1443_INPUT_ASSEMBLY_AND_WHOLE_SOURCE_INVERSES_ONLY",files=len(files),payload=dict(path=str(target),bytes=len(raw),sha256=sha(raw)),
 candidate_sha256=sha(candidate),candidate_bytes=len(candidate),functions=1443,unchanged_parent_bodies=1436,added_functions=6,
 parent_source_sha256=sha(parent),whole_prior157_inverse_sha256=sha(recovered),five_prior157_kernel_bodies_unchanged=True,
 old_source_controller_inverse=True,old_composer_inverse=True,all_original_bytes_modes_unchanged=True,
 original157_source_qualification_transferred=False,parent_qualification_transferred=False,
 compiler_executed=False,native_executed=False,Torch_executed=False,HIA_interpreted=False)
write(O/"report.json",encoded(report));print(json.dumps(report,sort_keys=True))
