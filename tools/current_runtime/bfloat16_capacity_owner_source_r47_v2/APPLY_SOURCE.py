"""Exact BF16 source increment composed with the frozen V3 owner relocation; no native."""
import argparse,ast,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
HELPER="tools/current_runtime/combined_cast_half_view_source_r47_v1/COMPOSE_RESTORED_SOURCE.py"
HELPER_PIN={"bytes":28272,"sha256":"e8ef042f17ae92139f15cd23e8600059a695ef80932e281adeb6f2df4f102710"}
SPEC_PIN={"bytes":39117,"sha256":"6144496f4f4861ff95b92d3344aafb57c8390a1e70bcb6cbfac283e1137a623e"}
FIXED_HALF_INDEX="tools/current_runtime/lowrank_half_float8_cast_r47_v1/EXPECTED_SOURCE_INDEX.json"
FIXED_HALF_PIN={"bytes":41179,"sha256":"9727107865e8040f388c5ab149979f3983e7c3510e5a002ebd8ef912702fb62f"}
ORIGINAL_ENTRY="tools/current_runtime/bfloat16_cast_nograd_fill_source_r47_v1/APPLY_SOURCE.py"
ORIGINAL_ENTRY_PIN={"bytes":9882,"sha256":"88118edf518c0af31e7ff5a548c06c1d440e13c4c864d2decbe106be15250b11"}
CAPACITY_SPEC="tools/current_runtime/combined_cast_half_view_capacity_r47_v3/THREE_FUNCTION_CAPACITY_PROJECTION.json"
CAPACITY_PIN={"bytes":70952,"sha256":"cba056fd0b4ebbec5216677eccf88c8a603188cdcd600e047579b16b62f215bd"}
OWNER_BINDING_PIN={"bytes":157865,"sha256":"dda08f84abd8e9d6e7ad2aad76930ae4bce4e4e6391a2fc76a037b5a2f038cff"}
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
def capacity_owner_variant(H,S,v,ov,K,B,actual):
 need(B["schema"]=="r47.bf16-fill-capacity-owner-commutation.v1","exact capacity-owner schema")
 need(B["owner"]==S["owner"] and B["function"]==S["function"] and B["source_variant"]==v["name"]=="CDE_E_preserved","exact owner/function variant")
 need(not ov["import_added"],"existing CDE graph import remains unchanged")
 keys=("original_before","original_after","capacity_before","capacity_after")
 need(set(B["corners"])==set(keys),"complete four owner corners")
 corners={}
 for key in keys:
  row=B["corners"][key];raw=row["whole_utf8"].encode()
  need(H.pin(raw)=={k:row[k]for k in("bytes","sha256")},"complete owner corner "+key);corners[key]=raw
 old=v["whole_before_utf8"].encode();new=v["whole_after_utf8"].encode()
 need(H.pin(old)==v["before"] and H.pin(new)==v["after"],"unchanged complete BF16 function pair")
 need(H.pin(corners["original_before"])==ov["before"] and H.pin(corners["original_after"])==ov["after"],"original whole-owner guards")
 need(H.once(corners["original_before"],old,new,"original BF16 owner")==corners["original_after"],"exact original BF16 owner increment")
 need(actual==corners["capacity_before"] and H.once(actual,old,new,"capacity BF16 owner")==corners["capacity_after"],"exact actual owner increment")
 unit=K["units"][S["owner"]]
 need(H.pin(corners["original_before"])==unit["before"] and H.pin(actual)==unit["after"],"frozen V3 owner transformation")
 steps=unit["steps"];projected=B["projected_capacity_steps"]
 need(len(steps)==len(projected)==7,"exact seven capacity-owner steps")
 def step(raw,e):
  at=e["at"];a=e["before_utf8"].encode();b=e["after_utf8"].encode()
  need(type(at)is int and 0<=at<=len(raw) and H.pin(raw)==e["whole_before"],"exact complete step preimage")
  need(raw[at:at+len(a)]==a and (raw.count(a)==1 if a else at==len(raw)),"unique whole-capacity span")
  result=raw[:at]+b+raw[at+len(a):]
  need(H.pin(result)==e["whole_after"] and result[:at]+a+result[at+len(b):]==raw,"complete step inverse")
  return result
 def reverse(raw,rows):
  for e in reversed(rows):
   at=e["at"];a=e["before_utf8"].encode();b=e["after_utf8"].encode()
   need(H.pin(raw)==e["whole_after"] and raw[at:at+len(b)]==b,"exact reverse state")
   raw=raw[:at]+a+raw[at+len(b):];need(H.pin(raw)==e["whole_before"],"whole reverse state")
  return raw
 left=corners["original_before"];right=corners["original_after"]
 for e,p in zip(steps,projected):
  need(left.count(old)==1 and H.once(left,old,new,"intermediate square")==right,"exact intermediate BF16 state")
  pos=left.index(old);at=e["at"];span=e["before_utf8"].encode()
  if at+len(span)<=pos:expected_at=at
  elif at>=pos+len(old):expected_at=at+len(new)-len(old)
  else:raise ValueError("capacity span overlaps BF16 function")
  need(p["at"]==expected_at and all(p[k]==e[k]for k in("label","before_utf8","after_utf8")),"derived exact capacity offset")
  left=step(left,e);right=step(right,p)
  need(H.once(left,old,new,"after-step square")==right,"whole owner commutation")
 need(left==corners["capacity_before"] and right==corners["capacity_after"],"complete forward owner corners")
 need(reverse(left,steps)==corners["original_before"] and reverse(right,projected)==corners["original_after"],"both complete owner inverses")
 fact=dict(schema="r47.bf16-fill-capacity-owner-fact.v1",owner=S["owner"],original_variant=v["name"],
  corners={key:H.pin(corners[key])for key in keys},capacity_steps=7,complete_owner_forward_inverse=True,
  exact_commuting_square=True,original_BF16_function_edits_unchanged=True,original64_and14_required=True)
 return dict(ov,before=H.pin(left),after=H.pin(right)),fact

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
 original_entry_raw=complete(repo/ORIGINAL_ENTRY,ORIGINAL_ENTRY_PIN)
 capacity_raw=complete(repo/CAPACITY_SPEC,CAPACITY_PIN);K=H.parse(capacity_raw)
 binding_path=Path(__file__).resolve().with_name("OWNER_CAPACITY_COMPOSITION.json")
 binding_raw=complete(binding_path,OWNER_BINDING_PIN);B=H.parse(binding_raw)
 need(B["original_specification"]==SPEC_PIN and B["original_entry"]==ORIGINAL_ENTRY_PIN and B["capacity_specification"]==CAPACITY_PIN,"fixed original and capacity controls")
 need(K["schema"]=="r47.exact-three-whole-function-capacity-projection.v1","exact capacity projection")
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
  owner_composition=None
  if H.pin(src[owner])!=ov["before"]:
   ov,owner_composition=capacity_owner_variant(H,S,v,ov,K,B,src[owner])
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
   "function_specification":S,"owner_capacity_composition":owner_composition,"owner_capacity_contract":B if owner_composition else None,"all82_inverse":True,"all28_clients_unchanged":True,"complete_parent_index":I,"input_paths":{"index":str(indexpath),"base_assembly":str(base)}}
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
  need(complete(repo/ORIGINAL_ENTRY,ORIGINAL_ENTRY_PIN)==original_entry_raw and complete(repo/CAPACITY_SPEC,CAPACITY_PIN)==capacity_raw and complete(binding_path,OWNER_BINDING_PIN)==binding_raw,"all capacity controls unchanged")
  counts={k:ND[k]for k in("functions","blocks","instructions")};counts.update(external_calls=second["external_calls"],unit_count=64)
  ix=H.write(out/"STATIC_SOURCE_INDEX.json",H.enc(dict(schema="r47.bf16-cast-nograd-fill-source.v1",status="PASS_ORIGINAL_SOURCE_GATES_ONLY",**maps,**counts,limits=H.LIMITS,actual_cold=None,actual_native=None,actual_full_SOURCE=None)))
  rp=H.write(out/"REPORT.json",H.enc(dict(status="PASS_EXACT_BF16_FILL_SOURCE_ONLY",index=ix,original_parent_gate=first,original64_source_gate=second,
   source_variant=v["name"],owner_capacity_composition=owner_composition,owner_capacity_contract=dict(path=str(binding_path),**OWNER_BINDING_PIN),changed_functions=[name],changed_source_members=changed,all28_clients_unchanged=True,inverse=inverse,inverse_identity=identity,metrics=metrics_pin,
   source_index_input=dict(path=str(indexpath),**pin(indexraw)),spec_input=dict(path=str(specpath),**pin(specraw)),helper=dict(path=str(repo/HELPER),**HELPER_PIN),
   compiler_executed=False,native_executed=False,original318_qualification=None,image_size_unmeasured=True,started_ns=start,finished_ns=time.time_ns())))
  hp=H.write(out/"HANDOFF.json",H.enc(dict(index=ix,report=rp,inverse=inverse)))
  print(json.dumps(dict(status="PASS_EXACT_BF16_FILL_SOURCE_ONLY",handoff=hp,index=ix,report=rp),sort_keys=True),flush=True);return 0
 except BaseException as e:
  H.write(out/"FAILURE.json",H.enc(dict(status="BF16_FILL_SOURCE_FAILED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),compiler_executed=False,native_executed=False)))
  raise
if __name__=="__main__":raise SystemExit(main())
