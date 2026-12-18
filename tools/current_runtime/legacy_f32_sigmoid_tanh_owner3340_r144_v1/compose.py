#!/usr/bin/env python3
"""Select unchanged-response rollback for one unretained F32 freed-root partial call."""
import argparse,hashlib,json,re,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=json.loads('{"bytes":10939135,"sha256":"87e1f05669d240e05ad13cea678ecbf5ed7e5a3a0e7e9ecfb659675b6fd81755"}')
NAMES=("partialempty58_r142_unretained_freed","partialempty58_r142_valid")
READONLY_OPS=set("bit.and bit.or buffer.load buffer.len call compare.eq compare.ge compare.gt compare.lt compare.le compare.ne const int.add.wrap int.cast int.mul.wrap int.shl.checked int.shr.checked int.sub.wrap select bool.and bool.or".split())
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):
 if isinstance(b,str):b=b.encode()
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"complete regular input "+str(p));b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"whole stable input "+str(p));return b
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source producer with assertions")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index=json.loads(read(HERE/"source-index.json"));inputs={}
 actual={x.relative_to(HERE).as_posix() for x in HERE.rglob("*") if x.is_file()}
 need(actual==set(index)|{"source-index.json"},"complete source package census")
 for rel,want in index.items():
  path=HERE/rel;data=read(path);need(pin(data)==want,"locked complete source "+rel);inputs[str(path)]=pin(data)
 inputs[str(HERE/"source-index.json")]=pin(read(HERE/"source-index.json"))
 baseline_index=json.loads(read(HERE/"basis-r143/source-index.json"))
 for rel,want in baseline_index.items():
  archived=HERE/"basis-r143"/rel
  candidate=archived if archived.is_file() else HERE/rel
  need(pin(read(candidate))==want,"whole original R143 source package "+rel)
 proof=json.loads(read(HERE/"retarget-inverse.json"))
 for rel,e in proof["files"].items():
  original=read(HERE/"basis-r143"/rel);derived=read(HERE/rel)
  need(pin(original)==e["original"] and pin(derived)==e["derived"],"retarget complete identities "+rel)
  recovered=derived.decode()
  for edit in reversed(e["edits"]):
   at=edit["offset"];need(recovered[at:at+len(edit["after"])]==edit["after"],"retarget exact inverse context")
   recovered=recovered[:at]+edit["before"]+recovered[at+len(edit["after"]):]
  need(recovered.encode()==original,"entire original R143 source recovered "+rel)
 raw=read(a.parent);need(pin(raw)==PARENT,"exact R142 original F32 tanh parent");inputs[str(a.parent)]=PARENT
 S=module("fixed_complete_function_gate",HERE/"basis-source-checker.py")
 C=module("fixed_complete_call_gate",HERE/"basis-call-checker.py")
 B=module("fixed_original_portable_builder",HERE/"original-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py")
 before=S.functions(raw);need(len(before)==3338,"complete parent function census");B.parse_source(raw)
 kernel=read(HERE/"kernels.hepta");added=S.functions(kernel);need(tuple(added)==NAMES and b"".join(added.values())==kernel,"exact two complete authored bodies")
 need(not(set(added)&set(before)),"fresh helper namespace")
 emitted=raw+kernel;after=S.functions(emitted)
 need(len(after)==3340 and all(after[k]==v for k,v in before.items()),"all 3338 inherited complete bodies unchanged")
 need(emitted[:-len(kernel)]==raw and emitted[len(raw):]==kernel,"complete whole-parent inverse")
 for n,body in after.items():S.check_function(n,body)
 externals=C.check_calls({k:v.decode() for k,v in before.items()},{k:v.decode() for k,v in after.items()})
 readonly=json.loads(read(HERE/"readonly-basis.json"));need(readonly["parent_pin"]==PARENT,"read-only closure exact parent")
 for n,e in readonly["functions"].items():need(before[n]==e["body"].encode() and pin(before[n])=={"bytes":e["bytes"],"sha256":e["sha256"]},"whole read-only callee "+n)
 closure={};pending=list(NAMES)
 while pending:
  n=pending.pop()
  if n in closure:continue
  body=after[n];closure[n]=body
  targets=[x.decode() for x in re.findall(rb'"function":"(\w+)"',body)]
  need(set(targets)<=set(after),"closed read-only direct calls")
  pending.extend(targets)
 need(set(closure)==set(readonly["functions"])|set(NAMES),"complete transitive read-only census")
 operations={}
 for n,body in closure.items():
  defs=re.findall(rb"^  [^=\n]+ = ",body,re.M);ops=re.findall(rb"^  [^=\n]+ = ([A-Za-z_][A-Za-z0-9_.]*)\(",body,re.M)
  need(len(defs)==len(ops),"every assigned instruction classified "+n)
  names={x.decode() for x in ops};need(names<=READONLY_OPS,"no writes, allocation, ownership or foreign instructions "+n)
  operations[n]=sorted(names)
 semantics=json.loads(read(HERE/"semantic-basis.json"));need(semantics["parent_pin"]==PARENT,"semantic basis exact parent")
 for n,e in semantics["functions"].items():need(before[n]==e["body"].encode() and pin(before[n])=={"bytes":e["bytes"],"sha256":e["sha256"]},"whole semantic witness "+n)
 owner=read(HERE/"owners.hepta");original_owner=read(HERE/"owners-original.hepta");owner_inverse=json.loads(read(HERE/"owner-inverse.json"));edit=owner_inverse["edits"]
 need(pin(original_owner)==owner_inverse["owner_before"] and pin(owner)==owner_inverse["owner_after"],"exact owner identities")
 recovered=owner
 for old,new in [(edit["external"],""),(edit["new_branch"]+edit["blocks"],edit["old_branch"])]:
  need(recovered.count(old.encode())==1,"whole Owner inverse unique context");recovered=recovered.replace(old.encode(),new.encode(),1)
 need(recovered==original_owner,"every original Owner byte recovered")
 op=B.parse_source(original_owner,unit=True);np=B.parse_source(owner,unit=True)
 need(set(op["definitions"])==set(np["definitions"]) and op["exports"]==np["exports"],"unchanged Owner definitions and exports")
 need([n for n in op["definitions"] if op["definitions"][n]!=np["definitions"][n]]==["step_impl"],"only Owner step_impl changed")
 need(set(np["imports"])==set(op["imports"])|{"partialempty58_r142_valid"} and all(np["imports"][n]==s for n,s in op["imports"].items()),"one explicit Owner runtime import")
 for n,body in np["definitions"].items():S.check_function(n,body)
 parsed=B.parse_source(emitted)
 need(np["imports"]["partialempty58_r142_valid"]==parsed["signatures"]["partialempty58_r142_valid"],"whole helper import signature and effects")
 builder_pins=json.loads(read(HERE/"builder-dependencies.json"));builder={}
 for rel,want in builder_pins.items():
  body=read(HERE/"original-builder"/rel);need(pin(body)==want,"sealed original builder "+rel);builder[rel]=body
 ownerpath="tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
 need(builder[ownerpath]==original_owner,"Owner basis identical to sealed builder")
 inverses=json.loads(read(HERE/"builder-inverses.json"));need(len(inverses)==3,"exact three builder pin substitutions")
 derived=dict(builder);derived[ownerpath]=owner
 for e in inverses:
  body=builder[e["path"]];need(pin(body)==e["original"] and body.count(e["from"].encode())==1,"whole original builder inverse context")
  newer=body.replace(e["from"].encode(),e["to"].encode(),1)
  need(pin(newer)==e["derived"] and newer.replace(e["to"].encode(),e["from"].encode(),1)==body,"whole builder inverse")
  derived[e["path"]]=newer
 changed=[n for n in builder if derived[n]!=builder[n]]
 need(set(changed)=={ownerpath}|{e["path"] for e in inverses},"only Owner and three explicit dependency pins change")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(emitted)
 for rel,body in derived.items():
  dest=a.output/"builder"/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(body);dest.chmod(0o644)
 (a.output/"complete-delta.hepta").write_bytes(kernel)
 source_report=dict(schema="heptatorch.legacy-f32-sigmoid-tanh-owner.source.r144.v1",status="PASS_COMPLETE_SOURCE_ONLY",parent=PARENT,source=pin(emitted),functions=len(after),added_functions=list(NAMES),changed_parent_functions=[],unchanged_parent_functions=len(before),whole_parent_inverse=True,complete_parent_inverse=True,owner_before=pin(original_owner),owner_after=pin(owner),whole_owner_inverse=True,owner_changed_functions=["step_impl"],complete_owner_body_diff=True,readonly_transitive_functions=sorted(closure),readonly_operations=operations,readonly_closure_complete=True,semantic_witnesses={n:{"bytes":e["bytes"],"sha256":e["sha256"]} for n,e in semantics["functions"].items()},native_call_arity_checked=True,native_call_DAG_checked=True,native_ssa_all_functions_checked=True,external_calls=externals,builder_inverses=inverses,builder_originals=builder_pins,builder_derived={n:pin(v) for n,v in derived.items()},all_other_builder_bytes_unchanged=True,inputs=inputs,native_executed=False,runtime_qualified=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
 for path,want in inputs.items():need(pin(read(path))==want,"whole source inputs unchanged "+path)
 source_report["all_inputs_unchanged"]=True
 (a.output/"report.json").write_bytes(js(source_report))
 print(json.dumps({k:source_report[k] for k in ("status","source","functions","owner_after","readonly_transitive_functions","whole_parent_inverse","whole_owner_inverse")},sort_keys=True))
if __name__=="__main__":main()
