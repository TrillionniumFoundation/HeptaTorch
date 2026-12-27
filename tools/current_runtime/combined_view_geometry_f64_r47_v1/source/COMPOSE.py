"""Reproduce the exact high-view, low-Transpose and F64 source composition."""
import hashlib,itertools,json,re
P="tools/current_runtime/source/";RT=P+"runtime.hepta";MF=P+"manifest.json"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def complete_high_spec(before,m,raw):
 q={"spec":raw};bp=m.parse_source(before[RT])
 S=json.loads(json.dumps(q["spec"]));all_defs=dict(bp["definitions"]);all_defs[S["helper"]["name"]]=S["helper"]["whole_utf8"].encode();S["unit_envelopes"]={}
 for owner,ch in S["unit_import_changes"].items():
  b=before[owner];match=re.search(rb"^fn \w+\([^\n]* entry\([^)]+\)\n",b,re.M);need(match is not None,"first full unit body");prefix=b[:match.start()];new=prefix
  for name in ch["remove"]:
   hits=re.findall(rb"^fn "+name.encode()+rb"\([^\n]* external\(\)\n",new,re.M);need(len(hits)==1,"one existing import removed");new=new.replace(hits[0],b"",1)
  for name in ch["add"]:
   need(not re.search(rb"^fn "+name.encode()+rb"\(",new,re.M),"new import absent")
   header=all_defs[name].split(b"\n",1)[0];decl=header.split(b" entry(",1)[0]+b" external()\n";at=new.index(b"\nfn ")+1;new=new[:at]+decl+new[at:]
  if owner==S["helper"]["owner"]:
   match=re.search(rb"^exports\(([^)]*)\)\n",new,re.M);need(match is not None,"full export envelope")
   name=S["helper"]["name"].encode();need(name not in match[1].split(b","),"new helper export absent");new=new[:match.start()]+b"exports("+match[1]+b","+name+b")\n"+new[match.end():]
  S["unit_envelopes"][owner]={"before":prefix.decode(),"after":new.decode()}
 return S
def low(src,M,LQ):
 q=LQ;builder=M;rp=RT;mp=MF;prefix=P
 old=builder.parse_source(src[rp]);manifest=json.loads(src[mp])
 changed=dict(src);changes={};owners=set()
 for n,row in q["replacements"].items():
  b=old["definitions"][n];a=row["after_utf8"].encode();owner=row["owner"]
  need(b==row["before_utf8"].encode() and pin(b)==row["before"] and pin(a)==row["after"],"complete replacement endpoints "+n)
  need(owner in src and builder.parse_source(src[owner],unit=True)["definitions"][n]==b,"fixed owner body "+n)
  for p in(rp,owner):
   need(changed[p].count(b)==1,"one complete original function "+n);changed[p]=changed[p].replace(b,a,1)
  changes[n]=(b,a,owner);owners.add(owner)
 need(set(changes)==set(q["expected_function_names"]) and len(changes)==5,"exact five low F32 transpose metadata functions")
 new=builder.parse_source(changed[rp]);need(new["signatures"]==old["signatures"],"public runtime ABI unchanged")
 need(set(new["definitions"])==set(old["definitions"]),"no missing or synthesized runtime function")
 need({n for n in old["definitions"] if old["definitions"][n]!=new["definitions"][n]}==set(changes),"all unrelated whole functions unchanged")
 added_imports={}
 for owner in owners:
  oldunit=builder.parse_source(src[owner],unit=True)
  calls={m.decode() for m in re.findall(rb'"function"\s*:\s*"([^"]+)"',changed[owner])}
  missing=calls-set(oldunit["signatures"]);decls=[]
  for n in sorted(missing):
   need(n in old["definitions"],"existing aggregate callee")
   h=old["definitions"][n].split(b"\n",1)[0]
   decl=re.sub(rb" entry\([^\n]+\)$",b" external()",h)+b"\n"
   need(decl!=h+b"\n","existing HIA signature")
   decls.append(decl)
  if decls:
   marker=changed[owner].index(b"\nfn ")+1
   changed[owner]=changed[owner][:marker]+b"".join(decls)+changed[owner][marker:]
  added_imports[owner]=decls
  newunit=builder.parse_source(changed[owner],unit=True)
  need(newunit["exports"]==oldunit["exports"],"owner exports unchanged")
  need(all(newunit["signatures"][n]==v for n,v in oldunit["signatures"].items()),"all existing owner signatures/effects unchanged")
  need(set(newunit["imports"])-set(oldunit["imports"])==missing,"only required imports")
 inverse=dict(changed)
 for owner,decls in added_imports.items():
  for decl in decls:
   need(inverse[owner].count(decl)==1,"unique import inverse");inverse[owner]=inverse[owner].replace(decl,b"",1)
 for b,a,owner in changes.values():
  for p in(rp,owner):need(inverse[p].count(a)==1,"unique whole inverse");inverse[p]=inverse[p].replace(a,b,1)
 need(inverse==src,"complete source82 inverse before derived manifest")
 manifest["name"]+="_low_f32_transpose_saved_axes_r47_v1"
 manifest["runtime"].update(sha256=pin(changed[rp])["sha256"],**{k:new[k] for k in("functions","blocks","instructions")})
 for row in manifest["units"]:row["sha256"]=pin(changed[prefix+row["path"]])["sha256"]
 changed[mp]=enc(manifest)

 full_inverse=dict(changed);full_inverse[mp]=src[mp]
 for owner,decls in added_imports.items():
  for decl in decls:
   need(full_inverse[owner].count(decl)==1,"final low import inverse");full_inverse[owner]=full_inverse[owner].replace(decl,b"",1)
 for b,a,owner in changes.values():
  for p in(rp,owner):need(full_inverse[p].count(a)==1,"final low whole inverse");full_inverse[p]=full_inverse[p].replace(a,b,1)
 need(full_inverse==src,"final low82 inverse including derived manifest")
 return changed

