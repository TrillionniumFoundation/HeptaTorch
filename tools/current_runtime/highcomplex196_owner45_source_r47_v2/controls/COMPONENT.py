"""Apply the fixed45 complete HIA bodies and two rank-N client guards to ef9b.
This pure component has no filesystem writes, process launch, or qualification.
"""
import ast,copy,hashlib,json,re
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
PREFIX="tools/current_runtime/source"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
PARENT={"bytes":38888,"sha256":"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243"}
SPEC={"bytes":1241749,"sha256":"fd39e39096f6ebd3145678fa1fc51223061e103f134841304f68ed34f62832e9"}
RUNTIME={"bytes":15672525,"sha256":"0a443694174c789a575462f856725e81815b27f967b1038935282f273657b844"}
SPEC38={"bytes":1170396,"sha256":"71818e9d2fdb0ea6c07e2c12d02ceebc318de2256fe4183eb016fb8d81f1d06d"}
SEMANTIC={"bytes":15672410,"sha256":"166f3a6b17036354e312c952e8f8233d79862d1fef270057411482e4b92d23d7"}
PROJECTED=("r45_leaf_view_getw","f64selection_state_word_v1","f64selection_low_state_word_r43_v1","so_slot_lookup","so_storage_live","private_hold","so_audit_records")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def plain(v):
 if type(v)is dict:return {k:plain(x)for k,x in v.items()}
 if type(v)in(tuple,list):return [plain(x)for x in v]
 if type(v)is set:return sorted(plain(x)for x in v)
 if type(v)is bytes:return v.decode()
 return v
def once(raw,before,after):
 need(type(raw)is bytes and before and after and raw.count(before)==1,"one nonempty complete body")
 changed=raw.replace(before,after,1)
 need(changed.count(after)==1 and changed.replace(after,before,1)==raw,"complete unique body inverse")
 return changed
def validate_rows(S):
 rows={}
 for name,row in S["functions"].items():
  a=row["before"]["text"];b=row["after"]["text"]
  need(a and b and pin(a.encode())==ident(row["before"])and pin(b.encode())==ident(row["after"]),"whole fixed function endpoints "+name)
  text=a;steps=[]
  for e in row["exact_edits"]:
   need(e["before"]and text.count(e["before"])==1,"unique sequential exact edit")
   offset=text.index(e["before"]);steps.append(dict(offset=offset,before=e["before"],after=e["after"]))
   text=text[:offset]+e["after"]+text[offset+len(e["before"]):]
  need(text==b,"whole exact forward "+name)
  for e in reversed(steps):
   at=e["offset"];need(text[at:at+len(e["after"])]==e["after"],"inverse at original sequential offset")
   text=text[:at]+e["before"]+text[at+len(e["after"]):]
  need(text==a,"whole exact inverse "+name)
  rows[name]=dict(before=ident(row["before"]),after=ident(row["after"]),whole_forward_inverse=True,sequential_edits=steps)
 return rows
