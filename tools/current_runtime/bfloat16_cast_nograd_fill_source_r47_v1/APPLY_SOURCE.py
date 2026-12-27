"""Exact source-only BF16 ToCopy no_grad fill admission. No compiler/native."""
import argparse,ast,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
HELPER="tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py"
HELPER_PIN={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
SPEC_PIN={"bytes":39117,"sha256":"6144496f4f4861ff95b92d3344aafb57c8390a1e70bcb6cbfac283e1137a623e"}
FIXED_HALF_INDEX="tools/current_runtime/lowrank_half_float8_cast_r47_v1/EXPECTED_SOURCE_INDEX.json"
FIXED_HALF_PIN={"bytes":41179,"sha256":"9727107865e8040f388c5ab149979f3983e7c3510e5a002ebd8ef912702fb62f"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def complete(p,expected=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute non-symlink file")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular file");b=f.read();z=os.fstat(f.fileno())
 c=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),"stable complete file")
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"complete file identity "+str(p))
 return b
def module(name,b,path):
 ast.parse(b);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec"),m.__dict__);return m
def audit(event,args):
 if event.startswith(("subprocess.","socket."))or event in("os.system","os.fork","os.forkpty","os.exec","os.posix_spawn","os.posix_spawnp","pty.spawn"):
  raise RuntimeError("source-only operation forbids process or network execution")
