"""Shared current110 construction, semantic inverse and complete original64 physical verification.
SOURCE executes the same phase functions inside its original180s/2GiB process tree.
The independent wrapper repeats complete construction and physical checks without models.
"""
import ast,copy,hashlib,json,sys,types,zlib
from pathlib import Path
K=json.loads("{\"source_index\":{\"bytes\":41148,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-original65-actual-v1/DIAGNOSTIC_SOURCE_INDEX.json\",\"sha256\":\"38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17\"},\"original_index\":{\"bytes\":41471,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/page-cursor-110-prepared-v1/STATIC_SOURCE_INDEX.json\",\"sha256\":\"5a34f7f0163e344186ab4c9ffc1f2ded0c8ca301ffea6ebe8749ea98c0fe2bba\"},\"counts\":{\"functions\":4461,\"blocks\":44272,\"instructions\":211637,\"external_calls\":26487,\"unit_count\":64},\"runtime\":\"tools/current_runtime/source/runtime.hepta\",\"builder\":\"tools/current_runtime/build.py\",\"manifest\":\"tools/current_runtime/source/manifest.json\",\"query\":\"native_f32_graph_external_owner_r46_v1\",\"owner\":\"tools/current_runtime/source/units/scan3920v1_27.hepta\",\"compose\":{\"bytes\":26089,\"sha256\":\"89dc4b6e16c0e7d2357304203265211cddd6ef161782985009e0e7fe26235182\"},\"base_index\":{\"bytes\":38888,\"sha256\":\"ef9b0c8cc9a6d20bef33ce8efd7723c95d0ce69bede922f3af3e8562e31b4243\"},\"physical_parent_index\":{\"bytes\":43784,\"sha256\":\"ba7628698a3aa3e64363cf824a6213aece5bfb2e3333224507f8a26c6a956ff4\"},\"query_program\":{\"bytes\":19167,\"sha256\":\"d86b56eb40830407a451f31c85da2c6b6f936ea24907b29f0ec68efc718f5072\"},\"query_inputs\":{\"bytes\":25014,\"sha256\":\"354f7bc75043849d5e28565879e8b1ffe6d0807883ec8ce2b1449cdacfaf78f6\"},\"root_program\":{\"bytes\":25905,\"sha256\":\"7cdf94fdf019cb06039f8bec2f7dc089218bb9b6f9786cec85de4f8d66b09748\"},\"root_inputs\":{\"bytes\":2808,\"sha256\":\"d96e6e03d7bcaf0d502f9a4c037ccce1371c5eeb86e9d3089ac6625938a3641d\"},\"builder_pin\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"files\":{\"e09_index\":{\"bytes\":38509,\"sha256\":\"7082130c5ff7d8a5cb8f5945699e14e24a1d474151855b10713bbcdf3bd71f73\"},\"parent2a_index\":{\"bytes\":41555,\"sha256\":\"2a124c73802a32ce90922926358795ef58468190df19a9a2119375935408453b\"},\"source_delta\":{\"bytes\":1578963,\"sha256\":\"2cf391aebe36ba382e3a1846ac80cd4237c624bdfe9ce9dbb6837b2a4481191f\"},\"union_spec\":{\"bytes\":2868798,\"sha256\":\"aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855\"},\"old_owner_spec\":{\"bytes\":574748,\"sha256\":\"18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad\"},\"projection\":{\"bytes\":75067,\"sha256\":\"31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103\"},\"owner_baseline\":{\"bytes\":15614669,\"sha256\":\"b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a\"},\"semantic_reference\":{\"bytes\":15708918,\"sha256\":\"d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c\"},\"query_before\":{\"bytes\":12943,\"sha256\":\"3bcb36e53e4a05f995ad328828f64e7b12bc34e8341e0d66dc1c76e6b05f0aa7\"},\"query_after\":{\"bytes\":13750,\"sha256\":\"ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6\"},\"query_derivation\":{\"bytes\":10803,\"sha256\":\"72855db109c4fff62f16fdc7500f5af6e306d03036ed7e195ad662ef6d37dcbf\"}}}")
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP,BP,MP,OP,TARGET=(K[n]for n in("runtime","builder","manifest","owner","query"))
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def module(name,b,p):
 ast.parse(b);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def once(raw,a,b,label):
 need(a and a!=b and raw.count(a)==1,"one entire substitution: "+label)
 changed=raw.replace(a,b,1)
 need(changed.count(b)==1 and changed.replace(b,a,1)==raw,"complete exact inverse: "+label);return changed