def assemble(before,index_raw,spec_raw,spec38_raw,M,source_root):
 need(pin(index_raw)==PARENT and pin(spec_raw)==SPEC,"complete frozen parent and45 specification")
 I=json.loads(index_raw);S=json.loads(spec_raw)
 need(pin(spec38_raw)==SPEC38,"complete fixed original38 specification");S38=json.loads(spec38_raw)
 need(set(S38["functions"])==set(S["functions"])-set(PROJECTED)and len(S38["functions"])==38,"exact original38 plus seven explicitly equivalent functions")
 need(all(S["functions"][n]==r for n,r in S38["functions"].items()),"all original38 complete metadata and before/after bodies unchanged")
 need(S["parent_source_index"]["raw"].encode()==index_raw and S["parent_runtime"]==ident(I["source82"][RP]),"whole explicit ef9b ancestry")
 need(len(S["functions"])==45 and S["new_functions"]=={}and set(S["clients"])=={"client14/heptatorch/_rankn.py","canonical_client14/heptatorch/_rankn.py"},"fixed45/zero/two population")
 for g,_,count in GROUPS:
  need(set(before[g])==set(I[g])and len(before[g])==count,"all110 input members")
  for n,b in before[g].items():need(pin(b)==ident(I[g][n]),"every parent file byte identity")
 need(M.LIMITS==I["limits"]and len(M.LIMITS)==14,"original14 limits")
 manifest=json.loads(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"complete original canonical manifest")
 def from_map(files):
  def bind(path,digest=None):
   name=PREFIX+"/"+path.relative_to(source_root).as_posix();b=files[name]
   if digest is not None:need(pin(b)["sha256"]==digest,"whole logical source pin")
   return b
  return bind
 runtime,units,parent_summary=M.check_sources(manifest,source_root,from_map(before["source82"]))
 need(runtime==before["source82"][RP]and len(units)==64,"complete parent64")
 oldp=M.parse_source(runtime)
 need({k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}==dict(functions=4459,blocks=44324,instructions=211201,external_calls=25193,unit_count=64),"fixed ef9b counts")
 relations=validate_rows(S);owners={};by_path={};providers={}
 for e,raw,u in units:
  path=PREFIX+"/"+e["path"];by_path[path]=(e,raw,u)
  for n in u["exports"]:
   need(n not in providers,"unique existing exported provider");providers[n]=(path,u["definitions"][n],u["signatures"][n])
  if e["name"]not in M.SUPPORT:
   for n,body in u["definitions"].items():
    need(n not in owners and oldp["definitions"][n]==body,"one complete original core owner");owners[n]=path
 need(set(owners)==set(oldp["definitions"]),"complete aggregate/core ownership")
 for n,row in S["functions"].items():
  a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(oldp["definitions"][n]==a and by_path[owners[n]][2]["definitions"][n]==a,"same fixed aggregate and owner preimage")
  ha=M.HEADER.match(a);hb=M.HEADER.match(b)
  need(ha is not None and hb is not None and ha[1].decode()==hb[1].decode()==n and M.signature(ha)==M.signature(hb)==oldp["signatures"][n],"all complete function ABIs unchanged")
 def body_order(names,reverse=False,initial=None):
  current=dict(before["source82"]if initial is None else initial)
  for n in names:
   row=S["functions"][n];a=row["after"if reverse else"before"]["text"].encode();b=row["before"if reverse else"after"]["text"].encode()
   for path in(RP,owners[n]):current[path]=once(current[path],a,b)
  return current
 names=list(S["functions"]);body_after=body_order(names);opposite=body_order(list(reversed(names)))
 need(body_after==opposite,"both complete forward orders")
 need(body_order(list(reversed(names)),True,body_after)==before["source82"]and body_order(names,True,opposite)==before["source82"],"both complete reverse orders")
 need(pin(body_after[RP])==RUNTIME,"same whole45 runtime as actual196 model")
 after={g:dict(v)for g,v in before.items()};after["source82"]=body_after
 added_imports={};unit_proof=[];total_external=0
 for path,(e,raw,u)in by_path.items():
  changed=after["source82"][path]
  missing=sorted({n.decode()for n in M.CALL.findall(changed)}-set(u["signatures"]))
  imports=[]
  for n in missing:
   need(n in providers and providers[n][0]!=path,"existing distinct native provider for every new call")
   provider,defined,sig=providers[n];h=M.HEADER.match(defined);need(h is not None,"whole provider signature")
   line=re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)\n$",b"external()\n",h[0])
   check=M.HEADER.fullmatch(line);need(check is not None and check[5]==b"external()"and M.signature(check)==sig,"exact existing provider ABI declaration")
   need(line not in changed,"no duplicated external declaration");imports.append(dict(name=n,provider=provider,whole_utf8=line.decode(),signature=plain(sig)))
  if imports:
   definitions=[m for m in M.HEADER.finditer(changed)if m[5]!=b"external()"];need(definitions,"complete unit definition boundary")
   offset=definitions[0].start();span=b"".join(r["whole_utf8"].encode()for r in imports)
   original=changed;changed=changed[:offset]+span+changed[offset:];need(changed[offset:offset+len(span)]==span and changed[:offset]+changed[offset+len(span):]==original,"whole import-span inverse")
   after["source82"][path]=changed;added_imports[path]=dict(offset=offset,whole_utf8=span.decode(),imports=imports)
  final=M.parse_source(changed,unit=True)
  need(final["exports"]==u["exports"]and set(final["definitions"])==set(u["definitions"]),"unit function membership and exports unchanged")
  need(final["imports"]==dict(u["imports"],**{r["name"]:providers[r["name"]][2]for r in imports}),"only required exact new imports")
  need(all(final["signatures"][n]==sig for n,sig in u["signatures"].items()),"all existing unit ABI declarations unchanged")
  for n,body in u["definitions"].items():
   expected=S["functions"][n]["after"]["text"].encode()if e["name"]not in M.SUPPORT and n in S["functions"]else body
   need(final["definitions"][n]==expected,"every unit definition has its exact approved endpoint")
  if e["name"]in M.SUPPORT:need(changed==raw and final==u and not imports,"both complete pinned support namespaces unchanged")
  if changed!=raw:need("expected_object_sha256"not in e,"no old object qualification on changed unit")
  total_external+=sum(n.decode()in final["imports"]for n in M.CALL.findall(changed))
  unit_proof.append(dict(name=e["name"],path=path,before=pin(raw),after=pin(changed),changed_functions=[n for n in names if owners[n]==path],added_imports=imports,functions=final["functions"],signatures=len(final["signatures"]),blocks=final["blocks"],instructions=final["instructions"],source_bytes=len(changed),all_original_ABI_preserved=True))
 newp=M.parse_source(after["source82"][RP])
 need(newp["signatures"]==oldp["signatures"]and set(newp["definitions"])==set(oldp["definitions"]),"whole aggregate membership and ABI")
 for n,body in oldp["definitions"].items():
  need(newp["definitions"][n]==(S["functions"][n]["after"]["text"].encode()if n in S["functions"]else body),"all4459 complete aggregate endpoints")
 need({k:newp[k]for k in("functions","blocks","instructions")}==dict(functions=4459,blocks=44337,instructions=211477),"exact45 full source counts")
 updated=copy.deepcopy(manifest);need("expected_native_sha256"not in updated,"no old native image qualification")
 updated["name"]="current96_highcomplex196_owner45_r47_v1"
 updated["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
 for e in updated["units"]:e["sha256"]=pin(after["source82"][PREFIX+"/"+e["path"]])["sha256"]
 after["source82"][MP]=enc(updated)
 final_runtime,final_units,summary=M.check_sources(updated,source_root,from_map(after["source82"]))
 need(final_runtime==after["source82"][RP]and len(final_units)==64,"complete candidate64 original builder/DAG")
 client_rows=[]
 for full,row in S["clients"].items():
  g,n=full.split("/",1);a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(before[g][n]==a and pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"both complete rank-N client endpoints")
  current=a
  for edit in row["exact_edits"]:current=once(current,edit["before"].encode(),edit["after"].encode())
  need(current==b,"complete constructor guard forward");ast.parse(b,full);compile(b,full,"exec");after[g][n]=b
  for edit in reversed(row["exact_edits"]):current=once(current,edit["after"].encode(),edit["before"].encode())
  need(current==a,"complete constructor guard inverse")
  client_rows.append(dict(path=full,before=pin(a),after=pin(b),whole_inverse=True))
 for g,_,_ in GROUPS:
  if g!="source82":
   for n,b in after[g].items():
    if g+"/"+n not in S["clients"]:need(b==before[g][n],"all other26 complete clients unchanged")
 semantic=after["source82"][RP];projection=[]
 for n in PROJECTED:
  row=S["functions"][n];a=row["before"]["text"].encode();b=row["after"]["text"].encode();semantic=once(semantic,b,a)
  projection.append(dict(name=n,before=dict(pin(a),whole_utf8=a.decode()),after=dict(pin(b),whole_utf8=b.decode())))
 need(pin(semantic)==SEMANTIC,"complete original38 functional endpoint")
 replay=semantic
 for r in reversed(projection):replay=once(replay,r["before"]["whole_utf8"].encode(),r["after"]["whole_utf8"].encode())
 need(replay==after["source82"][RP],"whole seven-body inverse reconstructs actual45 endpoint")
 counts={k:newp[k]for k in("functions","blocks","instructions")};counts.update(external_calls=total_external,unit_count=64)
 proof=dict(schema="r47.highcomplex196.owner45.complete-component-relation.v1",parent_index=PARENT,specification=SPEC,whole_function_relations=relations,owners={n:owners[n]for n in names},both45_function_orders_equal=True,both_whole_inverses_equal_parent=True,added_imports=added_imports,unit_rows=unit_proof,clients=client_rows,other4414_aggregate_functions_unchanged=True,all26_other_clients_unchanged=True,pinned_support_units_unchanged=True,parent_summary=parent_summary,summary=summary,physical_runtime=RUNTIME,semantic_runtime=SEMANTIC,whole_seven_body_projection=projection,original38_specification=SPEC38,all_original38_complete_rows_unchanged=True,full45_qualification_not_inherited=True)
 return dict(M=M,I=I,S=S,S38=S38,parent=before,after=after,old_parsed=oldp,physical_parsed=newp,units=final_units,counts=counts,manifest=updated,parent_manifest=manifest,summary=summary,composition=proof,added_imports=added_imports,owners=owners,semantic=semantic,semantic_parsed=M.parse_source(semantic),projected_names=set(PROJECTED),changed_names=set(names))
def full_inverse(context,index):
 S=context["S"];after=context["after"];restored={g:dict(v)for g,v in after.items()}
 for path,row in context["added_imports"].items():
  b=restored["source82"][path];a=row["offset"];span=row["whole_utf8"].encode()
  need(b[a:a+len(span)]==span,"exact import inverse location");restored["source82"][path]=b[:a]+b[a+len(span):]
 for n,row in reversed(list(S["functions"].items())):
  for path in(RP,context["owners"][n]):restored["source82"][path]=once(restored["source82"][path],row["after"]["text"].encode(),row["before"]["text"].encode())
 restored["source82"][MP]=enc(context["parent_manifest"])
 for full,row in S["clients"].items():
  g,n=full.split("/",1);need(restored[g][n]==row["after"]["text"].encode(),"whole client inverse endpoint");restored[g][n]=row["before"]["text"].encode()
 need(restored==context["parent"],"complete110 literal inverse to frozen ef9b")
 groups={}
 for g,_,_ in GROUPS:
  groups[g]={n:dict(before=pin(context["parent"][g][n]),after=pin(b),before_utf8=context["parent"][g][n].decode(),after_utf8=b.decode())for n,b in after[g].items()}
 return dict(schema="r47.highcomplex196.owner45.complete110-inverse.v1",before_index=context["I"],after_index=index,groups=groups,all110_whole_inverse=True,component=context["composition"])
