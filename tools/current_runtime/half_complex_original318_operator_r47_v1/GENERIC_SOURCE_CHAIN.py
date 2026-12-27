"""Verify the explicit frozen-complex17 to generic-fill source delta; never execute native."""
import hashlib,json,pathlib,re,types,zlib
SPEC={"bytes":119449,"sha256":"1a466169d5c03b77e98526002adba65b2b8dd1dabc89984e8180f6c03e95f207"}
APPLY={"bytes":14403,"sha256":"d2dc986a480b4ad1c2798fd434b0c1b5fc77ed123a5fb9c9a22a66fe87674bcc"}
GROUPS={"source82":82,"client14":14,"canonical_client14":14}
RT="tools/current_runtime/source/runtime.hepta"
MR="tools/current_runtime/source/manifest.json"
def need(value,message):
 if not value:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def edits(raw,rows):
 result=raw
 for row in rows:
  a,b=row["before"].encode(),row["after"].encode()
  need(result.count(a)==1,"unique complete generic edit");result=result.replace(a,b,1)
 for row in reversed(rows):
  a,b=row["before"].encode(),row["after"].encode()
  need(result.count(b)==1,"unique complete generic reverse");result=result.replace(b,a,1)
 need(result==raw,"whole generic edit inverse")
 result=raw
 for row in rows:result=result.replace(row["before"].encode(),row["after"].encode(),1)
 return result