def pack(put,path,value):
 raw=enc(value);data=zlib.compress(raw,1);d=zlib.decompressobj();restored=d.decompress(data,len(raw)+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,"whole compression inverse")
 decoded=pin(raw);del restored,raw,d
 return dict(compressed=put(path,data),decoded=decoded)
def read_pin(read,row,expected=None):
 if expected is not None:need(ident(row)==expected,"fixed complete input identity")
 b=read(row["path"],row);need(pin(b)==ident(row),"whole input bytes");return b
def read_groups(read,index,rows):
 need(set(rows)=={g for g,d,n in GROUPS},"all group roles");groups={}
 for g,d,count in GROUPS:
  need(len(index[g])==count and set(rows[g])==set(index[g]),"entire indexed membership");groups[g]={}
  for n,r in rows[g].items():
   need(ident(r)==ident(index[g][n]),"exact original full member pin");groups[g][n]=read_pin(read,r)
 return groups
def fixed_files(q,read):
 need(set(q["files"])==set(K["files"]),"all fixed complete relation inputs")
 return {n:read_pin(read,q["files"][n],expected)for n,expected in K["files"].items()}
def construct_legacy(q,read):
 c=q["construction"];blobs={n:read_pin(read,r)for n,r in c["component"].items()}
 need(set(blobs)>={"LOCK.json","MANIFEST.json","COMPOSE.py"},"entire original component")
 lock=parse(blobs["LOCK.json"]);manifest=parse(blobs["MANIFEST.json"]);rows=manifest["files"]
 need(pin(blobs["MANIFEST.json"])==ident(lock["manifest"])and set(blobs)==set(rows)|{"LOCK.json","MANIFEST.json"}==set(lock["members"])and len(blobs)==28,"closed original28 component")
 for n,r in rows.items():need(pin(blobs[n])==ident(r),"every original component member")
 need(pin(blobs["COMPOSE.py"])==K["compose"],"whole original composition callable")
 fixed={n[len("controls/"):]:b for n,b in blobs.items()if n.startswith("controls/")}
 C=module("_current_static_original_compose",blobs["COMPOSE.py"],c["component"]["COMPOSE.py"]["path"])
 iraw=read_pin(read,c["base_index"],K["base_index"]);I=parse(iraw)
 need(iraw==fixed["GETW32_EF9B_INDEX.original.json"],"complete original base index")
 groups=read_groups(read,I,c["base_members"])
 praw=read_pin(read,c["physical_parent_index"],K["physical_parent_index"]);P=parse(praw)
 physical_parent=read_groups(read,P,c["physical_parent_members"])
 context=C.assemble(groups,fixed,Path(c["base_root"]))
 need(context["after"]==physical_parent,"all110 original composition outputs equal full actual FP8 parent")
 qraw=read_pin(read,c["query_program"],K["query_program"]);qiraw=read_pin(read,c["query_inputs"],K["query_inputs"]);qi=parse(qiraw)
 need(set(c["query_files"])==set(qi["files"])and len(c["query_files"])==163,"all original163 query inputs")
 query_fixed={}
 for n,row in c["query_files"].items():
  need(ident(row)==ident(qi["files"][n]),"original complete query input pin");query_fixed[n]=read_pin(read,row)
 JI=module("_current_static_original_query",qraw,c["query_program"]["path"])
 joint=JI.prepare(C,context,query_fixed,qiraw,praw)
 rraw=read_pin(read,c["root_program"],K["root_program"]);riraw=read_pin(read,c["root_inputs"],K["root_inputs"]);ri=parse(riraw)
 need(set(c["root_files"])==set(ri["files"])and len(c["root_files"])==12,"all original12 root inputs")
 root_fixed={}
 for n,row in c["root_files"].items():
  need(ident(row)==ident(ri["files"][n]),"original complete root input pin");root_fixed[n]=read_pin(read,row)
 RC=module("_current_static_original_root",rraw,c["root_program"]["path"]);RC.fixed_inputs(root_fixed)
 root_joint=RC.prepare(C,JI,context,joint,root_fixed,fixed)
 need(root_joint["feature"]["M"].LIMITS==context["M"].LIMITS,"same original complete native limits")
 return dict(C=C,JI=JI,RC=RC,context=context,joint=joint,root_joint=root_joint,fixed=fixed,
  query_fixed=query_fixed,root_fixed=root_fixed,physical_parent=physical_parent,
  original_constructor_sources=dict(compose=K["compose"],query=K["query_program"],root=K["root_program"]),
  original_constructor_inputs=dict(base=pin(iraw),physical_parent=pin(praw),query_inputs=pin(qiraw),root_inputs=pin(riraw)))