def compose(base,M,LQ,high_raw,T,V,FT,FV,FA,root,spec):
 S=complete_high_spec(base,M,high_raw)
 need(pin(enc(S))==spec["complete_high_spec"],"exact original complete high spec")
 need(len(base)==82 and M.LIMITS==spec["limits"]and len(M.LIMITS)==14,"complete original source and limits")
 def endpoint(source,expected,label):
  need(set(source)==set(expected)and len(source)==82,"complete source membership "+label)
  for n,b in source.items():need(pin(b)==expected[n],"complete source endpoint "+label+"/"+n)
 endpoint(base,spec["components"]["parent"],"parent")
 proofs={}
 def forward(name,src):
  if name=="high":
   result=T.apply(src,S,M);proofs.setdefault("high",[]).append(V.verify(src,result,S,M))
   need(T.apply(result,S,M,True)==src,"whole high inverse");return result
  if name=="low":return low(src,M,LQ)
  result,p=FA.apply(src,M,FT,FV,root,spec["limits"]);proofs.setdefault("f64",[]).append(p)
  need(FA.inverse(result,src,M,FT,FV,root,spec["limits"])==src,"whole F64 inverse");return result
 for name in("high","low","f64"):endpoint(forward(name,base),spec["components"][name],name)
 orders=[];combined=None
 for order in itertools.permutations(("high","low","f64")):
  src=base
  for name in order:src=forward(name,src)
  if combined is None:combined=src
  else:need(src==combined,"all six entire source compositions equal")
  orders.append(dict(order=list(order),all82_identical=True,each_component_inverse=True))
 endpoint(combined,spec["after"]["source82"],"combined")
 old=M.parse_source(base[RT]);parsed=M.parse_source(combined[RT])
 changed=set(S["functions"])|set(LQ["replacements"])|{FT.NAME}
 need(len(changed)==8 and {n for n in old["definitions"]if old["definitions"][n]!=parsed["definitions"][n]}==changed,"eight exact existing function changes")
 need(set(parsed["definitions"])-set(old["definitions"])=={S["helper"]["name"]},"one new helper")
 need(set(old["definitions"])<=set(parsed["definitions"])and all(parsed["signatures"][n]==v for n,v in old["signatures"].items()),"all original functions and ABI")
 owners=set(S["unit_envelopes"])|{r["owner"]for r in LQ["replacements"].values()}|{FA.OWNER}
 need(len(owners)==8 and {n for n in combined if combined[n]!=base[n]}==owners|{RT,MF},"only eight source units and derived aggregate/manifest")
 for k in("functions","blocks","instructions"):need(parsed[k]==spec["counts"][k],"fixed combined counts")
 return combined,dict(orders=orders,component_proofs=proofs,changed_functions=sorted(changed),new_helpers=[S["helper"]["name"]],changed_owners=sorted(owners),complete_high_spec=pin(enc(S)),all28_clients_unchanged=True)
