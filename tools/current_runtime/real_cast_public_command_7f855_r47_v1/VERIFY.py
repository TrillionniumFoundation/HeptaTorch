"""Independent full-source ABI, ownership and unchanged-body verification."""
import hashlib
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
PREFIX="tools/current_runtime/source/"
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def typed(value):
 if isinstance(value,bytes):return{"type":"bytes","hex":value.hex()}
 if isinstance(value,tuple):return{"type":"tuple","items":[typed(v)for v in value]}
 if isinstance(value,list):return{"type":"list","items":[typed(v)for v in value]}
 if isinstance(value,dict):return{"type":"dict","items":[[typed(k),typed(v)]for k,v in value.items()]}
 if value is None or type(value)in(str,int,bool):return{"type":type(value).__name__,"value":value}
 raise TypeError("unsupported proof value "+type(value).__name__)
def untyped(value):
 t=value["type"]
 if t=="bytes":return bytes.fromhex(value["hex"])
 if t=="tuple":return tuple(untyped(v)for v in value["items"])
 if t=="list":return[untyped(v)for v in value["items"]]
 if t=="dict":return{untyped(k):untyped(v)for k,v in value["items"]}
 need(t in("NoneType","str","int","bool"),"known scalar proof type");return value["value"]
def verify(M,before,after,spec,adaptation,old_units,new_units,old_summary,new_summary,evidence):
 need(set(before)==set(after)and len(before)==82,"all82 membership")
 f,move=spec["functions"][0],spec["relocations"][0];changed_owners={r["path"]for r in adaptation["owners"]}
 need({p for p in before if before[p]!=after[p]}=={RP,MP,*changed_owners},"exact four changed source files")
 old,new=M.parse_source(before[RP]),M.parse_source(after[RP])
 need(old["signatures"]==new["signatures"]and set(old["definitions"])==set(new["definitions"]),"all aggregate ABI/effects/function names")
 need(old["definitions"][f["name"]]==f["whole_before"].encode()and new["definitions"][f["name"]]==f["whole_after"].encode(),"entire command endpoints")
 for name,body in old["definitions"].items():
  if name!=f["name"]:need(new["definitions"][name]==body,"all other aggregate function bytes unchanged")
 need(old["definitions"][move["name"]]==new["definitions"][move["name"]]==move["body"].encode(),"unchanged relocated aggregate body")
 for name,row in evidence["functions"].items():need(old["definitions"][name]==row["whole_utf8"].encode()and pin(old["definitions"][name])=={k:row[k]for k in("bytes","sha256")},"complete source-evidence function "+name)
 for k in("functions","blocks","instructions"):
  need(old[k]==adaptation["parent_counts"][k]and new[k]==adaptation["expected_counts"][k],"exact aggregate count "+k)
 need(len(M.CALL.findall(after[RP]))-len(M.CALL.findall(before[RP]))==adaptation["expected_delta"]["static_calls"],"complete aggregate static-call delta")
 need(len(old_units)==len(new_units)==64,"all64 original unit order")
 old_providers={};new_providers={};unit_records=[];old_external=new_external=0
 rowmap={r["path"]:r for r in adaptation["owners"]}
 for (be,bb,bu),(ae,ab,au)in zip(old_units,new_units):
  need(be["name"]==ae["name"]and be["path"]==ae["path"],"original unit name/order")
  path=PREFIX+be["path"]
  for exports,providers in((bu["exports"],old_providers),(au["exports"],new_providers)):
   for name in exports:need(name not in providers,"unique exported provider");providers[name]=path
  if path not in changed_owners:need(bb==ab,"other62 whole units unchanged")
  else:
   row=rowmap[path];need(pin(bb)==row["before"]and pin(ab)==row["after"],"whole owner before/after")
   for label,u,raw in(("before",bu,bb),("after",au,ab)):
    expected=row["counts_"+label]
    for k in("functions","blocks","instructions"):need(u[k]==expected[k],"whole owner count "+k)
    need(len(u["signatures"])==expected["signatures"]and len(M.CALL.findall(raw))==expected["static_calls"],"owner signatures/static calls")
    need(sum(t.decode()in u["imports"]for t in M.CALL.findall(raw))==expected["external_calls"],"original external call convention")
   removed=set(bu["definitions"])-set(au["definitions"]);added=set(au["definitions"])-set(bu["definitions"])
   need((removed,added)==(({move["name"]},set())if path==move["source"]else(set(),{move["name"]})),"only declared complete definition relocation")
   for name in set(bu["definitions"])&set(au["definitions"]):
    need(bu["signatures"][name]==au["signatures"][name],"retained exact ABI")
    need(au["definitions"][name]==(f["whole_after"].encode()if name==f["name"]else bu["definitions"][name]),"all retained owner bodies")
   if path==move["source"]:
    want=dict(bu["imports"]);want["cast_public_to_copy_r48_v1"]=new["signatures"]["cast_public_to_copy_r48_v1"]
    need(au["imports"]==want and au["exports"]==[n for n in bu["exports"]if n!=move["name"]],"source exact import and export")
    need(bu["definitions"][move["name"]]==move["body"].encode(),"source relocated preimage")
   else:
    want=dict(bu["imports"]);need(want.pop(move["name"])==old["signatures"][move["name"]],"old imported ABI")
    for name in("rankn_minmax_command","rankn_minmax_previous_command"):need(name not in want,"fresh target import");want[name]=new["signatures"][name]
    need(au["imports"]==want and au["exports"]==bu["exports"]+[move["name"]],"target exact import and export")
    need(au["definitions"][move["name"]]==move["body"].encode()and au["signatures"][move["name"]]==old["signatures"][move["name"]],"unchanged moved body/ABI")
  old_external+=sum(t.decode()in bu["imports"]for t in M.CALL.findall(bb));new_external+=sum(t.decode()in au["imports"]for t in M.CALL.findall(ab))
  detail=dict(name=ae["name"],path=path,before=pin(bb),after=pin(ab),before_signatures=bu["signatures"],after_signatures=au["signatures"],before_imports=bu["imports"],after_imports=au["imports"],before_exports=bu["exports"],after_exports=au["exports"])
  encoded=typed(detail);need(untyped(encoded)==detail,"lossless complete typed ABI proof");unit_records.append(encoded)
 need(set(old_providers)==set(new_providers),"all exported names preserved")
 need({n for n in old_providers if old_providers[n]!=new_providers[n]}=={move["name"]},"one exported-provider move only")
 need(old_providers[move["name"]]==move["source"]and new_providers[move["name"]]==move["target"],"exact exported-provider route")
 need(old_external==adaptation["parent_counts"]["external_calls"]and new_external==adaptation["expected_counts"]["external_calls"],"entire original external-call totals")
 return dict(schema="r47.public60018.bridge.complete64-abi-proof.v1",status="PASS_EXACT_ABI_OWNERSHIP_AND_COMPLETE_SOURCE_RELATION",units=unit_records,old_providers=old_providers,new_providers=new_providers,old_summary=old_summary,new_summary=new_summary,limits=M.LIMITS,external_calls_before=old_external,external_calls_after=new_external,changed_functions=[f["name"]],relocated_function=move["name"],unchanged_aggregate_functions=old["functions"]-1,other62_units_unchanged=True)