def load_endpoint(q,read):
 e=q["current_endpoint"]
 need(set(e)=={"source_index","original_index","member_path_map"}and e["source_index"]==K["source_index"]and e["original_index"]==K["original_index"],"distinct canonical38d and original5a endpoint")
 mapraw=read_pin(read,e["member_path_map"]);mapping=parse(mapraw)
 need(mapping["original_source_index"]==e["source_index"]and mapping["original_origin_index"]==e["original_index"],"full explicit canonical index locator map")
 iraw=read_pin(read,mapping["original_index_bytes"],ident(e["source_index"]))
 oraw=read_pin(read,mapping["original_origin_index_bytes"],ident(e["original_index"]))
 I,O=parse(iraw),parse(oraw)
 need(I["original_index"]==e["original_index"]and I["parent_index"]==O["parent_index"]and ident(O["parent_index"])==K["files"]["parent2a_index"],"complete original index ancestry")
 need(all(I[k]==O[k]==value for k,value in K["counts"].items())and I["limits"]==O["limits"]and len(I["limits"])==14,"all current counts and unchanged14 native limits")
 need(mapping["only_locator_changes"]is True and mapping["member_counts"]=={g:n for g,d,n in GROUPS}and len(mapping["members"])==110,"complete110 map domain")
 members={(r["group"],r["name"]):r for r in mapping["members"]}
 need(len(members)==110 and set(members)=={(g,n)for g,d,c in GROUPS for n in I[g]},"exact110 member bijection")
 actual={g:{}for g,d,c in GROUPS};local={g:{}for g,d,c in GROUPS}
 for g,d,count in GROUPS:
  need(I[g]==O[g]and len(I[g])==count,"both complete indices identical physical rows")
  for n,row in I[g].items():
   mr=members[(g,n)];need(mr["original"]==row and ident(mr["desktop"])==ident(row),"complete original/local member identity")
   need(mr["whole_utf8_roundtrip"]is True and mr["original_put_fsync_and_full_readback"]is True,"complete custody semantics")
   actual[g][n]=read_pin(read,mr["desktop"]);local[g][n]=mr["desktop"]
   need(actual[g][n].decode().encode()==actual[g][n],"entire strict UTF8 source member")
 need(sum(len(b)for g in actual.values()for b in g.values())==mapping["total_bytes"]==32921767,"all complete current member bytes")
 return dict(endpoint=e,index=I,origin=O,index_raw=iraw,origin_raw=oraw,map=mapping,map_raw=mapraw,after=actual,actual_local_members=local)
def inverse_page_cursor(current,origin,I,F):
 before,after=F["query_before"],F["query_after"];derivation=parse(F["query_derivation"]);parent=parse(F["parent2a_index"])
 need(ident(derivation["baseline"])==pin(before)and ident(derivation["candidate"])==pin(after)and len(derivation["edits"])==12,"entire two endpoints and all12 original substitutions")
 body=before
 for e in derivation["edits"]:body=once(body,e["before"].encode(),e["after"].encode(),e["label"])
 need(body==after,"all12 whole forward edits")
 for e in reversed(derivation["edits"]):body=once(body,e["after"].encode(),e["before"].encode(),e["label"])
 need(body==before,"all12 whole reverse edits")
 prior={g:dict(values)for g,values in current.items()}
 for n in(RP,OP):prior["source82"][n]=once(current["source82"][n],after,before,"whole runtime or owner Query")
 manifest=current["source82"][MP]
 pairs=[(I["source82"][RP]["sha256"].encode(),parent["source82"][RP]["sha256"].encode()),
  (I["source82"][OP]["sha256"].encode(),parent["source82"][OP]["sha256"].encode()),
  (b'"blocks": 44272',b'"blocks": 44269')]
 for a,b in pairs:manifest=once(manifest,a,b,"full manifest exact substitution")
 prior["source82"][MP]=manifest;forward=manifest
 for a,b in reversed(pairs):forward=once(forward,b,a,"full manifest reverse substitution")
 need(forward==current["source82"][MP],"whole current manifest regenerated")
 changed=[];rows=[]
 for g,d,count in GROUPS:
  need(set(prior[g])==set(parent[g])and len(parent[g])==count,"entire source ancestry membership")
  for n,b in current[g].items():
   old=prior[g][n];need(pin(old)==ident(parent[g][n])and pin(b)==ident(I[g][n]),"all110 complete before and after member pins")
   if old!=b:changed.append((g,n))
   rows.append(dict(group=g,name=n,before=pin(old),after=pin(b),changed=old!=b))
 need(sorted(changed)==sorted(("source82",n)for n in(RP,OP,MP)),"only exact three current page-cursor members")
 need(ident(origin["parent_index"])==pin(F["parent2a_index"])and parent["limits"]==origin["limits"],"whole original source ancestry and fourteen limits")
 return parent,prior,dict(all110=rows,changed=changed,unchanged=107,whole_twelve_step_function_inverse=derivation,whole_manifest_forward_inverse=True)