def verify(read,q,index,source,builder):
 spec_raw=read(q["specification"]);need(pin(spec_raw)==SPEC,"published generic spec bytes")
 S=json.loads(spec_raw);need(S["schema"]=="r47.generic-tocopy-nograd-fill.exact-source-increment.v1","generic spec schema")
 need(pin(read(q["apply"]))==APPLY,"published generic apply bytes")
 R=json.loads(read(q["report"]));I=json.loads(read(q["index"]))
 need(R["status"]=="PASS_ORIGINAL_SOURCE_CHECKS_ONLY" and R["index"]==q["index"],"actual successful generic source gate")
 need(R["compiler_executed"]is False and R["linker_executed"]is False and R["native_executed"]is False and R["all28_unchanged"]is True,"generic source-only scope")
 need(R["inverse"]==q["inverse"] and R["inverse_identity"]==q["inverse_identity"],"exact inverse report pointers")
 identity=json.loads(read(q["inverse_identity"]));need(identity["compressed"]==q["inverse"],"exact compressed inverse pointer")
 packed=read(q["inverse"]);decoder=zlib.decompressobj()
 raw=decoder.decompress(packed)+decoder.flush()
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==identity["decoded"],"complete inverse decompression identity")
 X=json.loads(raw)
 need(X["schema"]=="r47.generic-fill.whole-source-and-clients-inverse.v1" and X["specification"]==S,"whole generic inverse schema/spec")
 need(X["all82_forward_inverse"]is True and X["all28_unchanged"]is True,"all original source/client inverse")
 need(I["unit_count"]==64 and I["limits"]==index["limits"]==S["original_limits"]==builder.LIMITS,"same original64 and14 limits")
 final={"source82":source}
 for group,count in GROUPS.items():
  need(len(index[group])==len(I[group])==count and index[group].keys()==I[group].keys(),"complete final group "+group)
  for name in I[group]:need(ident(index[group][name])==ident(I[group][name]),"generic/final identity "+group+"/"+name)
  if group!="source82":final[group]={name:read(e)for name,e in index[group].items()}
 before={}
 for group,count in GROUPS.items():
  g=X["groups"][group];values=final[group]
  need(len(values)==len(g["before"])==len(g["after"])==count and values.keys()==g["before"].keys()==g["after"].keys(),"whole inverse membership")
  need(g["whole_inverse"]is True,"whole inverse declaration")
  for name,value in values.items():need(pin(value)==g["after"][name],"whole final bytes "+group+"/"+name)
  restored=dict(values)
  for name,change in g["changed"].items():
   a,b=change["whole_before_utf8"].encode(),change["whole_after_utf8"].encode()
   need(pin(a)==change["before"]==g["before"][name] and pin(b)==change["after"]==g["after"][name],"changed-file complete identity")
   need(restored[name]==b,"changed-file actual final");restored[name]=a
  need({name for name in values if values[name]!=restored[name]}==set(g["changed"]),"exact changed membership")
  for name,value in restored.items():need(pin(value)==g["before"][name]==ident(X["parent_index"][group][name]),"whole restored parent "+group+"/"+name)
  forward=dict(restored)
  for name,change in g["changed"].items():
   need(forward[name]==change["whole_before_utf8"].encode(),"complete forward before");forward[name]=change["whole_after_utf8"].encode()
  need(forward==values,"complete group forward")
  if group!="source82":need(not g["changed"] and restored==values,"all28 unchanged")
  before[group]=restored
 expected={RT,MR,*S["changed_owner_paths"]}
 need(set(X["groups"]["source82"]["changed"])==expected==set(R["changed_files"]),"exact five changed source files")
 restored=dict(source)
 for op in reversed(X["operations"]):
  path,at=op["path"],op["offset"];a,b=op["inserted_utf8"].encode(),op["removed_utf8"].encode()
  need(path in expected and type(at)is int and at>=0 and restored[path][at:at+len(a)]==a,"exact inverse operation")
  restored[path]=restored[path][:at]+b+restored[path][at+len(a):]
 need(restored==before["source82"],"complete operation-based source82 reverse")
 forward=dict(restored)
 for op in X["operations"]:
  path,at=op["path"],op["offset"];a,b=op["removed_utf8"].encode(),op["inserted_utf8"].encode()
  need(forward[path][at:at+len(a)]==a,"exact forward operation")
  forward[path]=forward[path][:at]+b+forward[path][at+len(a):]
 need(forward==source,"complete operation-based source82 forward")
 # Both inputs are complete original runtime envelopes, never naked function fragments.
 old=builder.parse_source(before["source82"][RT]);new=builder.parse_source(source[RT])
 need(old["signatures"]==new["signatures"] and old["definitions"].keys()==new["definitions"].keys(),"all complete runtime ABIs")
 need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}==set(S["functions"]),"only three overwritten functions")
 F=S["functions"];admit=F["native_f32_nograd_fill_admit_v1"]
 variant=X["variant"];need(variant==R["variant"] and variant in admit["variants"],"fixed fill variant")
 rows={"native_f32_nograd_fill_admit_v1":dict(admit["variants"][variant],owner=admit["owner"]),
       "f32_grad_fill_previous_tensor_v1":F["f32_grad_fill_previous_tensor_v1"],"complex_fill_v1":F["complex_fill_v1"]}
 for name,row in rows.items():
  a,b=row["whole_before_utf8"].encode(),row["whole_after_utf8"].encode()
  need(pin(a)==ident(row["before"]) and pin(b)==ident(row["after"]),"three whole body pins")
  need(old["definitions"][name]==a and new["definitions"][name]==b and edits(a,row["edits"])==b,"three complete bodies/edits/inverses")
 def owner_maps(group):
  manifest=json.loads(group[MR]);owners={};units={}
  need(len(manifest["units"])==64,"whole64 manifest")
  for entry in manifest["units"]:
   path="tools/current_runtime/source/"+entry["path"];unit=builder.parse_source(group[path],unit=True);units[path]=unit
   if entry["name"]in("rng03","owners"):continue
   for name,body in unit["definitions"].items():
    need(name not in owners,"single function owner");owners[name]=path
  return owners,units
 old_owners,old_units=owner_maps(before["source82"]);new_owners,new_units=owner_maps(source)
 need(old_owners==X["old_owners"] and new_owners==X["new_owners"],"complete owner maps")
 relocation=S["relocation"];moved=relocation["function"]
 expected_owners=dict(old_owners);expected_owners[moved]=relocation["new_owner"]
 need(new_owners==expected_owners and old_owners[moved]==relocation["old_owner"],"single explicit ABI-preserving relocation")
 support_paths={"tools/current_runtime/source/"+entry["path"]for entry in json.loads(source[MR])["units"]if entry["name"]in("rng03","owners")}
 for owner,unit in new_units.items():
  prior=old_units[owner]
  if owner in support_paths:
   need(source[owner]==before["source82"][owner] and unit==prior,"fixed support whole bytes unchanged");continue
  names=set(prior["definitions"])
  if owner==relocation["old_owner"]:names.remove(moved)
  if owner==relocation["new_owner"]:names.add(moved)
  need(set(unit["definitions"])==set(unit["exports"])==names,"complete owner definitions/exports")
  for name,sig in prior["imports"].items():need(unit["imports"][name]==sig,"all old imports retained")
  if owner not in S["changed_owner_paths"]:need(source[owner]==before["source82"][owner],"all other complete owners unchanged")
 for name,row in S["required_complete_graph_dependencies"].items():
  need(old_owners[name]==new_owners[name]==row["owner"],"complete graph owner")
  need(old["definitions"][name]==new["definitions"][name] and any(pin(new["definitions"][name])==ident(p)for p in row["accepted_complete_bodies"]),"complete unchanged graph body "+name)
 for name,row in S["unchanged_numerical_dependencies"].items():
  need(old_owners[name]==new_owners[name]==row["owner"] and pin(old["definitions"][name])==pin(new["definitions"][name])==ident(row),"complete original numeric dependency "+name)
 for name,row in S["exact_rng_dependencies"].items():
  need(pin(old_units[row["owner"]]["definitions"][name])==pin(new_units[row["owner"]]["definitions"][name])==ident(row),"complete unchanged RNG dependency")
 parent_index=X["parent_index"]
 nested_schema="r47.half-complex-draft-source-index.v2"
 parent_counts=parent_index["counts"]if parent_index.get("schema")==nested_schema else parent_index
 count_keys=("unit_count","functions","blocks","instructions","external_calls")
 need(isinstance(parent_counts,dict)and all(k in parent_counts for k in count_keys),"complete parent counts")
 if parent_counts is not parent_index:
  for k in count_keys:need(k not in parent_index or parent_index[k]==parent_counts[k],"conflicting parent count "+k)
 need(parent_counts["unit_count"]==64,"complete parent64 count")
 def parent_bind(path,digest):
  names=[n for n,e in parent_index["source82"].items()if e["path"]==str(path)]
  need(len(names)==1,"one exact reconstructed source path")
  b=before["source82"][names[0]];need(pin(b)["sha256"]==digest,"reconstructed source digest");return b
 _,parent_units,parent_gate=builder.check_sources(json.loads(before["source82"][MR]),pathlib.Path(parent_index["source82"][MR]["path"]).parent,parent_bind)
 need(len(parent_units)==64 and parent_index["limits"]==builder.LIMITS,"original complete parent gate")
 for key,delta in S["expected_delta"].items():
  need(new[key]-old[key]==delta,"exact generic source delta "+key)
  need(I[key]==new[key] and parent_counts[key]==old[key],"complete actual count "+key)
 need(R["source_gate"]["limits"]==X["candidate_source_gate"]["limits"]==X["original_source_gate"]["limits"]==builder.LIMITS,"all recorded original14 limits")
 return old["definitions"],dict(
  schema="r47.original318.explicit-generic-fill-chain-fact.v1",specification=q["specification"],apply=q["apply"],
  actual_source_report=q["report"],generic_source_index=q["index"],inverse=q["inverse"],inverse_identity=q["inverse_identity"],
  exact_three_whole_function_inverses={name:dict(before=pin(old["definitions"][name]),after=pin(new["definitions"][name]))for name in rows},
  full82_forward_inverse=True,all28_unchanged=True,relocation=relocation,recomputed_complete_parent_source_gate=parent_gate,
  compiler_executed=False,native_executed=False,inherited_native_qualification=False)
