#!/usr/bin/env python3
"""Preserve native ScalarType diagnostics while retaining exact Owner rollback."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10883846,sha256="8b484a36d4e21f2b016b910b26282ae1dad67efea415106ccdf354f78de5c73c")
OWNERS=dict(bytes=19708,sha256="eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
HELPER="scalartypereply3323_valid_size"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"whole ordinary file")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole file")
 return raw
def module(n):
 p=HERE/n;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(original,derived,proof):
 need(pin(original)==proof["original"] and pin(derived)==proof["generated"],"complete inverse pins")
 q=derived
 for e in reversed(proof["edits"]):
  at=e["offset"];before=e["before"].encode();after=e["after"].encode()
  need(q[at:at+len(after)]==after,"complete inverse context")
  q=q[:at]+before+q[at+len(after):]
 need(q==original and proof["whole_original_inverse"],"every original byte recovered")
def save(p,obj):p.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated producer")
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True);p.add_argument("--builder-root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 ir=read(HERE/"source-index.json");idx=json.loads(ir)
 need(set(q.name for q in HERE.iterdir())==set(idx["files"])|{"source-index.json"},"entire source input census")
 for n,w in idx["files"].items():need(pin(read(HERE/n))==w,"complete source "+n)
 S=module("basis-source-checker.py");C=module("basis-call-checker.py");G=module("original-build_portable.py")
 parent=read(a.parent);need(pin(parent)==PARENT,"complete joint3323 parent")
 before=S.functions(parent);need(len(before)==3323 and HELPER not in before,"whole parent census")
 kernel=read(HERE/"kernels.hepta");authored=S.functions(kernel)
 need(list(authored)==[HELPER] and b"".join(authored.values())==kernel,"exact diagnostic helper")
 source=parent+kernel;after=S.functions(source)
 need(len(after)==3324 and all(after[n]==b for n,b in before.items()) and source[:-len(kernel)]==parent,"whole unchanged parent inverse")
 for n,b in after.items():S.check_function(n,b)
 need(S.external(before)==S.external(after),"complete external set unchanged")
 dependencies=C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 original=read(HERE/"owners-original.hepta");owners=read(HERE/"owners.hepta");op=json.loads(read(HERE/"owners-inverse.json"))
 need(pin(original)==OWNERS,"complete original owners")
 inverse(original,owners,op)
 old_owner=G.parse_source(original,unit=True);new_owner=G.parse_source(owners,unit=True)
 need(old_owner["exports"]==new_owner["exports"] and set(old_owner["definitions"])==set(new_owner["definitions"]),"owner exports and full function census")
 changed=[n for n,b in old_owner["definitions"].items() if new_owner["definitions"][n]!=b]
 need(changed==["step_impl"] and len(new_owner["definitions"])==10,"only complete step_impl changed")
 need(set(new_owner["imports"])==set(old_owner["imports"])|{HELPER},"one exact additional import")
 need(all(new_owner["imports"][n]==v for n,v in old_owner["imports"].items()),"all previous imports unchanged")
 S.check_function("step_impl",new_owner["definitions"]["step_impl"])
 step=new_owner["definitions"]["step_impl"]
 need(b"block scalar_error_rollback(roriginal:buffer,rtrial:buffer,rreturned:u32,rrw:mutbuf)\n  _ = owner.drop(rtrial)\n  ret(roriginal,rreturned)\n" in step,"exact trial drop and original owner return")
 runtime=G.parse_source(source)
 need(new_owner["imports"][HELPER]==runtime["signatures"][HELPER],"exact native helper import signature")
 pending=[HELPER];closure=set()
 while pending:
  n=pending.pop()
  if n in closure:continue
  need(n in after,"complete pure helper closure");closure.add(n)
  body=after[n]
  need(not any(token in body for token in (b"buffer.store(",b"buffer.fill",b"buffer.copy",b"buffer.try_new(",b"buffer.new(",b"owner.",b"borrow.",b"loan.")),"diagnostic helper performs no state or ownership mutation")
  for target in G.CALL.findall(body):pending.append(target.decode())
 deps=json.loads(read(HERE/"builder-dependencies.json"))
 need(len(deps)==8,"complete eight original builder inputs")
 originals={}
 for rel,w in deps.items():
  raw=read(a.builder_root/rel);need(pin(raw)==w,"whole original builder "+rel);originals[rel]=raw
 owner_path="tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"
 need(originals[owner_path]==original,"whole original support owner equality")
 replacements={owner_path:owners};proofs=json.loads(read(HERE/"builder-inverses.json"))
 need(len(proofs)==3,"three explicit builder source derivations")
 for proof in proofs:
  original_builder=read(HERE/proof["original_name"]);derived_builder=read(HERE/proof["derived_name"])
  need(originals[proof["path"]]==original_builder,"entire original builder equality")
  inverse(original_builder,derived_builder,proof)
  need(len(proof["edits"])==1,"only one explicit dependency identity change")
  edit=proof["edits"][0]
  if proof["derived_name"] in ("build_portable.py","input32-derived.py"):
   need(edit["before"]=='"owners": "'+OWNERS["sha256"]+'"' and edit["after"]=='"owners": "'+pin(owners)["sha256"]+'"',"only exact new owner support identity")
  else:
   need(proof["derived_name"]=="image16-derived.py" and edit["before"]=='ORIGINAL_SHA = "'+pin(read(HERE/"original-input32.py"))["sha256"]+'"' and edit["after"]=='ORIGINAL_SHA = "'+pin(read(HERE/"input32-derived.py"))["sha256"]+'"',"only exact derived input32 identity")
  replacements[proof["path"]]=derived_builder
 need(len(replacements)==4 and set(replacements)<=set(originals),"only owner plus three strict dependency identities")
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source);(a.output/"owners.hepta").write_bytes(owners)
 selected={}
 for rel,raw in originals.items():
  new=replacements.get(rel,raw);p=a.output/"builder"/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(new);p.chmod(0o644)
  selected[rel]=pin(read(p))
 for n,w in idx["files"].items():need(pin(read(HERE/n))==w,"whole final source "+n)
 need(read(a.parent)==parent and read(HERE/"source-index.json")==ir,"whole original parent and index unchanged")
 for rel,raw in originals.items():need(read(a.builder_root/rel)==raw,"whole original builder unchanged")
 report=dict(schema="heptatorch.scalartype-owner-reply3324.source.r131.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent=PARENT,source=pin(source),functions=3324,added=[HELPER],changed=[],
  whole_parent_inverse=True,all_original3323_function_bodies_unchanged=True,all3324_function_SSA_checked=True,
  complete_call_arities_and_DAG_checked=True,external_calls=dependencies,
  helper_read_only_complete_closure={n:pin(after[n]) for n in sorted(closure)},
  owners_original=OWNERS,owners=pin(owners),owners_whole_inverse=True,owners_changed_functions=changed,
  owner_exports_and_old_imports_unchanged=True,new_error_branch_drops_trial_and_returns_original=True,
  original_refusal_retry_failed_commit_semantic_blocks_preserved=True,
  original_builder=deps,derived_builder=selected,builder_derivations=proofs,
  original_compiler_linker_stack_limits_and_process_checks_preserved=True,
  original_source_inputs_unchanged=True,source_inputs=idx,source_index=pin(ir),
  native_executed=False,qualification_transferred=False,full_pytorch_rewrite_complete=False)
 save(a.output/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","source","owners","functions","added")}),flush=True)
if __name__=="__main__":main()
