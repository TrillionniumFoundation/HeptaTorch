import ast,base64,hashlib,json,os,re,stat,sys,types
from pathlib import Path

def need(value,message):
 if not value:raise ValueError(message)
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def identity(row):return {k:row[k]for k in("bytes","sha256")}
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(data):return json.loads(data,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
inputs={}
def read(row):
 path=Path(row["path"])
 need(not any(p.is_symlink()for p in(path,*path.parents)),"regular input path")
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");data=f.read();b=os.fstat(f.fileno())
 c=path.stat()
 need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input "+str(path))
 need(pin(data)==identity(row),"complete identity "+str(path))
 if str(path)in inputs:need(identity(inputs[str(path)])==identity(row),"repeated exact input")
 inputs[str(path)]=row
 return data
def put(path,data):
 path=Path(path);need(not any(p.is_symlink()for p in(path,*path.parents)),"regular output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(data));need(read(row)==data,"whole output readback")
 return row
def whole_edits(before,edits):
 result=before
 for edit in edits:
  b=edit["before"].encode();a=edit["after"].encode()
  need(result.count(b)==1,"unique forward fragment");result=result.replace(b,a,1)
 back=result
 for edit in reversed(edits):
  b=edit["before"].encode();a=edit["after"].encode()
  need(back.count(a)==1,"unique inverse fragment");back=back.replace(a,b,1)
 need(back==before,"complete fragment inverse")
 return result

q=parse(sys.stdin.buffer.read())
need(q["schema"]=="r47.half-source-view32.static-request.v1","request schema")
read(q["controller"])
capsule=parse(read(q["capsule"]))
need(capsule["schema"]=="r47-half-source-view32-cached-draft-v1","fixed draft capsule")
Iraw=read(q["parent_source_index"])
need(Iraw==capsule["base_source_index"]["whole_utf8"].encode(),"complete frozen half18 base index")
I=parse(Iraw)
need(I["unit_count"]==64 and I["limits"]==q["limits"],"original 64 and 14 limits")
before={}
for group in("source82","client14","canonical_client14"):
 need(len(I[group])==(82 if group=="source82"else 14),"complete source/client population")
 before[group]={}
 for name,row in I[group].items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts,"relative source member")
  before[group][name]=read(row)
src=before["source82"];prefix="tools/current_runtime/source/"
rp=prefix+"runtime.hepta";mp=prefix+"manifest.json";bp="tools/current_runtime/build.py"
need(pin(src[bp])==q["builder"],"unchanged pinned builder")
ast.parse(src[bp]);B=types.ModuleType("original_typed_builder");B.__file__=I["source82"][bp]["path"]
exec(compile(src[bp],B.__file__,"exec"),B.__dict__)
need(B.LIMITS==q["limits"],"original builder limits")
old=B.parse_source(src[rp]);manifest=parse(src[mp])
for key in("functions","blocks","instructions"):need(old[key]==I[key],"parent aggregate count "+key)
owners={};oldunits={}
for name,data in src.items():
 if"/units/"not in name or Path(name).stem in B.SUPPORT:continue
 unit=B.parse_source(data,unit=True);oldunits[name]=unit
 for fn in unit["definitions"]:
  need(fn not in owners,"unique original function owner");owners[fn]=name
need(len(oldunits)==62 and sum("/units/"in p and Path(p).stem in B.SUPPORT for p in src)==2,"original 62 aggregate core modules plus two pinned SUPPORT modules")
changes=capsule["product_changes"]["functions"]
need(set(changes)==set(q["expected_changed_functions"])and len(changes)==11,"eleven full source-view bodies")
semantic={}
for name,row in changes.items():
 b=old["definitions"][name];need(b==row["before_utf8"].encode()and pin(b)==identity(row["before"]),"complete before body "+name)
 a=whole_edits(b,row["exact_edits"])
 need(a==row["after_utf8"].encode()and pin(a)==identity(row["after"]),"complete draft after body "+name)
 need(a.split(b"\n",1)[0]==b.split(b"\n",1)[0],"existing full function ABI "+name)
 semantic[name]=a
projection=types.ModuleType("original_shared_predicate_projection")
projection_code=read(q["predicate_projection"]);ast.parse(projection_code)
exec(compile(projection_code,q["predicate_projection"]["path"],"exec"),projection.__dict__)
shared_names={s["fn"]for s in q["shared_specs"]}
need(shared_names=={"native_f32_owned_graph_query_r46_v1","native_f32_graph_external_owner_r46_v1","native_f32_graph_lease_r46_v1"},"exact predicate sharing scope")
pure=capsule["product_changes"]["shared_type_helper_draft"]
need(pin(pure["whole_utf8"].encode())==identity(pure),"complete expanded pure helper")
optimized,partition=projection.project({n:semantic[n].decode()for n in shared_names},pure["whole_utf8"],q["shared_specs"])
final=dict(semantic)
for name,text in optimized.items():final[name]=text.encode()
helper=capsule["product_changes"]["new_source_helper"]
need(pin(helper["whole_utf8"].encode())==identity(helper),"complete source validator helper")
helpers={
 helper["name"]:dict(body=helper["whole_utf8"].encode(),owner=owners["normalization_cast_local_r46_v1"]),
 pure["name"]:dict(body=pure["whole_utf8"].encode(),owner=owners["native_f32_owned_graph_query_r46_v1"])
}
need(not(set(helpers)&set(old["definitions"])),"only new helper names")
changed=dict(src);touched=set()
for name,after in final.items():
 before_body=old["definitions"][name];owner=owners[name]
 for path in(rp,owner):
  need(changed[path].count(before_body)==1,"unique whole function "+name)
  changed[path]=changed[path].replace(before_body,after,1)
 touched.add(owner)
export_edits={}
for owner in sorted({r["owner"]for r in helpers.values()}):
 pos=changed[owner].index(b"exports(");end=changed[owner].index(b")\n",pos)
 oldheader=changed[owner][pos:end+2]
 names=[n for n in helpers if helpers[n]["owner"]==owner]
 newheader=oldheader[:-2]+b","+b",".join(n.encode()for n in names)+b")\n"
 need(changed[owner].count(oldheader)==1,"unique export header")
 changed[owner]=changed[owner].replace(oldheader,newheader,1)
 export_edits[owner]=dict(before=oldheader.decode(),after=newheader.decode())
 touched.add(owner)
for name,row in helpers.items():
 body=row["body"];need(body.startswith(("fn "+name+"(").encode())and body.endswith(b"end\n"),"complete helper")
 changed[rp]+=body;changed[row["owner"]]+=body
new=B.parse_source(changed[rp])
need(set(new["definitions"])==set(old["definitions"])|set(helpers),"complete aggregate population")
need({n for n in old["definitions"]if old["definitions"][n]!=new["definitions"][n]}==set(changes),"all unrelated functions unchanged")
need(all(new["signatures"][n]==sig for n,sig in old["signatures"].items()),"every original ABI and effects unchanged")
added_imports={}
for owner in touched:
 original=oldunits[owner];local_new={n for n,row in helpers.items()if row["owner"]==owner}
 calls={x.decode()for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',changed[owner])}
 missing=calls-set(original["signatures"])-local_new
 declarations=[]
 for name in sorted(missing):
  need(name in new["definitions"],"callee exists "+name)
  header=new["definitions"][name].split(b"\n",1)[0]
  external=re.sub(rb" entry\([^\n]+\)$",b" external()",header)+b"\n"
  need(external!=header+b"\n","exact existing callee signature")
  declarations.append(external)
 if declarations:
  pos=changed[owner].index(b"\nfn ")+1
  changed[owner]=changed[owner][:pos]+b"".join(declarations)+changed[owner][pos:]
 added_imports[owner]=declarations
 unit=B.parse_source(changed[owner],unit=True)
 need(all(unit["signatures"][n]==sig for n,sig in original["signatures"].items()),"unchanged original owner ABI")
 need(set(unit["imports"])-set(original["imports"])==missing,"only exact required imports")

# Independent byte inversion over all 82 members, before a derived manifest exists.
back=dict(changed)
for owner,decls in added_imports.items():
 for decl in decls:
  need(back[owner].count(decl)==1,"unique import inverse")
  back[owner]=back[owner].replace(decl,b"",1)
for name,row in reversed(list(helpers.items())):
 for path in(rp,row["owner"]):
  need(back[path].endswith(row["body"]),"helper exact suffix")
  back[path]=back[path][:-len(row["body"])]
for owner,row in export_edits.items():
 a=row["after"].encode();b=row["before"].encode()
 need(back[owner].count(a)==1,"unique export inverse")
 back[owner]=back[owner].replace(a,b,1)
for name,after in reversed(list(final.items())):
 for path in(rp,owners[name]):
  need(back[path].count(after)==1,"unique full body inverse")
  back[path]=back[path].replace(after,old["definitions"][name],1)
need(back==src,"all source82 full inverse")
manifest["name"]+="_half_source_views_r47_v1"
manifest["runtime"].update(sha256=pin(changed[rp])["sha256"],**{k:new[k]for k in("functions","blocks","instructions")})
for row in manifest["units"]:row["sha256"]=pin(changed[prefix+row["path"]])["sha256"]
changed[mp]=enc(manifest)
out=Path(q["output"]);need(not out.exists(),"fresh independent output");out.mkdir(parents=True)
# Proof exists even if an unchanged original admission limit later rejects the candidate.
pf=put(out/"PURE_SHARED_PREDICATE_PARTITION_AND_CSE_PROOF.json",enc(partition))
function_proof={}
for name,row in changes.items():
 function_proof[name]=dict(owner=owners[name],whole_before_utf8=old["definitions"][name].decode(),whole_semantic_after_utf8=semantic[name].decode(),whole_after_utf8=final[name].decode(),before=pin(old["definitions"][name]),semantic_after=pin(semantic[name]),after=pin(final[name]),exact_semantic_edits=row["exact_edits"])
indices={};after={"source82":changed,"client14":before["client14"],"canonical_client14":before["canonical_client14"]}
for group,directory in(("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
 indices[group]={}
 for name,data in after[group].items():
  if group!="source82":ast.parse(data)
  indices[group][name]=put(out/"assembly"/directory/name,data)
inverse=put(out/"COMPLETE_SOURCE82_TWO_CLIENT14_VIEW32_INVERSE.json",enc(dict(
 before_index=q["parent_source_index"],source82_before=I["source82"],source82_after=indices["source82"],
 client14_before=I["client14"],client14_after=indices["client14"],
 canonical_client14_before=I["canonical_client14"],canonical_client14_after=indices["canonical_client14"],
 functions=function_proof,helpers={n:dict(owner=r["owner"],whole_after_utf8=r["body"].decode(),after=pin(r["body"]))for n,r in helpers.items()},
 added_imports={p:[d.decode()for d in ds]for p,ds in added_imports.items()},export_edits=export_edits,
 whole_owner_before_base64={p:base64.b64encode(src[p]).decode()for p in touched},
 whole_owner_after_base64={p:base64.b64encode(changed[p]).decode()for p in touched},
 manifest_before_utf8=src[mp].decode(),manifest_after_utf8=changed[mp].decode(),
 all82_inverse=True,all28_clients_unchanged=True,partition_proof=pf)))
def bind(path,digest):
 data=path.read_bytes();need(hashlib.sha256(data).hexdigest()==digest,"complete typed source bind");return data
_,units,checked=B.check_sources(manifest,out/"assembly"/"source82"/prefix,bind)
need(checked["units_planned"]==64 and checked["functions"]==I["functions"]+2,"original units and only two helpers")
external=sum(sum(n.decode()not in item["definitions"]for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',raw))for _,raw,item in units)
counts={k:new[k]for k in("functions","blocks","instructions")};counts.update(unit_count=64,external_calls=external)
for group in before:
 for name,row in I[group].items():need(read(row)==before[group][name],"frozen parent unchanged")
 for name,row in indices[group].items():need(read(row)==after[group][name],"full output readback")
ix=put(out/"STATIC_SOURCE_INDEX.json",enc(dict(schema="r47.half-source-view32.index.v1",parent_index=q["parent_source_index"],status="STATIC_CANDIDATE_ONLY",**indices,limits=q["limits"],**counts,actual_cold=None,actual_native=None,actual_source=None)))
report=put(out/"REPORT.json",enc(dict(status="SOURCE_STATIC_PASS_NO_NATIVE_QUALIFICATION",index=ix,counts=counts,all14limits=q["limits"],checked=checked,whole_inverse=inverse,predicate_proof=pf,full_functions_changed=sorted(changes),helpers=sorted(helpers),all28_clients_unchanged=True,original_population=318,target_population=32,actual_cold=None,actual_native=None,qualification_transfer=False,all_inputs=inputs)))
handoff=put(out/"HANDOFF.json",enc(dict(index=ix,report=report,whole_inverse=inverse,predicate_proof=pf,counts=counts,actual_cold=None,actual_native=None)))
print(json.dumps(dict(status="SOURCE_STATIC_PASS_ONLY",handoff=handoff,report=report,index=ix,inverse=inverse,counts=counts),sort_keys=True),flush=True)
