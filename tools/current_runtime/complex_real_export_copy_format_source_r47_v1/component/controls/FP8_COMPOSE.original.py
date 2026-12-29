"""Pure exact FP8 source composition; no filesystem, process or native operations."""
import copy,hashlib,json,re
GROUPS=("source82","client14","canonical_client14")
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
PREFIX="tools/current_runtime/source/"
BP="tools/current_runtime/build.py"
COUNTS={"functions":4459,"blocks":44324,"instructions":211201,"external_calls":25193,"unit_count":64}
DELTA={"functions":1,"blocks":26,"instructions":278}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def once(raw,old,new):
 need(type(raw)is bytes and type(old)is bytes and type(new)is bytes and old and old!=new,"nonempty byte edit")
 need(raw.count(old)==1,"unique complete preimage")
 at=raw.index(old);need(new not in raw[:at]and new not in raw[at+len(old):],"new span absent outside exact preimage")
 result=raw[:at]+new+raw[at+len(old):]
 need(result.count(new)==1 and result.replace(new,old,1)==raw,"unique complete reverse")
 return result
def abi(signature):
 parameters,results,effects=signature
 result=dict(parameters_ascii=[x.decode("ascii")for x in parameters],results_ascii=[x.decode("ascii")for x in results],effects_ascii=[x.decode("ascii")for x in effects])
 need((tuple(x.encode("ascii")for x in result["parameters_ascii"]),tuple(x.encode("ascii")for x in result["results_ascii"]),tuple(x.encode("ascii")for x in result["effects_ascii"]))==signature,"lossless complete ABI representation")
 return result
def check_groups(groups,I):
 need(set(groups)==set(GROUPS),"all three source/client groups")
 for group,count in zip(GROUPS,(82,14,14)):
  need(len(groups[group])==count and set(groups[group])==set(I[group]),"complete logical membership "+group)
  for logical,b in groups[group].items():need(type(b)is bytes and pin(b)==ident(I[group][logical]),"complete parent bytes "+group+"/"+logical)
def describe_groups(groups):
 return{g:{n:pin(b)for n,b in rows.items()}for g,rows in groups.items()}
def restore(M,T,S,C,after,proof):
 T.verify(S);result={g:dict(v)for g,v in after.items()}
 need(describe_groups(result)==proof["after_files"],"complete composition postimage")
 for owner,row in proof["owner_envelope_edits"].items():
  raw=result["source82"][owner]
  declaration=row["added_imports_utf8"].encode();at=row["imports_offset"]
  if declaration:
   need(raw[at:at+len(declaration)]==declaration and raw.count(declaration)==1,"whole exact inserted external declarations")
   raw=raw[:at]+raw[at+len(declaration):]
  if row["exports_before_utf8"]!=row["exports_after_utf8"]:
   raw=once(raw,row["exports_after_utf8"].encode(),row["exports_before_utf8"].encode())
  result["source82"][owner]=raw
 owners={row["owner"]for row in S["functions"]+S["new_functions"]}
 names=[row["name"]for row in S["functions"]]
 result["source82"][RP]=T.transform_container(result["source82"][RP],S,names,add_helper=True,reverse=True)
 for owner in owners:
  path=proof["owner_paths"][owner]
  selected=[row["name"]for row in S["functions"]if row["owner"]==owner]
  adds=any(row["owner"]==owner for row in S["new_functions"])
  result["source82"][path]=T.transform_container(result["source82"][path],S,selected,add_helper=adds,reverse=True)
 need(pin(result["source82"][MP])==proof["manifest_after"],"whole candidate manifest")
 result["source82"][MP]=proof["manifest_before_utf8"].encode()
 for row in C["clients"]:
  group=row["role"];name=row["logical_path"];raw=result[group][name]
  need(pin(raw)==ident(row["after"]),"complete client postimage")
  for edit in reversed(row["exact_edits"]):raw=once(raw,edit["after"].encode(),edit["before"].encode())
  need(raw==row["whole_before"].encode()and pin(raw)==ident(row["before"]),"complete client inverse")
  result[group][name]=raw
 need(describe_groups(result)==proof["before_files"],"whole110 exact inverse endpoints")
 return result
