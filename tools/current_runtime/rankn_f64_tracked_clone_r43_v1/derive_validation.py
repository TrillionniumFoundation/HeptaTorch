#!/usr/bin/env python3
"""Derive an independent binary64 owning-clone validator; retain original half validators byte for byte."""
import hashlib,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
expected=json.loads((HERE/"VALIDATOR_INPUTS.json").read_bytes())
before={}
for name,record in expected["files"].items():
 raw=(HERE/"inputs"/name).read_bytes();assert pin(raw)==record;before[name]=raw.decode()
changes={};created={}
def derive(old_name,new_name,edits):
 old=before[old_name+".hepta"];text=old;actual=[{"before":"fn "+old_name+"(","after":"fn "+new_name+"("}]+edits
 for item in actual:
  assert text.count(item["before"])==1,(old_name,item["before"])
  text=text.replace(item["before"],item["after"],1)
 back=text
 for item in reversed(actual):
  assert back.count(item["after"])==1
  back=back.replace(item["after"],item["before"],1)
 assert back==old
 created[new_name+".hepta"]=text;changes[new_name]={"basis":old_name,"basis_pin":pin(old.encode()),"edits":actual,"whole_function_inverse":True}
 return text
def change(a,b):return {"before":a,"after":b}
derive("typedinline2757_previous_header","r43_f64_clone_header",[
 change('  av14:u64 = const() {"value":5}\n  av15:bool = compare.eq(av11,av14)\n  av16:u64 = const() {"value":6}\n  av17:bool = compare.eq(av11,av16)\n  av18:bool = bool.or(av15,av17)',
 '  av14:u64 = const() {"value":4}\n  av15:bool = compare.eq(av11,av14)\n  av16:u64 = const() {"value":64}\n  av17:bool = compare.le(av8,av16)\n  av18:bool = bool.and(av15,av17)')])
derive("typedinline2757_clone_selected","r43_f64_clone_selected",[
 change('  v9:u64 = const() {"value":0}','  v9:u64 = const() {"value":5}'),
 change('  v11:u64 = const() {"value":4}','  v11:u64 = const() {"value":64}'),
 change('  typed_half:u64 = const() {"value":5}\n  typed_bf16:u64 = const() {"value":6}\n  typed_is_half:bool = compare.eq(v25,typed_half)\n  typed_is_bf16:bool = compare.eq(v25,typed_bf16)\n  v27:bool = bool.or(typed_is_half,typed_is_bf16)',
 '  typed_double:u64 = const() {"value":4}\n  v27:bool = compare.eq(v25,typed_double)')])
core=before["typedclone2711_core_structure.hepta"]
assert pin(core.encode())=={"bytes":15546,"sha256":"6f7016372794d351c56a2f605003667929577a47bee8a9daf2527c7fb2c072a2"}
first=core.index('  v5:u64 = const()');last=core.index('  v246:u64 = const()')
old_fields=core[first:last];consts={};addresses={};sets={};ordered=[]
for line in old_fields.splitlines():
 m=re.fullmatch(r'  (\w+):u64 = const\(\) (.*)',line)
 if m:
  consts[m[1]]=json.loads(m[2])["value"]
  if consts[m[1]]==0:sets[m[1]]=set()
  continue
 m=re.fullmatch(r'  (\w+):u64 = int.add.wrap\(v4,(\w+)\)',line)
 if m:addresses[m[1]]=consts[m[2]];continue
 m=re.fullmatch(r'  (\w+):u64 = call\(fields_s,(\w+)\) {"function":"getw"}',line)
 if m:
  off=addresses[m[2]];ordered.append(off);sets[m[1]]={off};continue
 m=re.fullmatch(r'  (\w+):u64 = bit.or\((\w+),(\w+)\)',line)
 assert m,line
 sets[m[1]]=sets[m[2]]|sets[m[3]]
used=sorted(sets["v245"])
plan=json.loads(before["zero-field-plan.json"])
assert ordered==plan["ordered_read_offsets"] and used==plan["zero_predicate_offsets"]
read_masks=[int(x)for x in plan["read_masks_u64"]];zero_masks=[int(x)for x in plan["zero_masks_u64"]]
def offsets(ms):return [i*8 for i in range(84)if ms[i//64]&(1<<(i%64))]
assert offsets(read_masks)==ordered and offsets(zero_masks)==used
assert len(ordered)==60 and len(used)==55
assert sorted(set(ordered)-set(used))==[208,360,384,392,600]
assert all([x for x in used if x!=removed]!=used for removed in used)
derive("typedclone2711_core_structure","r43_f64_clone_core_structure",[
 change('{"function":"typedclone2711_header"}','{"function":"r43_f64_clone_header"}'),
 change(old_fields,'  v245:u64 = call(fields_s,v4) {"function":"r43_f64_clone_reserved_fields"}\n'),
 change('  v349:u64 = const() {"value":2}','  v349:u64 = const() {"value":8}'),
 change('{"function":"typedclone2711_owner_census"}','{"function":"r43_f64_clone_owner_census"}')])
derive("typedclone2711_owner_census","r43_f64_clone_owner_census",[
 change('{"function":"typedclone2711_clone_selected"}','{"function":"r43_f64_clone_selected"}'),
 change('{"function":"typedclone2711_header"}','{"function":"r43_f64_clone_header"}')])
derive("typedclone2711_copy_structure","r43_f64_clone_copy_structure",[
 change('{"function":"typedclone2711_core_structure"}','{"function":"r43_f64_clone_core_structure"}'),
 change('{"function":"typed_autograd217_binding_valid"}','{"function":"ranknmmad3128_binding"}'),
 change('{"function":"typedclone2711_owner_census"}','{"function":"r43_f64_clone_owner_census"}')])
for name in ("r43_f64_clone_reserved_fields","r43_f64_clone_source_valid","r43_f64_clone_valid"):
 text=(HERE/"fragments"/(name+".hepta")).read_text()
 created[name+".hepta"]=text;changes[name]={"new_function":True,"source":pin(text.encode())}
for name,text in created.items():put(HERE/"patch"/"new"/name,text.encode())
report={"status":"PASS_SOURCE_DERIVATION_ONLY","native_executed":False,"original_half_functions_unchanged":True,"new_functions":{n:pin(t.encode())for n,t in created.items()},"derivations":changes,"read_order":ordered,"zero_predicate_offsets":used,"read_but_not_in_zero_predicate":[208,360,384,392,600],"dual_mask":plan,"zero_field_read_callsite_count":1,"all_60_original_reads_preserved_in_order":True,"all_55_zero_checks_preserved":True,"single_check_removal_controls":55,"source_validation_chain":"Each complete core requires parent index > 0 and < child index. Iterative validation reaches a fully validated owning F64 leaf; no arbitrary depth threshold and no recursive validation.","admission_scope":"F64 owning tracked rank5..64 leaf and true kind17 clone chains, complete current leaf layout/census/count guards unchanged.","complete_runtime_or_qualification_claimed":False}
put(HERE/"VALIDATOR_DERIVATION.json",enc(report))
print(json.dumps({"status":report["status"],"new_functions":report["new_functions"],"report":pin((HERE/"VALIDATOR_DERIVATION.json").read_bytes())},sort_keys=True),flush=True)
