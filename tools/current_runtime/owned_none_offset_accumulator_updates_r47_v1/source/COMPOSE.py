"""Exact c9b plus independently recorded D/E full-function composition."""
import ast,base64,hashlib,json,re,sys,types,zlib
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";P="tools/current_runtime/source/"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(read,e,n):
 m=types.ModuleType(n);m.__file__=e["path"];sys.modules[n]=m;exec(compile(read(e),e["path"],"exec"),m.__dict__);return m
def compose(read,q):
 CH=json.loads(read(q["c9b_handoff"]));CI=json.loads(read(CH["source_index"]));CQ=json.loads(read(CH["request"]));CM=mod(read,CH["compose"],"c9b_unmodified_complete_composition")
 assert read(CH["compose"])==CQ["compose_code"].encode()and pin(read(CH["compose"]))==CQ["compose_pin"]
 c=CM.compose(read,CQ["composition"]);M=c["builder"]
 assert CM.unzip(read,CH["complete_proof"])==c["fact"]and CM.unzip(read,CH["complete_functions"])==c["fact"]["full_functions"]
 assert c["fact"]["additional_constants_removed"]==872 and len(c["fact"]["selected_constant_functions"])==140
 hs={x:json.loads(read(q[x+"_handoff"]))for x in("D","E")}
 ix={"C":CI,**{x:json.loads(read(h["source_index"]))for x,h in hs.items()}}
 ix["B"]=json.loads(read(ix["D"]["parent_index"]))
 assert ix["D"]["parent_index"]==c["fact"]["export_index"]and ix["E"]["parent_index"]==hs["D"]["source_index"]
 data={k:{g:{n:read(e)for n,e in I[g].items()}for g in("source82","client14","canonical_client14")}for k,I in ix.items()}
 for k,I in ix.items():
  assert len(data[k]["source82"])==82 and all(len(data[k][g])==14 for g in("client14","canonical_client14"))
  assert I["limits"]==M.LIMITS and I["unit_count"]==64
 assert data["C"]["source82"]==c["source"]and all(data["C"][g]==c["clients"][g]for g in c["clients"])and data["B"]["source82"]==c["export_source"]
 src={k:d["source82"]for k,d in data.items()};parsed={k:M.parse_source(s[RR])for k,s in src.items()}
 assert all(parsed[k]["signatures"]==parsed["B"]["signatures"]for k in parsed)
 assert all({n:parsed[k][n]for n in("functions","blocks","instructions")}=={n:ix[k][n]for n in("functions","blocks","instructions")}for k in parsed)
 owners={}
 for row in json.loads(src["B"][MR])["units"]:
  o=P+row["path"]
  for n in M.parse_source(src["B"][o],unit=True)["definitions"]:owners.setdefault(n,[]).append(o)
 def manifest(s,name):
  t=dict(s);m=json.loads(s[MR]);p=M.parse_source(s[RR]);m["name"]=name;m["runtime"].update(sha256=pin(s[RR])["sha256"],**{k:p[k]for k in("functions","blocks","instructions")})
  for r in m["units"]:r["sha256"]=pin(s[P+r["path"]])["sha256"]
  t[MR]=M.json_bytes(m);return t
 def overlay(s,rows,imports,name,reverse=False):
  t=dict(s)
  if reverse:
   for o,ds in imports.items():
    for d in ds:assert t[o].count(d)==1;t[o]=t[o].replace(d,b"",1)
  for n,r in rows.items():
   b,a=(r["after"],r["before"])if reverse else(r["before"],r["after"])
   for o in(RR,r["owner"]):assert t[o].count(b)==1,(n,o);t[o]=t[o].replace(b,a,1)
  if not reverse:
   for o,ds in imports.items():
    if not ds:continue
    assert all(d not in t[o]for d in ds);at=t[o].index(b"\nfn ")+1;t[o]=t[o][:at]+b"".join(ds)+t[o][at:]
  return manifest(t,name)
 names={k:json.loads(s[MR])["name"]for k,s in src.items()};patches={};im={}
 for label,parent,n in(("D","B","sd_accumulator_command"),("E","D","native_f32_nograd_fill_admit_v1")):
  H=hs[label];F=json.loads(read(H["whole_functions"]));MI=json.loads(read(H["manifest_inverse"]));assert set(F)=={n}and H["changed_functions"]==[n]
  r=F[n];b=base64.b64decode(r["whole_before_base64"],validate=True);a=base64.b64decode(r["whole_after_base64"],validate=True)
  assert pin(b)==r["before"]and pin(a)==r["after"]and parsed[parent]["definitions"][n]==b and parsed[label]["definitions"][n]==a and owners[n]==[r["owner"]]
  assert {f for f in parsed[parent]["definitions"]if parsed[parent]["definitions"][f]!=parsed[label]["definitions"][f]}=={n}
  assert MI["before_utf8"].encode()==src[parent][MR]and MI["after_utf8"].encode()==src[label][MR]
  assert pin(src[parent][MR])==MI["before"]and pin(src[label][MR])==MI["after"]
  patches[label]={n:dict(owner=r["owner"],before=b,after=a)};im[label]={o:[d.encode()for d in ds]for o,ds in MI["added_imports"].items()}
  assert overlay(src[parent],patches[label],im[label],names[label])==src[label]and overlay(src[label],patches[label],im[label],names[parent],True)==src[parent]
  assert data[parent]["client14"]==data[label]["client14"]and data[parent]["canonical_client14"]==data[label]["canonical_client14"]
 assert sum(map(len,im["D"].values()))==0 and sum(map(len,im["E"].values()))==1
 assert im["E"]=={P+"units/resize_inplace_storage_v1.hepta":[b"fn normalization_cast_graph_r46_v1(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) external()\n"]}
 names["CD"]=names["C"]+"_existing_public_handle_r47_v1";names["CE"]=names["C"]+"_cast_nograd_fill_r47_v1";name=names["C"]+"_existing_public_handle_and_cast_nograd_fill_r47_v1"
 CD=overlay(src["C"],patches["D"],im["D"],names["CD"]);CE=overlay(src["C"],patches["E"],im["E"],names["CE"])
 final=overlay(CD,patches["E"],im["E"],name);assert final==overlay(CE,patches["D"],im["D"],name)
 assert overlay(final,patches["E"],im["E"],names["CD"],True)==CD and overlay(CD,patches["D"],im["D"],names["C"],True)==src["C"]
 assert overlay(final,patches["D"],im["D"],names["CE"],True)==CE and overlay(CE,patches["E"],im["E"],names["C"],True)==src["C"]
 bd,cd=parsed["B"]["definitions"],parsed["C"]["definitions"];changed={n for n in bd if bd[n]!=cd[n]}
 assert not changed&set(patches["D"])and not changed&set(patches["E"])
 rows={n:dict(owner=owners[n][0],before=bd[n],after=cd[n])for n in sorted(changed)}
 assert all(len(owners[n])==1 for n in changed)
 assert overlay(src["B"],rows,{},names["C"])==src["C"]and overlay(src["C"],rows,{},names["B"],True)==src["B"]
 assert overlay(src["E"],rows,{},name)==final and overlay(final,rows,{},names["E"],True)==src["E"]
 fp=M.parse_source(final[RR]);assert fp["signatures"]==parsed["C"]["signatures"]and fp["functions"]==4444
 assert fp["blocks"]==ix["C"]["blocks"]+6==45478 and fp["instructions"]==ix["C"]["instructions"]+36==213980
 assert {n for n in cd if cd[n]!=fp["definitions"][n]}==set(patches["D"])|set(patches["E"])
 for o in set(src["C"])-{RR,MR}:
  if "/units/"not in o:continue
  cp=M.parse_source(src["C"][o],unit=True);ap=M.parse_source(final[o],unit=True)
  assert cp["exports"]==ap["exports"]and all(ap["signatures"][n]==v for n,v in cp["signatures"].items())
 clients={g:dict(data["C"][g])for g in("client14","canonical_client14")}
 for group in clients:
  for n,b in clients[group].items():ast.parse(b,n)
 allnames=changed|set(patches["D"])|set(patches["E"])
 whole={n:dict(owner=owners[n][0],base_utf8=bd[n].decode(),c9b_utf8=cd[n].decode(),D_utf8=parsed["D"]["definitions"][n].decode(),E_utf8=parsed["E"]["definitions"][n].decode(),final_utf8=fp["definitions"][n].decode(),base=pin(bd[n]),c9b=pin(cd[n]),D=pin(parsed["D"]["definitions"][n]),E=pin(parsed["E"]["definitions"][n]),final=pin(fp["definitions"][n]))for n in sorted(allnames)}
 inv={n:{k:pin(s[n])for k,s in dict(B=src["B"],C=src["C"],D=src["D"],E=src["E"],CD=CD,CE=CE,final=final).items()}for n in final}
 ci={g:{n:dict(base_utf8=data["B"][g][n].decode(),final_utf8=b.decode(),base=pin(data["B"][g][n]),D=pin(data["D"][g][n]),E=pin(data["E"][g][n]),c9b=pin(b),final=pin(b))for n,b in clients[g].items()}for g in clients}
 fact=dict(status="PASS_C9B_D_E_COMPLETE_SOURCE_COMPOSITION_ONLY",c9b_handoff=q["c9b_handoff"],c9b_index=CH["source_index"],D_handoff=q["D_handoff"],E_handoff=q["E_handoff"],D_index=hs["D"]["source_index"],E_index=hs["E"]["source_index"],base_index=ix["D"]["parent_index"],
  original_c9b_composition_reexecuted=True,c9b_complete_proof=CH["complete_proof"],additional140_literal_proofs_reexecuted=True,original127_literal_proofs_reexecuted=True,
  exact_new_functions=["sd_accumulator_command","native_f32_nograd_fill_admit_v1"],new_source_application_orders=[["c9b","D","E"],["c9b","E","D"],["D","E","c9b_delta"]],
  all82_order_equal=True,all82_inverse_to_c9b_and_E=True,all28_clients_equal_c9b=True,imports={x:{o:[d.decode()for d in ds]for o,ds in im[x].items()}for x in im},
  full_functions=whole,complete82_inverse=inv,complete_two14_inverse=ci,whole_manifests={k:s[MR].decode()for k,s in dict(B=src["B"],C=src["C"],D=src["D"],E=src["E"],CD=CD,CE=CE,final=final).items()},
  original_D_inverse=hs["D"]["whole_functions"],original_E_inverse=hs["E"]["whole_functions"],original_D_manifest_inverse=hs["D"]["manifest_inverse"],original_E_manifest_inverse=hs["E"]["manifest_inverse"],original14limits=M.LIMITS,compiler_executed=False,native_executed=False,Torch_executed=False)
 return dict(builder=M,source=final,clients=clients,fact=fact,parent_source=src["C"],parent_index=CI,parent_handoff=CH,index_D=ix["D"],index_E=ix["E"])
