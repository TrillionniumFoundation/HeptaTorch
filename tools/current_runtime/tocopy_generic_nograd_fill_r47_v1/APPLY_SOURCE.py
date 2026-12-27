"""Apply the exact generic ToCopy no_grad fill source increment; no native execution."""
import argparse,ast,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
HELPER="tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py"
HELPER_PIN={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
SPEC_PIN={"bytes":119449,"sha256":"1a466169d5c03b77e98526002adba65b2b8dd1dabc89984e8180f6c03e95f207"}
BUILDER_PIN={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:need(k not in d,"duplicate key "+k);d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def absolute(p):return Path(os.path.abspath(os.fspath(p)))
def clean(p):need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute nonsymlink path "+str(p))
def read(p,expected=None):
 clean(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input");b=f.read();z=os.fstat(f.fileno())
 q=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"input changed "+str(p))
 if expected is not None:need(pin(b)==ident(expected),"complete pin "+str(p))
 return b
def write(p,b):
 clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback");return dict(path=str(p),**pin(b))
def module(name,b,p):
 ast.parse(b);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.exec","socket.__new__"):raise RuntimeError("source-only entry forbids process/network execution")
def whole(b,a,count):
 need(len(b)==len(a)==count and b.keys()==a.keys(),"whole membership")
 changes={n:dict(before=pin(b[n]),after=pin(a[n]),whole_before_utf8=b[n].decode(),whole_after_utf8=a[n].decode())for n in b if b[n]!=a[n]}
 f=dict(b)
 for n,r in changes.items():need(f[n]==r["whole_before_utf8"].encode(),"whole before");f[n]=r["whole_after_utf8"].encode()
 need(f==a,"whole forward")
 for n,r in reversed(list(changes.items())):need(f[n]==r["whole_after_utf8"].encode(),"whole after");f[n]=r["whole_before_utf8"].encode()
 need(f==b,"whole inverse")
 return dict(before={n:pin(v)for n,v in b.items()},after={n:pin(v)for n,v in a.items()},changed=changes,whole_inverse=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in("repository","base-assembly","base-index","output"):p.add_argument("--"+name,required=True,type=Path)
 a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B without -O")
 repo,base,index_path,out=map(absolute,(a.repository,a.base_assembly,a.base_index,a.output));here=absolute(__file__).parent
 for path in(repo,base,index_path,out,here):clean(path)
 need(repo.is_dir()and base.is_dir()and not out.exists(),"existing inputs/fresh output")
 for path in(repo,base,index_path,here):need(path!=out and path not in out.parents and out not in path.parents,"output separate from inputs")
 out.mkdir(parents=True,exist_ok=False);started=time.time_ns();sys.addaudithook(audit)
 try:
  spec_raw=read(here/"PATCH_SPEC.json",SPEC_PIN);S=parse(spec_raw)
  need(S["schema"]=="r47.generic-tocopy-nograd-fill.exact-source-increment.v1","fixed spec")
  helper_raw=read(repo/HELPER,HELPER_PIN);H=module("_generic_fill_source_helper",helper_raw,repo/HELPER)
  need(H.BUILDER==BUILDER_PIN and H.LIMITS==S["original_limits"]and len(H.LIMITS)==14,"fixed builder and14 limits")
  index_raw=read(index_path);I=parse(index_raw)
  nested_schema="r47.half-complex-draft-source-index.v2"
  counts=I["counts"]if I.get("schema")==nested_schema else I
  count_keys=("unit_count","functions","blocks","instructions","external_calls")
  need(isinstance(counts,dict)and all(k in counts for k in count_keys),"complete input counts")
  if counts is not I:
   for k in count_keys:need(k not in I or I[k]==counts[k],"conflicting input count "+k)
  need(counts["unit_count"]==64 and I["limits"]==H.LIMITS,"input64/14")
  before=H.assembly(base,I);source=before["source82"]
  need(pin(source[H.BP])==BUILDER_PIN,"restored original builder")
  M=module("_generic_fill_original_builder",source[H.BP],base/"source82"/H.BP)
  need(M.LIMITS==H.LIMITS,"original limits")
  first=H.check(M,source,base/"source82"/H.PREFIX);D,O,U=H.source_maps(M,source)
  for k in("functions","blocks","instructions"):need(first[k]==counts[k]==D[k],"input count "+k)
  need(first["external_calls"]==counts["external_calls"],"input external count")
  for n,r in S["required_complete_graph_dependencies"].items():
   need(O[n]==r["owner"]and any(pin(D["definitions"][n])==ident(v)for v in r["accepted_complete_bodies"]),"whole graph prerequisite "+n)
  for n,r in S["unchanged_numerical_dependencies"].items():
   need(O[n]==r["owner"]and pin(D["definitions"][n])==ident(r),"whole numeric/writer prerequisite "+n)
  for n,r in S["exact_rng_dependencies"].items():
   unit=M.parse_source(source[r["owner"]],unit=True);need(pin(unit["definitions"][n])==ident(r),"whole fixed RNG helper "+n)
  F=S["functions"];admit=F["native_f32_nograd_fill_admit_v1"]
  variants=[(name,r)for name,r in admit["variants"].items()if D["definitions"]["native_f32_nograd_fill_admit_v1"]==r["whole_before_utf8"].encode()]
  need(len(variants)==1,"one exact frozen6+13 parent")
  variant,row=variants[0];rows={"native_f32_nograd_fill_admit_v1":dict(row,owner=admit["owner"]),
   "f32_grad_fill_previous_tensor_v1":F["f32_grad_fill_previous_tensor_v1"],"complex_fill_v1":F["complex_fill_v1"]}
  final=dict(source);ops=[]
  def splice(path,at,old,new,label):
   raw=final[path];need(raw[at:at+len(old)]==old,"exact region "+label)
   final[path]=raw[:at]+new+raw[at+len(old):]
   ops.append(dict(path=path,offset=at,removed_utf8=old.decode(),inserted_utf8=new.decode(),label=label))
  def replace(path,old,new,label):
   need(final[path].count(old)==1,"unique full preimage "+label);splice(path,final[path].index(old),old,new,label)
  for n,r in rows.items():
   old,new=(r[k].encode()for k in("whole_before_utf8","whole_after_utf8"));owner=r.get("owner",r.get("owner_before"))
   need(O[n]==owner and U[owner]["definitions"][n]==D["definitions"][n]==old,"aggregate/owner full preimage "+n)
   need(pin(old)==ident(r["before"])and pin(new)==ident(r["after"]),"whole function pins "+n)
   need(old.split(b"\n",1)[0]==new.split(b"\n",1)[0],"public ABI "+n)
   need(H.edits(old,r["edits"],n)==new,"complete edit inverse "+n)
   replace(H.RT,old,new,"aggregate "+n)
   if n!="complex_fill_v1":replace(owner,old,new,"owner "+n)
  R=S["relocation"];oldowner,newowner=R["old_owner"],R["new_owner"];name="complex_fill_v1"
  old=rows[name]["whole_before_utf8"].encode();new=rows[name]["whole_after_utf8"].encode()
  callers={n for n,body in D["definitions"].items()if name.encode()in M.CALL.findall(body)}
  need(callers=={R["existing_caller"]}and O[R["existing_caller"]]==R["caller_owner"],"complete caller/ownership census")
  need(all(name not in v for v in U[oldowner]["calls"].values()),"no local caller requires silu import")
  replace(oldowner,old,b"","remove exact old definition")
  oldexports=U[oldowner]["exports"];newexports=U[newowner]["exports"]
  need(oldexports.count(name)==1 and name not in newexports,"export ownership")
  oldline=("exports("+",".join(oldexports)+")\n").encode();line=("exports("+",".join(n for n in oldexports if n!=name)+")\n").encode()
  replace(oldowner,oldline,line,"remove old export")
  oldline=("exports("+",".join(newexports)+")\n").encode();line=("exports("+",".join(newexports+[name])+")\n").encode()
  replace(newowner,oldline,line,"add new export");splice(newowner,len(final[newowner]),b"",new,"append relocated same ABI definition")
  imports={}
  for owner in S["changed_owner_paths"]:
   local=set(U[owner]["definitions"])
   if owner==oldowner:local.remove(name)
   if owner==newowner:local.add(name)
   present=local|set(U[owner]["imports"]);calls={n.decode()for n in M.CALL.findall(final[owner])};missing=sorted(calls-present)
   if owner!=newowner:need(not missing,"no new import outside resize")
   declarations=[]
   for n in missing:
    need(n in D["definitions"]and n not in local,"exact aggregate import "+n)
    head=D["definitions"][n].split(b"\n",1)[0];decl=re.sub(rb" entry\([^)\n]*\)$",b" external()",head)+b"\n"
    need(decl!=head+b"\n"and decl.endswith(b" external()\n"),"complete external ABI");declarations.append(decl)
   if declarations:
    m=M.HEADER.search(final[owner]);need(m is not None,"import insertion anchor");splice(owner,m.start(),b"",b"".join(declarations),"exact new declarations")
   unit=M.parse_source(final[owner],unit=True)
   for n in missing:need(unit["imports"][n]==D["signatures"][n],"actual import signature "+n)
   for n,sig in U[owner]["imports"].items():need(unit["imports"][n]==sig,"old import retained "+n)
   imports[owner]=dict(added=missing,declarations=[v.decode()for v in declarations])
  oldmanifest=final[H.MR];newmanifest=H.manifest(M,final,"generic_tocopy_nograd_fill_r47_v1")[H.MR]
  replace(H.MR,oldmanifest,newmanifest,"complete manifest")
  ND,NO,NU=H.source_maps(M,final)
  need(ND["signatures"]==D["signatures"]and ND["definitions"].keys()==D["definitions"].keys(),"all aggregate ABIs and definitions")
  need({n for n in D["definitions"]if D["definitions"][n]!=ND["definitions"][n]}==set(rows),"only three bodies")
  expected_owners=dict(O);expected_owners[name]=newowner;need(NO==expected_owners,"only one explicit relocation")
  for owner,unit in NU.items():
   expected=set(U[owner]["definitions"])
   if owner==oldowner:expected.remove(name)
   if owner==newowner:expected.add(name)
   need(set(unit["definitions"])==expected and set(unit["exports"])==expected,"complete unit definitions/exports")
   for n,signature in U[owner]["imports"].items():need(unit["imports"][n]==signature,"all old imports retained")
  need(len(NU[oldowner]["signatures"])==len(U[oldowner]["signatures"])-1,"silu signature decrease")
  expected_changes={H.RT,H.MR,*S["changed_owner_paths"]}
  need({p for p in source if source[p]!=final[p]}==expected_changes,"only five source files changed")
  restored=dict(final)
  for op in reversed(ops):
   path,at=op["path"],op["offset"];a=op["inserted_utf8"].encode();b=op["removed_utf8"].encode()
   need(restored[path][at:at+len(a)]==a,"reverse exact offset "+op["label"]);restored[path]=restored[path][:at]+b+restored[path][at+len(a):]
  need(restored==source,"complete operation-based82 inverse")
  product=dict(before);product["source82"]=final
  second=H.check(M,final,out/"candidate"/"source82"/H.PREFIX)
  for k in("functions","blocks","instructions"):need(second[k]-first[k]==S["expected_delta"][k],"exact source increment "+k)
  need(second["limits"]==first["limits"]==H.LIMITS,"all14 unchanged")
  proof=dict(schema="r47.generic-fill.whole-source-and-clients-inverse.v1",variant=variant,operations=ops,
   groups={group:whole(before[group],product[group],count)for group,_,count in H.GROUPS},
   old_owners=O,new_owners=NO,imports=imports,all82_forward_inverse=True,all28_unchanged=True,
   original_source_gate=first,candidate_source_gate=second,parent_index=I,specification=S)
  raw=enc(proof);packed=zlib.compress(raw,9);decoder=zlib.decompressobj()
  need(decoder.decompress(packed)+decoder.flush()==raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"lossless inverse")
  inverse=write(out/"COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",packed)
  inverse_id=write(out/"INVERSE_IDENTITY.json",enc(dict(compressed=inverse,decoded=pin(raw))));maps={}
  for group,directory,count in H.GROUPS:
   need(len(product[group])==count,"full output membership")
   maps[group]={n:write(out/"candidate"/directory/H.relative(n),v)for n,v in sorted(product[group].items())}
   if group!="source82":
    for n,v in product[group].items():ast.parse(v,filename=group+"/"+n)
   need(H.members(out/"candidate"/directory)==set(product[group]),"no extra candidate files")
  need(H.assembly(base,I)==before and read(index_path)==index_raw,"whole parent unchanged")
  need(read(repo/HELPER,HELPER_PIN)==helper_raw and read(here/"PATCH_SPEC.json",SPEC_PIN)==spec_raw,"fixed helpers unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch")
  counts={k:second[k]for k in("functions","blocks","instructions","external_calls")}
  index=write(out/"STATIC_SOURCE_INDEX.json",enc(dict(schema="r47.generic-tocopy-nograd-fill.source-index.v1",status="PASS_ORIGINAL_SOURCE_CHECKS_ONLY",
   **maps,**counts,unit_count=64,limits=H.LIMITS,parent_index=dict(path=str(index_path),**pin(index_raw)),actual_cold=None,actual_native=None,actual_source=None)))
  report=dict(status="PASS_ORIGINAL_SOURCE_CHECKS_ONLY",variant=variant,index=index,inverse=inverse,inverse_identity=inverse_id,source_gate=second,
   changed_files=sorted(expected_changes),relocation=R,imports=imports,all28_unchanged=True,compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
   actual_cold=None,actual_native=None,original_Torch_qualification=None,full_SOURCE_admission=None,image_bytes_unmeasured=True,
   started_time_ns=started,finished_time_ns=time.time_ns())
  rp=write(out/"REPORT.json",enc(report));hp=write(out/"HANDOFF.json",enc(dict(status=report["status"],index=index,report=rp,inverse=inverse,actual_cold=None,actual_native=None)))
  print(json.dumps(dict(status=report["status"],handoff=hp,index=index,report=rp),sort_keys=True),flush=True);return 0
 except BaseException as e:
  write(out/"FAILURE.json",enc(dict(status="GENERIC_FILL_SOURCE_FAILED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),
    compiler_executed=False,native_executed=False,actual_native=None,started_time_ns=started,finished_time_ns=time.time_ns())));raise
if __name__=="__main__":raise SystemExit(main())