def function_delta(old,current):
 names=sorted(set(old["definitions"])|set(current["definitions"]))
 changed=sorted(n for n in set(old["definitions"])&set(current["definitions"])if old["definitions"][n]!=current["definitions"][n])
 added=sorted(set(current["definitions"])-set(old["definitions"]));removed=sorted(set(old["definitions"])-set(current["definitions"]))
 return dict(legacy_functions=len(old["definitions"]),current_functions=len(current["definitions"]),added=added,removed=removed,changed=changed,
  unchanged=sum(n in old["definitions"]and n in current["definitions"]and old["definitions"][n]==current["definitions"][n]for n in names),
  rows=[dict(function=n,before=pin(old["definitions"][n])if n in old["definitions"]else None,after=pin(current["definitions"][n])if n in current["definitions"]else None)for n in names])
def prepare_physical_binding(q,read,legacy=None):
 L=construct_legacy(q,read)if legacy is None else legacy
 endpoint=load_endpoint(q,read);F=fixed_files(q,read);I=endpoint["index"];O=endpoint["origin"];current=endpoint["after"]
 need(pin(current["source82"][BP])==K["builder_pin"],"whole original unchanged native parser")
 M=L["context"]["M"];need(M.LIMITS==I["limits"]==O["limits"],"same original fourteen limits")
 old=L["root_joint"]["after"];old_index=parse(F["e09_index"]);delta=parse(F["source_delta"])
 for g,d,count in GROUPS:
  need(set(old[g])==set(old_index[g])==set(current[g])and len(old[g])==count,"all legacy and current110 names")
  for n,b in old[g].items():need(pin(b)==ident(old_index[g][n]),"fresh original complete e09 construction endpoint")
 ap=M.parse_source(old["source82"][RP]);cp=M.parse_source(current["source82"][RP])
 need(ap==L["root_joint"]["parsed"]and pin(old["source82"][RP])==delta["old_runtime"],"entire fresh e09 parse and source identity")
 parent,prior,page_inverse=inverse_page_cursor(current,O,I,F);pp=M.parse_source(prior["source82"][RP])
 need(pin(prior["source82"][RP])==delta["new_runtime"]and ap["functions"]==4460 and pp["functions"]==cp["functions"]==4461,"complete old and two actual current source populations")
 need({k:cp[k]for k in("functions","blocks","instructions")}=={k:K["counts"][k]for k in("functions","blocks","instructions")},"all current complete aggregate counts")
 legacy_names=set(ap["definitions"]);current_names=set(cp["definitions"])
 need(legacy_names<=current_names and cp["signatures"]==pp["signatures"]and all(ap["signatures"][n]==cp["signatures"][n]for n in legacy_names),"all retained complete ABI and effects")
 observed=function_delta(ap,pp)
 need(observed["changed"]==sorted(delta["changed"])and observed["added"]==sorted(delta["added"])and not observed["removed"]and len(delta["changed"])==63 and len(delta["added"])==1,"all original63+1 whole-body relations")
 for n,row in delta["changed"].items():
  a,b=ap["definitions"][n],pp["definitions"][n]
  need(row["before"]["text"].encode()==a and row["after"]["text"].encode()==b and ident(row["before"])==pin(a)and ident(row["after"])==pin(b),"complete changed function endpoints")
  need(row["ABI_unchanged"]is True and sorted(ap["calls"][n])==row["before_calls"]and sorted(pp["calls"][n])==row["after_calls"],"complete changed function calls and ABI")
 for n,row in delta["added"].items():need(row["text"].encode()==pp["definitions"][n]and ident(row)==pin(pp["definitions"][n]),"complete added helper")
 need(len(delta["member_rows"])==110,"entire original complete110 function-delta membership")
 seen=set()
 for r in delta["member_rows"]:
  g,n=r["group"],r["name"];need((g,n)not in seen,"unique original110 delta row");seen.add((g,n))
  need(pin(old[g][n])==ident(r["before"])and pin(prior[g][n])==ident(r["after"])and r["changed"]==(old[g][n]!=prior[g][n]),"entire legacy-to-prior member bytes")
 need(seen=={(g,n)for g,d,c in GROUPS for n in current[g]},"all110 original delta rows")
 for n,row in delta["original47_body_pins"].items():need(pin(cp["definitions"][n])==ident(row),"all original47 current complete bodies")
 need(len(delta["original47_body_pins"])==47,"complete47 declared feature functions")
 current_delta=function_delta(ap,cp)
 need(len(current_delta["changed"])==64 and len(current_delta["added"])==1 and current_delta["unchanged"]==4396 and not current_delta["removed"],"entire current64+1 function union")
 need(set(current_delta["changed"])==set(observed["changed"])|{TARGET}and ap["definitions"][TARGET]==F["query_before"]and cp["definitions"][TARGET]==F["query_after"],"exact one additional complete current Query change")
 binding=dict(schema="r47.page-cursor.current-physical-binding.v1",current_endpoint=endpoint["endpoint"],
  source_index_raw=endpoint["index_raw"],origin_index_raw=endpoint["origin_raw"],member_path_map_raw=endpoint["map_raw"],
  actual_local_members=endpoint["actual_local_members"],legacy_member_pins={g:{n:pin(b)for n,b in old[g].items()}for g,d,c in GROUPS},
  counts=dict(K["counts"]),complete_e09_to_current_function_delta=current_delta)
 C=dict(L["root_joint"]["feature"]);C.update(after=current,physical_parsed=cp,legacy_after=old,legacy_physical_parsed=ap,current_physical_binding=binding)
 return dict(q=q,legacy=L,endpoint=endpoint,fixed=F,parent2a=parent,prior2a=prior,parsed=cp,legacy_parsed=ap,
  physical_context=C,physical_binding=binding,page_inverse=page_inverse,original_source_delta=delta,current_function_delta=current_delta)