def main():
 p=argparse.ArgumentParser();p.add_argument("--repository",type=Path,required=True);p.add_argument("--base-assembly",type=Path,required=True)
 p.add_argument("--output",type=Path,required=True);p.add_argument("--base-index",type=Path)
 p.add_argument("--spec",type=Path,default=Path(__file__).resolve().with_name("PATCH_SPEC.json"));a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B without optimization")
 repo=a.repository.absolute();base=a.base_assembly.absolute();out=a.output.absolute();specpath=a.spec.absolute()
 for x in(repo,base,out,specpath):need(not any(y.is_symlink()for y in(x,*x.parents)),"no symlink input/output")
 need(base.is_dir()and repo.is_dir()and not out.exists(),"existing base and fresh output")
 need(out!=base and base not in out.parents and out not in base.parents and out!=repo and repo not in out.parents,"output outside repository and base")
 helperraw=complete(repo/HELPER,HELPER_PIN);H=module("_bf16_fill_exact_shared",helperraw,repo/HELPER)
 specraw=complete(specpath,SPEC_PIN);S=H.parse(specraw)
 need(S["schema"]=="heptatorch.bfloat16-cast-nograd-fill-exact-source-increment.r47.v1","exact specification schema")
 indexpath=(repo/FIXED_HALF_INDEX)if a.base_index is None else a.base_index.absolute()
 indexraw=complete(indexpath,FIXED_HALF_PIN if a.base_index is None else None);I=H.parse(indexraw)
 need(I["limits"]==H.LIMITS==S["limits"],"all14 limits remain exact")
 before=H.assembly(base,I);src=before["source82"];need(H.pin(src[H.BP])==H.BUILDER,"restored original18797 builder")
 M=module("_bf16_fill_original_builder",src[H.BP],base/"source82"/H.BP)
 out.mkdir(parents=True,exist_ok=False);start=time.time_ns();sys.addaudithook(audit)
 try:
  first=H.check(M,src,base/"source82"/H.PREFIX);D,owners,units=H.source_maps(M,src);name=S["function"];owner=S["owner"]
  need(owners[name]==owner,"exact owner")
  variants=[v for v in S["variants"]if H.pin(D["definitions"][name])==v["before"]]
  need(len(variants)==1,"one complete function preimage");v=variants[0]
  ov=next(x for x in S["owner_variants"]if x["name"]==v["name"])
  need(H.pin(src[owner])==ov["before"],"complete owner preimage")
  old=v["whole_before_utf8"].encode();new=v["whole_after_utf8"].encode()
  need(D["definitions"][name]==old and H.pin(new)==v["after"],"complete old/new bodies")
  need(H.edits(old,S["edits"],"BF16 exact spans")==new,"whole function edits and inverse")
  need(H.pin(D["definitions"]["normalization_cast_graph_r46_v1"])==S["required_graph"],"existing complete graph traversal")
  need(H.pin(D["definitions"]["normalization_cast_dense_header_r46_v1"])==S["required_half18_dense_header"],"complete half18 dense/Owner header")
  localpin=H.pin(D["definitions"]["normalization_cast_local_r46_v1"])
  need(localpin in S["allowed_local_pins"],"exact half18 or half18+retired local")
  for fn,e in S["downstream"].items():
   need(H.pin(D["definitions"][fn])=={k:e[k]for k in("bytes","sha256")},"unchanged actual converter/write/version body "+fn)
  final=dict(src)
  for path in(H.RT,owner):final[path]=H.once(final[path],old,new,"aggregate and owner body")
  decl=S["new_import"].encode();added=False
  if ov["import_added"]:
   need("normalization_cast_graph_r46_v1"not in units[owner]["signatures"],"new exact graph import")
   m=M.HEADER.search(final[owner]);need(m is not None,"first declaration")
   first_import_offset=m.start();final[owner]=final[owner][:first_import_offset]+decl+final[owner][first_import_offset:];added=True
  else:
   need(units[owner]["imports"]["normalization_cast_graph_r46_v1"]==D["signatures"]["normalization_cast_graph_r46_v1"],"existing complete E import")
  need(H.pin(final[owner])==ov["after"],"complete owner after identity")
  final=H.manifest(M,final,"bfloat16_cast_nograd_fill_r47_v1");ND,NO,NU=H.source_maps(M,final)
  need(set(ND["definitions"])==set(D["definitions"])and ND["signatures"]==D["signatures"],"all existing definitions and ABIs")
  need([n for n in D["definitions"]if D["definitions"][n]!=ND["definitions"][n]]==[name],"only one changed function")
  changed=sorted(p for p in src if src[p]!=final[p]);need(changed==sorted([H.RT,H.MR,owner]),"only aggregate owner manifest change")
  reverse=dict(final);reverse[H.MR]=src[H.MR]
  if added:
   need(reverse[owner].count(decl)==1,"one added import to remove");reverse[owner]=reverse[owner].replace(decl,b"",1)
   need(reverse[owner][:first_import_offset]+decl+reverse[owner][first_import_offset:]==final[owner],"exact import removal inverse")
  for path in(H.RT,owner):reverse[path]=H.once(reverse[path],new,old,"whole source inverse")
  need(reverse==src,"all82 source files inverse")
  metrics={p:dict(bytes=len(final[p]),signatures=len(u["signatures"]),blocks=u["blocks"],instructions=u["instructions"])for p,u in NU.items()}
  metrics_pin=H.write(out/"PRE_GATE_UNIT_METRICS.json",H.enc(metrics))
  proof={"schema":"r47.bf16-fill-complete82-inverse.v1","source82":{p:dict(before=H.pin(src[p]),after=H.pin(final[p]),**({"whole_before_utf8":src[p].decode(),"whole_after_utf8":final[p].decode()}if src[p]!=final[p]else{}))for p in src},
   "function_specification":S,"all82_inverse":True,"all28_clients_unchanged":True,"complete_parent_index":I,"input_paths":{"index":str(indexpath),"base_assembly":str(base)}}
  raw=H.enc(proof);packed=zlib.compress(raw,9);dz=zlib.decompressobj()
  need(dz.decompress(packed)+dz.flush()==raw and dz.eof and not dz.unused_data,"lossless full inverse")
  inverse=H.write(out/"COMPLETE_SOURCE82_INVERSE.json.zlib",packed);identity=H.write(out/"INVERSE_IDENTITY.json",H.enc(dict(file=inverse,decoded=H.pin(raw))))
  product={"source82":final,"client14":before["client14"],"canonical_client14":before["canonical_client14"]};maps={}
  for group,directory,count in H.GROUPS:
   need(len(product[group])==count,"original complete membership")
   maps[group]={n:H.write(out/"candidate"/directory/H.relative(n),b)for n,b in product[group].items()}
  second=H.check(M,final,out/"candidate/source82"/H.PREFIX)
  need(second["functions"]==first["functions"]and second["blocks"]==first["blocks"]+2 and second["instructions"]==first["instructions"]+17,"exact two-block/seventeen-instruction increment")
  need(second["external_calls"]==first["external_calls"]+1,"one complete graph validation call")
  need(H.assembly(base,I)==before and complete(indexpath)==indexraw and complete(specpath)==specraw and complete(repo/HELPER,HELPER_PIN)==helperraw,"all parents and controls unchanged")
  counts={k:ND[k]for k in("functions","blocks","instructions")};counts.update(external_calls=second["external_calls"],unit_count=64)
  ix=H.write(out/"STATIC_SOURCE_INDEX.json",H.enc(dict(schema="r47.bf16-cast-nograd-fill-source.v1",status="PASS_ORIGINAL_SOURCE_GATES_ONLY",**maps,**counts,limits=H.LIMITS,actual_cold=None,actual_native=None,actual_full_SOURCE=None)))
  rp=H.write(out/"REPORT.json",H.enc(dict(status="PASS_EXACT_BF16_FILL_SOURCE_ONLY",index=ix,original_parent_gate=first,original64_source_gate=second,
   source_variant=v["name"],changed_functions=[name],changed_source_members=changed,all28_clients_unchanged=True,inverse=inverse,inverse_identity=identity,metrics=metrics_pin,
   source_index_input=dict(path=str(indexpath),**pin(indexraw)),spec_input=dict(path=str(specpath),**pin(specraw)),helper=dict(path=str(repo/HELPER),**HELPER_PIN),
   compiler_executed=False,native_executed=False,original318_qualification=None,image_size_unmeasured=True,started_ns=start,finished_ns=time.time_ns())))
  hp=H.write(out/"HANDOFF.json",H.enc(dict(index=ix,report=rp,inverse=inverse)))
  print(json.dumps(dict(status="PASS_EXACT_BF16_FILL_SOURCE_ONLY",handoff=hp,index=ix,report=rp),sort_keys=True),flush=True);return 0
 except BaseException as e:
  H.write(out/"FAILURE.json",H.enc(dict(status="BF16_FILL_SOURCE_FAILED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_executed=False,native_executed=False)))
  raise
if __name__=="__main__":raise SystemExit(main())
