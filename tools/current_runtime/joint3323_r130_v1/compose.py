#!/usr/bin/env python3
"""Compose full per-node partial backward with the joint ScalarType runtime."""
import argparse,hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10834921,sha256="3f252d5aa12663bce8b3bdb633729c503a80365473fb117cda432ecba1eb7022")
COMPONENT_PARENT=dict(bytes=10759185,sha256="727df5263050ec299956620eca9e93886770858b26c3e236bd3c91cbffad65f4")
COMPONENT_SOURCE=dict(bytes=10808110,sha256="a81e3931acac43c9d7d3b75e2832989886f8a70f9214e56c28646d31fa2d173b")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"whole ordinary file")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 return b
def module(n):
 p=HERE/n;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def replace(raw,before,after):
 need(raw.count(before)==1 and after not in raw,"unique complete function replacement");return raw.replace(before,after,1)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source producer")
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True);p.add_argument("--component-parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 ir=read(HERE/"source-index.json");idx=json.loads(ir)
 need(set(q.name for q in HERE.iterdir())==set(idx["files"])|{"source-index.json"},"entire producer file census")
 for n,w in idx["files"].items():need(pin(read(HERE/n))==w,"whole producer "+n)
 S=module("basis-source-checker.py");C=module("basis-call-checker.py")
 raw=read(a.parent);cr=read(a.component_parent)
 need(pin(raw)==PARENT and pin(cr)==COMPONENT_PARENT,"whole exact two parents")
 old=S.functions(raw);co=S.functions(cr)
 need(len(old)==3308 and len(co)==3268,"full parent populations")
 dr=read(HERE/"component-delta.hepta");d=S.functions(dr);ar=read(HERE/"component-admission.json");ad=json.loads(ar)
 need(b"".join(d.values())==dr and len(d)==16 and ad["parent"]==COMPONENT_PARENT and ad["source"]==COMPONENT_SOURCE and ad["functions"]==3283 and ad["complete_parent_inverse"],"complete component records")
 need(ad["changed"]==["partial_command"] and set(d)==set(ad["added"])|{"partial_command"} and len(ad["added"])==15,"exact 15 plus 1 component")
 new={n:b for n,b in d.items() if n!="partial_command"}
 need(not set(new)&set(old) and not set(new)&set(co),"all additions fresh")
 component=replace(cr,co["partial_command"],d["partial_command"])+b"".join(new.values())
 need(pin(component)==COMPONENT_SOURCE and len(S.functions(component))==3283,"whole independently qualified 3283 reconstructed")
 component_inverse=replace(component[:-len(b"".join(new.values()))],d["partial_command"],co["partial_command"])
 need(component_inverse==cr,"whole component parent inverse")
 invs=[]
 for inv in ad["complete_specialization_and_wrapper_inverses"]:
  n=inv["name"];original=inv["complete_original"].encode()
  need(original==co[n] and pin(original)==inv["original"],"whole original inverse source "+n)
  need(old[n]==co[n],"whole specialization base unchanged in joint source "+n)
  if inv["kind"]=="whole_specialization":
   body=d[inv["new_name"]];need(pin(body)==inv["derived"],"whole specialized body")
   for e in reversed(inv["edits"]):
    before=e["before"].encode();after=e["after"].encode();need(body.count(after)==e["occurrences"],"all inverse occurrences")
    body=body.replace(after,before)
   need(body==original,"entire specialization inverse")
  else:
   need(inv["kind"]=="whole_dispatch" and n=="partial_command" and pin(d[n])==inv["derived"],"whole dispatch inverse")
  invs.append(dict(name=n,kind=inv["kind"],original=pin(original),joint_original_equal=True))
 suffix=b"".join(new.values())
 source=replace(raw,old["partial_command"],d["partial_command"])+suffix;current=S.functions(source)
 need(len(current)==3323 and set(current)==set(old)|set(new),"complete joined function census")
 need(current==dict(old,**d),"complete joined function map")
 need(replace(source[:-len(suffix)],d["partial_command"],old["partial_command"])==raw,"every byte of joint parent inverse")
 need(all(current[n]==b for n,b in old.items() if n!="partial_command"),"all other 3307 whole bodies unchanged")
 need(current["ranknf64partial_previous_partial_command"]==old["partial_command"].replace(b"fn partial_command(",b"fn ranknf64partial_previous_partial_command(",1),"entire current fallback retained")
 for n,b in current.items():S.check_function(n,b)
 need(S.external(old)==S.external(current),"whole external dependencies unchanged")
 dependencies=C.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
 import re
 def closure(functions,roots):
  seen=set();pending=list(roots)
  while pending:
   n=pending.pop()
   if n in seen:continue
   need(n in functions,"complete closure member "+n);seen.add(n)
   for dep in re.findall(rb'"function"\s*:\s*"([^"]+)"',functions[n]):
    target=dep.decode()
    if target in functions:pending.append(target)
  return seen
 cf=S.functions(component);cc=closure(cf,["partial_command"]);jc=closure(current,["partial_command"])
 changed_closure={n:dict(component=pin(cf[n]),joint=pin(current[n])) for n in sorted(cc&jc) if cf[n]!=current[n]}
 added_closure={n:pin(current[n]) for n in sorted(jc-cc)}
 protected={n:pin(current[n]) for n in old if n.startswith("scalartype3294_") or n in ("command","entry","ua2019_entry","backward_command","gradient_assign","gradient_object_command","ranknmmad3128_held_plain_input","ranknheldplain3232_live_selected","ranknf64prefix_previous_partial_command","ranknf64prefix_previous_u1524_rankn_fill_admit","ranknf64prefix_previous_u1524_rankn_fill_lookup")}
 need(all(current[n]==old[n] for n in protected),"entire shared gradient, detach, type and fallback bodies preserved")
 for n,w in idx["files"].items():need(pin(read(HERE/n))==w,"whole producer final reread "+n)
 need(read(a.parent)==raw and read(a.component_parent)==cr and read(HERE/"source-index.json")==ir,"whole inputs unchanged")
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.joint3323.partial-source.r130.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  source=pin(source),parent=PARENT,component_parent=COMPONENT_PARENT,reconstructed_component=pin(component),
  functions=3323,added=list(new),changed=["partial_command"],whole_parent_inverse=True,
  whole_component_parent_inverse=True,whole_current_fallback_preserved=True,
  all_other3307_functions_unchanged=True,all3323_function_SSA_checked=True,
  original_specialization_inverses=invs,external_calls=dependencies,complete_call_arities_and_DAG_checked=True,
  complete_partial_closure=dict(component_functions=len(cc),joint_functions=len(jc),changed=changed_closure,added=added_closure),
  whole_protected_bodies=protected,source_inputs=idx,source_index=pin(ir),
  all_inputs_unchanged=True,source_admission_does_not_transfer_numerical_qualification=True,
  actual_native_executed=False,full_pytorch_rewrite_complete=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