def verify_semantic_construction(prepared,put,out):
 F=prepared["fixed"];L=prepared["legacy"];M=L["context"]["M"];current=prepared["endpoint"]["after"];cp=prepared["parsed"]
 projection=parse(F["projection"]);union=parse(F["union_spec"]);old_spec=parse(F["old_owner_spec"])
 need(projection["physical"]==pin(prepared["prior2a"]["source82"][RP])and projection["semantic"]==K["files"]["semantic_reference"],"complete original projection endpoints")
 need(len(projection["functions"])==33 and TARGET in projection["functions"],"complete original33 projection functions")
 semantic=current["source82"][RP];projections=[]
 for n,row in projection["functions"].items():
  old_physical=row["physical"]["text"].encode();target=row["semantic"]["text"].encode();actual=cp["definitions"][n]
  need(pin(old_physical)==ident(row["physical"])and pin(target)==ident(row["semantic"]),"complete projection body pins")
  need(actual==(F["query_after"]if n==TARGET else old_physical),"every actual projection source body")
  semantic=once(semantic,actual,target,"current complete semantic projection "+n)
  projections.append(dict(function=n,current_physical=dict(pin(actual),text=actual.decode()),semantic=row["semantic"],previous_physical=row["physical"]))
 reverse=semantic
 for row in reversed(projections):reverse=once(reverse,row["semantic"]["text"].encode(),row["current_physical"]["text"].encode(),"entire current projection inverse")
 need(reverse==current["source82"][RP]and semantic==F["semantic_reference"],"entire actual25e2 physical runtime to d259 semantic and complete inverse")
 del reverse
 sp=M.parse_source(semantic);base=F["owner_baseline"];bp=M.parse_source(base)
 need(sp["functions"]==4461 and bp["functions"]==4456 and sp["signatures"]==cp["signatures"]and set(sp["definitions"])==set(cp["definitions"]),"all complete current names and ABI preserved")
 ordinary=sorted(set(cp["definitions"])-set(projection["functions"]))
 need(len(ordinary)==4428 and all(sp["definitions"][n]==cp["definitions"][n]and sp["calls"][n]==cp["calls"][n]for n in ordinary),"all4428 ordinary current full bodies and calls unchanged")
 need(len(union["functions"])==70 and len(union["new_helpers"])==5 and union["parent_runtime"]==pin(base),"entire current70+5 relation to original4456 baseline")
 need(len(old_spec["functions"])==19 and len(old_spec["new_helpers"])==4 and old_spec["parent_runtime"]==pin(base),"complete original19+4 relation and same baseline")
 produced=dict(bp["definitions"]);retained=[]
 for n,row in union["functions"].items():
  a,b=row["before"]["text"].encode(),row["after"]["text"].encode()
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"])and produced[n]==a and sp["definitions"][n]==b,"whole union row endpoints")
  body=a
  for e in row["exact_edits"]:body=once(body,e["before"].encode(),e["after"].encode(),"complete union function edit")
  need(body==b,"whole union row forward")
  for e in reversed(row["exact_edits"]):body=once(body,e["after"].encode(),e["before"].encode(),"complete union function reverse")
  need(body==a,"whole union row inverse");produced[n]=b
  if n in old_spec["functions"]:
   prior=old_spec["functions"][n]
   need(row["before"]==prior["before"]and row["exact_edits"][:len(prior["exact_edits"])]==prior["exact_edits"],"every complete original19 edit prefix")
   retained.append(n)
 for n,row in union["new_helpers"].items():
  b=row["text"].encode();need(n not in produced and pin(b)==ident(row)and sp["definitions"][n]==b,"complete current helper body");produced[n]=b
 need(produced==sp["definitions"]and len(retained)==19 and set(old_spec["new_helpers"])<=set(union["new_helpers"]),"all current definitions reconstructed and all old helper identities retained")
 inverse=semantic
 for n,row in union["functions"].items():inverse=once(inverse,row["after"]["text"].encode(),row["before"]["text"].encode(),"entire source union function inverse")
 removed=[]
 for n in sorted(union["new_helpers"],key=lambda n:semantic.index(union["new_helpers"][n]["text"].encode())):
  body=union["new_helpers"][n]["text"].encode();need(inverse.count(body)==1,"one entire helper removal")
  at=inverse.index(body);inverse=inverse[:at]+inverse[at+len(body):];removed.append(dict(function=n,offset_after_prior_removals=at,whole_utf8=body.decode(),**pin(body)))
 need(inverse==base,"entire original4456 baseline bytes restored")
 forward=inverse
 for row in reversed(removed):
  at=row["offset_after_prior_removals"];body=row["whole_utf8"].encode();need(0<=at<=len(forward),"original helper insertion offset")
  forward=forward[:at]+body+forward[at:]
 for n,row in union["functions"].items():forward=once(forward,row["before"]["text"].encode(),row["after"]["text"].encode(),"entire source union forward")
 need(forward==semantic,"entire current source rebuilt at original helper positions")
 del inverse,forward
 clients=[];old=L["root_joint"]["after"]
 for g in("client14","canonical_client14"):
  for n,b in current[g].items():
   if old[g][n]!=b:clients.append(dict(group=g,name=n,before=dict(pin(old[g][n]),whole_utf8=old[g][n].decode()),after=dict(pin(b),whole_utf8=b.decode())))
 need(sorted((r["group"],r["name"])for r in clients)==sorted((g,n)for g in("client14","canonical_client14")for n in("heptatorch/_rankn.py","heptatorch/_tensor.py")),"exact four complete current client source differences")
 value=dict(schema="r47.page-cursor.complete-current-static-semantic-construction.v1",status="PASS_COMPLETE_CURRENT_SOURCE_CONSTRUCTION_ONLY",
  current_endpoint=prepared["endpoint"]["endpoint"],physical_runtime=pin(current["source82"][RP]),semantic_runtime=pin(semantic),owner_baseline=pin(base),
  full_raw_indexes=dict(
   legacy_e09_index=index_envelope(prepared["q"]["files"]["e09_index"],prepared["q"]["files"]["e09_index"],F["e09_index"]),
   canonical_source_index=index_envelope(prepared["endpoint"]["endpoint"]["source_index"],prepared["endpoint"]["map"]["original_index_bytes"],prepared["endpoint"]["index_raw"]),
   original_source_index=index_envelope(prepared["endpoint"]["endpoint"]["original_index"],prepared["endpoint"]["map"]["original_origin_index_bytes"],prepared["endpoint"]["origin_raw"])),
  current_function_count=4461,original_baseline_count=4456,owner_function_rows=70,owner_helper_rows=5,
  complete_e09_to_current_function_delta=prepared["current_function_delta"],complete_e09_to_prior_whole_functions=prepared["original_source_delta"],
  complete_current_page_cursor_inverse=prepared["page_inverse"],complete33_current_projections=projections,complete70_plus5_union=union,
  full_helper_removal_and_insertion_positions=removed,all19_original_edit_prefixes=sorted(retained),
  complete_four_client_source_relations=clients,all24_other_current_client_files_equal_legacy=True,
  all4428_ordinary_current_bodies_and_calls_equal_physical=True,all_current_ABI_preserved=True,whole_physical_semantic_inverse=True,
  whole_owner_baseline_semantic_inverse=True,original_source_indices_unmodified=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 proof=pack(put,Path(out)/"COMPLETE_CURRENT_STATIC_CONSTRUCTION.json.zlib",value)
 return dict(semantic=semantic,parsed=sp,baseline=base,baseline_parsed=bp,union=union,proof=proof,record=value)
def run_physical_gate(prepared,read,base):
 q=prepared["q"];row=q["physical_gate"]
 raw=read_pin(read,row,dict(bytes=15880,sha256="a725f2adf49b9b41411e73e417838132996f0fab64219985bd06269bb9bc8a13"))
 PG=module("_current_complete_physical_gate",raw,row["path"]);C=prepared["physical_context"]
 memo_row=q["parser_memo"];memo_raw=read_pin(read,memo_row)
 Memo=module("_current_physical_pure_parser_reuse",memo_raw,memo_row["path"])
 M=prepared["legacy"]["context"]["M"]
 with Memo.scope(M,prepared["endpoint"]["after"]["source82"][BP])as memo:
  shape=PG.physical_gate(C,prepared["legacy"]["fixed"],Path(base))
 C["pure_parser_reuse"]=memo.report()
 need(shape["counts"]==K["counts"]and shape["all64_original14"]is True and shape["original_limits"]==prepared["endpoint"]["index"]["limits"],"all complete current64 and original14 gates")
 need(C["ssa"]["aggregate_functions"]==4461 and C["ssa"]["unit_function_instances"]==4489 and C["declarations"]["unit_function_instances"]==4489 and C["cfg"]["unit_function_instances"]==4489,"complete original SSA/declaration/CFG population")
 return shape
def index_envelope(row,local_copy,raw):
 need(pin(raw)==ident(row)==ident(local_copy),"entire canonical index and actual local copy byte identity")
 text=raw.decode();need(text.encode()==raw,"entire strict UTF8 original index")
 return dict(row=dict(row),local_copy=dict(local_copy),whole_utf8=text,parsed=parse(raw))
def static_input_plan(q,endpoint):
 need(q["schema"]=="r47.page-cursor.current-static-request.v2","explicit current complete static request")
 rows={}
 def add(row):
  need(type(row)is dict and type(row.get("path"))is str and Path(row["path"]).is_absolute()
       and type(row.get("bytes"))is int and row["bytes"]>=0 and type(row.get("sha256"))is str and len(row["sha256"])==64,"full exact static input row")
  value=dict(path=row["path"],**ident(row))
  need(value["path"]not in rows or rows[value["path"]]==value,"one immutable complete input identity per path")
  rows[value["path"]]=value
 for key in("helper","physical_gate","parser_memo"):add(q[key])
 c=q["construction"]
 for key,count in(("component",28),("query_files",163),("root_files",12)):
  need(len(c[key])==count,"entire original static input role")
  for row in c[key].values():add(row)
 for key in("base_index","physical_parent_index","query_program","query_inputs","root_program","root_inputs"):add(c[key])
 for key in("base_members","physical_parent_members"):
  need(set(c[key])=={g for g,d,n in GROUPS},"complete original110 role groups")
  for g,d,count in GROUPS:
   need(len(c[key][g])==count,"complete original static110 role count")
   for row in c[key][g].values():add(row)
 need(set(q["files"])==set(K["files"]),"all original fixed relation inputs")
 for row in q["files"].values():add(row)
 need(endpoint["endpoint"]==q["current_endpoint"],"same complete current endpoint")
 add(q["current_endpoint"]["member_path_map"])
 for key in("original_index_bytes","original_origin_index_bytes"):add(endpoint["map"][key])
 need(set(endpoint["actual_local_members"])=={g for g,d,n in GROUPS},"entire actual current110 input groups")
 for g,d,count in GROUPS:
  need(len(endpoint["actual_local_members"][g])==count,"entire actual current source population")
  for row in endpoint["actual_local_members"][g].values():add(row)
 return [rows[p]for p in sorted(rows)]
def physical_proof_value(shape,context):
 need(shape["counts"]==context["counts"]==K["counts"]and shape["all64_original14"]is True,"same actual complete physical gate")
 return dict(schema="r47.page-cursor.complete-current-physical-gate-proof.v1",
  physical=shape,ssa=context["ssa"],declarations=context["declarations"],cfg=context["cfg"],
  pure_parser_reuse=context["pure_parser_reuse"])
def finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_input_rows,put,out):
 expected=static_input_plan(q,endpoint)
 need(type(final_input_rows)is list and final_input_rows==expected,"every complete static input has a fresh successful final read")
 need(physical_value["physical"]["counts"]==K["counts"]and physical_value["physical"]["all64_original14"]is True
      and physical_value["physical"]["original_limits"]==endpoint["index"]["limits"],"actual current physical result and original limits")
 need(physical_value["ssa"]["aggregate_functions"]==4461 and physical_value["ssa"]["unit_function_instances"]==4489
      and physical_value["declarations"]["unit_function_instances"]==4489 and physical_value["cfg"]["unit_function_instances"]==4489,"entire original physical populations")
 need(set(construction_proof)=={"compressed","decoded"}and set(construction_proof["decoded"])=={"bytes","sha256"},"complete actual construction proof envelope")
 physical_proof=pack(put,Path(out)/"COMPLETE_CURRENT_PHYSICAL_GATE.json.zlib",physical_value)
 inventory=put(Path(out)/"COMPLETE_STATIC_INPUTS.json",enc(dict(schema="r47.page-cursor.complete-static-input-inventory.v1",
  inputs=expected,count=len(expected),complete_bytes=sum(r["bytes"]for r in expected),all_final_inputs_reread=True)))
 fact=dict(schema="r47.page-cursor.shared-complete-static-verification.v1",
  status="PASS_COMPLETE_CURRENT_CONSTRUCTION_AND_PHYSICAL64_ONLY",
  source_index=endpoint["endpoint"]["source_index"],original_index=endpoint["endpoint"]["original_index"],
  member_path_map=endpoint["endpoint"]["member_path_map"],actual_local_members=endpoint["actual_local_members"],
  canonical_source_index_bytes=pin(endpoint["index_raw"]),original_index_bytes=pin(endpoint["origin_raw"]),
  helper=dict(q["helper"]),physical_gate_controller=dict(q["physical_gate"]),pure_parser_reuse_controller=dict(q["parser_memo"]),complete_static_inputs=inventory,
  complete_current_physical_gate=physical_proof,complete_current_construction=construction_proof,
  counts=dict(K["counts"]),all14_limits=dict(endpoint["index"]["limits"]),unit_function_instances=4489,
  original_e09_construction_reexecuted=True,all110_current_members_complete=True,
  whole_current_semantic_inverse=True,owner_baseline_functions=4456,owner_function_rows=70,owner_helper_rows=5,
  ordinary_current_functions=4428,all_content_reads_injected=True,all_content_writes_injected=True,
  model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None,
  canonical_index_unmodified=True)
 report=put(Path(out)/"CURRENT_STATIC_VERIFICATION.json",enc(fact))
 return dict(canonical_index=endpoint["index"],original_index=endpoint["origin"],source_index=endpoint["endpoint"]["source_index"],
  origin_index=endpoint["endpoint"]["original_index"],fact=fact,report=report)
