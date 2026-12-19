#!/usr/bin/env python3
"""Graft nine complete all-HIA pow compatibility cores into the exact verified 3802 parent."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
PARENT=dict(bytes=12314385,sha256="056985dd75734f12732987b90566c7fb8db2381f30de54e4581847da57467ec9")
POW_SOURCE=dict(bytes=190275,sha256="76fe6274847e2a497cc39839da865dc9d779071a20fd6539e562d3cdc5814dc2")
CORE=["powcompat_exp","powcompat_expscale","powcompat_exptail","powcompat_invc","powcompat_log","powcompat_logc","powcompat_logtail","powcompat_power","powcompat_round"]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def dump(p,o):
 with p.open("x") as f:f.write(json.dumps(o,sort_keys=True,indent=2)+"\n")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("parent","pow-source","pow-functions","checkers","output"):ap.add_argument("--"+n,type=Path,required=True)
 a=ap.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 parent=a.parent.read_bytes();pow_source=a.pow_source.read_bytes();assert pin(parent)==PARENT and pin(pow_source)==POW_SOURCE
 B=module(a.checkers/"basis-dense-builder.py","pow3811_dense");C=module(a.checkers/"basis-source-checker.py","pow3811_grammar");S=module(a.checkers/"basis-ssa-slot-checker.py","pow3811_ssa")
 old=B.parse_source(parent)["definitions"];upstream=B.parse_source(pow_source,unit=True)["definitions"]
 assert len(old)==3802 and len(upstream)==28 and len(CORE)==9 and not(set(CORE)&set(old))
 cores={}
 for name in CORE:
  raw=(a.pow_functions/(name+".hepta")).read_bytes();assert raw==upstream[name];cores[name]=raw
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"functions").mkdir();(a.output/"originals").mkdir()
 before=old["adam_scalar65_config"];after=before;edits=[]
 for original,replacement in (("pow192_power","powcompat_power"),("pow192_round","powcompat_round")):
  oldcall=('{"function":"'+original+'"}').encode();newcall=('{"function":"'+replacement+'"}').encode()
  assert after.count(oldcall)==2 and newcall not in after
  after=after.replace(oldcall,newcall);edits.append(dict(before=oldcall.decode(),after=newcall.decode(),count=2))
 reversed_body=after
 for edit in reversed(edits):
  assert reversed_body.count(edit["after"].encode())==edit["count"];reversed_body=reversed_body.replace(edit["after"].encode(),edit["before"].encode())
 assert reversed_body==before
 current=dict(old);current["adam_scalar65_config"]=after;current.update(cores)
 header=b"hia-asm.v1 hepta.hia.program.v8 combined_scalar66_powcompat3811_v1\n"
 source=header+b"".join(current.values());(a.output/"aggregate.hepta").write_bytes(source)
 definitions=B.parse_source(source)["definitions"];assert len(definitions)==3811
 for name,body in definitions.items():C.check_function(name,body)
 slots=S.inspect_source(source,B)
 unchanged=[name for name in old if name!="adam_scalar65_config"]
 assert len(unchanged)==3801 and all(definitions[n]==old[n] for n in unchanged)
 restored=parent.split(b"\n",1)[0]+b"\n"+b"".join(before if n=="adam_scalar65_config" else definitions[n] for n in old)
 assert restored==parent
 closure=set();todo=list(CORE)
 while todo:
  name=todo.pop()
  if name in closure:continue
  assert name in upstream;closure.add(name)
  todo.extend(m.decode() for m in re.findall(rb'call\([^()]*\) \{"function":"([^"]+)"\}',upstream[name]))
 shared=[]
 for name in sorted(closure-set(CORE)):
  assert name in old and old[name]==upstream[name],("shared dependency mismatch",name)
  shared.append(dict(name=name,**pin(old[name])))
 external={}
 for name,body in definitions.items():
  for match in re.finditer(rb'call\(([^()]*)\) \{"function":"([^"]+)"\}',body):
   callee=match[2].decode();argc=len(match[1].split(b",")) if match[1] else 0
   if callee in definitions:
    params=definitions[callee].split(b"\n",1)[0].split(b"(",1)[1].split(b")",1)[0]
    assert argc==(len(params.split(b",")) if params else 0),(name,callee,argc)
   else:external.setdefault(callee,set()).add(argc)
 (a.output/"originals/adam_scalar65_config.hepta").write_bytes(before)
 for name in ["adam_scalar65_config",*CORE]:(a.output/"functions"/(name+".hepta")).write_bytes(definitions[name])
 report=dict(schema="heptatorch.scalar66.powcompat3811.source.v1",status="PASS_COMPLETE_SOURCE_GRAMMAR_SSA_ARITY_AND_WHOLE_PARENT_INVERSE",parent=PARENT,source=pin(source),upstream_standalone_source=POW_SOURCE,functions=3811,unchanged_parent_functions=3801,changed_function="adam_scalar65_config",changed_function_before=pin(before),changed_function_after=pin(after),call_edits=edits,whole_changed_function_inverse=True,whole_parent_inverse=True,new_core_functions=[dict(name=n,**pin(cores[n])) for n in CORE],all_core_dependencies_are_HIA=True,shared_core_dependencies_identical_to_standalone_and_parent=shared,highest_ssa_slot=max(x["highest_ssa_slot"] for x in slots),external_calls={k:sorted(v) for k,v in sorted(external.items())},public_protocols_unchanged=True,old_power_functions_preserved=True,old_128_byte_scratch_preflight_preserved=True,native_executed=False,numeric_qualification_granted=False,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False)
 dump(a.output/"derivation.json",report);print(json.dumps({k:v for k,v in report.items() if k not in ("new_core_functions","shared_core_dependencies_identical_to_standalone_and_parent","external_calls")},sort_keys=True),flush=True)
if __name__=="__main__":main()