def compose(M,T,S,C,before,I,parent_units,parent_summary):
 """Inputs are all110 fully read bytes plus the unmodified builder parent gate."""
 T.verify(S);check_groups(before,I)
 need({k:I[k]for k in COUNTS}==COUNTS and I["limits"]==M.LIMITS and len(M.LIMITS)==14,"fixed ef9b/64/original14")
 need(len(parent_units)==64 and parent_summary["source_sha256"]==pin(before["source82"][RP])["sha256"],"full original unit gate binding")
 P=M.parse_source(before["source82"][RP])
 need({k:P[k]for k in DELTA}=={k:COUNTS[k]for k in DELTA},"complete fixed aggregate counts")
 original_manifest=parse(before["source82"][MP]);need(enc(original_manifest)==before["source82"][MP],"original canonical manifest")
 need("expected_native_sha256"not in original_manifest and all("expected_object_sha256"not in x for x in original_manifest["units"]),"source-only manifest without borrowed object/image pins")
 units={e["name"]:(e,b,u)for e,b,u in parent_units}
 need(len(units)==64 and [e["name"]for e,_,_ in parent_units]==[e["name"]for e in original_manifest["units"]],"original64 ordered units")
 owner_paths={name:PREFIX+e["path"]for name,(e,_,_)in units.items()}
 for name,(e,b,u)in units.items():need(before["source82"][owner_paths[name]]==b,"full parent unit "+name)
 names=[row["name"]for row in S["functions"]];fresh=[row["name"]for row in S["new_functions"]]
 need(len(names)==7 and len(fresh)==1 and not(set(names)&set(fresh))and set(names)<=set(P["definitions"])and not(set(fresh)&set(P["definitions"])),"exact seven old and one new function")
 owners={row["owner"]for row in S["functions"]+S["new_functions"]}
 need(len(owners)==6 and owners<=set(units)and not(owners&set(M.SUPPORT)),"six existing core owners")
 for row in S["functions"]:
  name=row["name"];need(P["definitions"][name]==row["whole_before"].encode()==units[row["owner"]][2]["definitions"][name],"whole aggregate/unit preimage "+name)
 after={g:dict(v)for g,v in before.items()}
 after["source82"][RP]=T.transform_container(before["source82"][RP],S,names,add_helper=True)
 for owner in owners:
  path=owner_paths[owner];selected=[row["name"]for row in S["functions"]if row["owner"]==owner]
  adds=any(row["owner"]==owner for row in S["new_functions"])
  after["source82"][path]=T.transform_container(before["source82"][path],S,selected,add_helper=adds)
 final=M.parse_source(after["source82"][RP])
 need(set(final["definitions"])==set(P["definitions"])|set(fresh),"no original function removed or renamed")
 need({k:final[k]for k in DELTA}=={k:COUNTS[k]+DELTA[k]for k in DELTA},"exact fixed source delta")
 for name,body in P["definitions"].items():
  need(final["signatures"][name]==P["signatures"][name],"all original aggregate ABI/effects")
  if name not in names:need(final["definitions"][name]==body,"all other complete function bodies unchanged")
 providers={};provider_signatures={};provider_bodies={}
 for owner,(e,b,u)in units.items():
  for name in u["exports"]:
   need(name not in providers,"one original exported provider")
   providers[name]=owner;provider_signatures[name]=u["signatures"][name];provider_bodies[name]=u["definitions"][name]
 for row in S["new_functions"]:
  need(row["name"]not in providers,"one new provider")
  providers[row["name"]]=row["owner"];provider_signatures[row["name"]]=final["signatures"][row["name"]];provider_bodies[row["name"]]=final["definitions"][row["name"]]
 envelope={};projected_units={};new_dependencies={n:set(v)for n,v in parent_summary["module_dependencies"].items()}
 for owner in sorted(owners):
  path=owner_paths[owner];raw=after["source82"][path];old=units[owner][2]
  additions=[r["name"]for r in S["new_functions"]if r["owner"]==owner]
  old_exports=("exports("+",".join(old["exports"])+")\n").encode()
  new_exports=("exports("+",".join(old["exports"]+additions)+")\n").encode()
  if additions:raw=once(raw,old_exports,new_exports)
  else:need(raw.count(old_exports)==1,"unchanged export header")
  calls={x.decode("ascii")for x in M.CALL.findall(raw)}
  available=set(old["signatures"])|set(additions);missing=sorted(calls-available)
  declarations=[]
  for name in missing:
   need(name in providers and providers[name]!=owner,"declared existing/new external provider "+name)
   body=final["definitions"].get(name,provider_bodies[name]);head=M.HEADER.match(body)
   need(head is not None and head[1].decode("ascii")==name and head[5].startswith(b"entry("),"full original exported callee header")
   declaration=head[0][:-len(head[5])-1]+b"external()\n";hm=M.HEADER.fullmatch(declaration)
   need(hm is not None and hm[5]==b"external()"and M.signature(hm)==provider_signatures[name],"complete imported parameter/result/effect ABI")
   declarations.append(declaration);new_dependencies[owner].add(providers[name])
  added=b"".join(declarations);at=raw.index(b")\n",raw.index(b"exports("))+2
  if added:
   need(added not in raw,"new complete import batch absent");raw=raw[:at]+added+raw[at:]
  parsed=M.parse_source(raw,unit=True)
  need(set(parsed["definitions"])==set(old["definitions"])|set(additions),"complete owner definition population")
  need(parsed["exports"]==old["exports"]+additions,"original export order plus exact one helper")
  need(set(parsed["imports"])==set(old["imports"])|set(missing),"only explicitly required imports added")
  need(set(parsed["signatures"])==set(old["signatures"])|set(missing)|set(additions),"complete owner signature population")
  for name,sig in old["signatures"].items():need(parsed["signatures"][name]==sig,"all original unit ABI/effects")
  for name,sig in parsed["imports"].items():need(sig==provider_signatures[name],"every complete imported ABI")
  for name,body in parsed["definitions"].items():need(body==final["definitions"][name],"whole changed owner/aggregate equality")
  after["source82"][path]=raw;projected_units[owner]=parsed
  envelope[path]=dict(owner=owner,exports_before_utf8=old_exports.decode(),exports_after_utf8=new_exports.decode(),imports_offset=at,added_imports_utf8=added.decode(),added_import_names=missing,added_provider_rows=[dict(name=n,owner=providers[n],abi=abi(provider_signatures[n]))for n in missing],whole_before=pin(before["source82"][path]),whole_after=pin(raw),signatures_before=len(old["signatures"]),signatures_after=len(parsed["signatures"]))
 unresolved=set(new_dependencies);resolved=set();layers=[]
 while unresolved:
  ready=sorted(n for n in unresolved if new_dependencies[n]<=resolved)
  need(ready,"complete64 dependency graph remains acyclic")
  layers.append(ready);resolved.update(ready);unresolved.difference_update(ready)
 external=0;old_external=0;unit_rows=[]
 for owner,(e,b,u)in units.items():
  now=projected_units.get(owner,u);raw=after["source82"][owner_paths[owner]]
  old_external+=sum(x.decode("ascii")in u["imports"]for x in M.CALL.findall(b))
  external+=sum(x.decode("ascii")in now["imports"]for x in M.CALL.findall(raw))
  if owner not in owners:need(raw==b,"every other complete owner unchanged")
  unit_rows.append(dict(name=owner,before=pin(b),after=pin(raw),signatures_before=len(u["signatures"]),signatures_after=len(now["signatures"]),blocks=now["blocks"],instructions=now["instructions"],imports_before=sorted(u["imports"]),imports_after=sorted(now["imports"]),exports_before=u["exports"],exports_after=now["exports"],all_original_signatures_unchanged=True))
 need(old_external==I["external_calls"],"actual original cross-unit call definition")
 need(C["parent_source_index"]==S["parent_source_index"]and len(C["clients"])==2,"explicit same parent client component")
 changed_clients=[]
 for row in C["clients"]:
  g=row["role"];logical=row["logical_path"];need(g in GROUPS[1:]and logical=="heptatorch/_tensor.py","only original two client modules")
  raw=before[g][logical];need(raw==row["whole_before"].encode()and pin(raw)==ident(row["before"]),"whole current client module")
  for edit in row["exact_edits"]:raw=once(raw,edit["before"].encode(),edit["after"].encode())
  need(raw==row["whole_after"].encode()and pin(raw)==ident(row["after"]),"whole final client module")
  after[g][logical]=raw;changed_clients.append(g+"/"+logical)
 need(len(set(changed_clients))==2,"one change in each client role")
 for g in GROUPS[1:]:
  for n,b in before[g].items():
   if n!="heptatorch/_tensor.py":need(after[g][n]==b,"other26 clients byte identical")
 manifest=copy.deepcopy(original_manifest);manifest["name"]="current96_fp8_lowrank_source_f32_r47_v1"
 manifest["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:final[k]for k in DELTA})
 for e in manifest["units"]:
  if e["name"]in owners:e["sha256"]=pin(after["source82"][owner_paths[e["name"]]])["sha256"]
 after["source82"][MP]=enc(manifest)
 restored=copy.deepcopy(manifest);restored["name"]=original_manifest["name"];restored["runtime"]=copy.deepcopy(original_manifest["runtime"])
 for a,b in zip(restored["units"],original_manifest["units"]):
  need({k:v for k,v in a.items()if k!="sha256"}=={k:v for k,v in b.items()if k!="sha256"},"only owner digest differs in original64 manifest")
  a["sha256"]=b["sha256"]
 need(enc(restored)==before["source82"][MP],"whole manifest inverse")
 proof=dict(schema="r47.fp8-lowrank-f32.complete-source-composition.v1",parent_index_descriptor=S["parent_source_index"],before_files=describe_groups(before),after_files=describe_groups(after),changed_functions=names,new_functions=fresh,unchanged_original_functions=len(P["definitions"])-len(names),owner_paths=owner_paths,owner_envelope_edits=envelope,manifest_before_utf8=before["source82"][MP].decode(),manifest_before=pin(before["source82"][MP]),manifest_after=pin(after["source82"][MP]),original14_limits=dict(M.LIMITS),unit_order=[e["name"]for e,_,_ in parent_units],units=unit_rows,dependencies_before=parent_summary["module_dependencies"],dependencies_after={k:sorted(v)for k,v in new_dependencies.items()},dependency_layers=layers,counts_before=dict(COUNTS),counts_after=dict(functions=final["functions"],blocks=final["blocks"],instructions=final["instructions"],external_calls=external,unit_count=64),changed_clients=changed_clients,other26_clients_unchanged=True,source_gate_executed=False,native_executed=False)
 need(restore(M,T,S,C,after,proof)==before,"full110 executable inverse")
 need({n for n in before["source82"]if before["source82"][n]!=after["source82"][n]}=={RP,MP,*[owner_paths[n]for n in owners]},"exact eight changed source files")
 return after,proof