def verify_static_endpoint(q,read,put,out):
 need(q["schema"]=="r47.page-cursor.current-static-request.v2","explicit complete static request")
 observed={}
 def checked(path,row=None):
  need(row is not None and str(path)==row["path"],"every injected read has a full explicit row")
  b=read(path,row);need(pin(b)==ident(row),"complete injected input identity")
  if row["path"]in observed:need(observed[row["path"]]==dict(path=row["path"],**pin(b)),"one complete input identity per path")
  observed[row["path"]]=dict(path=row["path"],**pin(b))
  return b
 helper_raw=read_pin(checked,q["helper"]);ast.parse(helper_raw)
 prepared=prepare_physical_binding(q,checked)
 shape=run_physical_gate(prepared,checked,q["physical_base"])
 semantic=verify_semantic_construction(prepared,put,Path(out)/"construction")
 physical_value=physical_proof_value(shape,prepared["physical_context"]);construction_proof=semantic["proof"]
 endpoint={k:prepared["endpoint"][k]for k in("endpoint","index","origin","index_raw","origin_raw","map","map_raw","actual_local_members")}
 expected=static_input_plan(q,endpoint)
 need([observed[p]for p in sorted(observed)]==expected,"all static logical inputs actually read by their original phase")
 del semantic,prepared,shape
 final_rows=[]
 for row in expected:
  b=checked(row["path"],row);need(pin(b)==ident(row),"complete final independent static input reread")
  final_rows.append(dict(path=row["path"],**pin(b)))
 return finalize_static_endpoint(q,endpoint,physical_value,construction_proof,final_rows,put,out)
