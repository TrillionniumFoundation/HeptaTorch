"""Prepare unqualified complete110 inputs; retain old SOURCE/native evidence."""
import ast,copy,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0
      and type(r["sha256"])is str and len(r["sha256"])==64 and all(c in "0123456789abcdef"for c in r["sha256"]),"exact whole row")
 p=PurePosixPath(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts,"normalized absolute input")
 return r
def relative(n):
 p=PurePosixPath(n);need(type(n)is str and not p.is_absolute()and str(p)==n and ".."not in p.parts and n not in(".",""),"normalized relative member")
 return n
def metadata_inverse(before,after):
 a,b=parse(before),parse(after);changes=[]
 def walk(x,y,p):
  if type(x)is dict and type(y)is dict and set(x)==set(y):
   for k in sorted(x):walk(x[k],y[k],p+[k])
  elif x!=y:changes.append(dict(path=p,before=x,after=y))
 walk(a,b,[])
 def apply(v,edits,forward):
  v=copy.deepcopy(v)
  for e in edits:
   p=e["path"];old,new=(e["before"],e["after"])if forward else(e["after"],e["before"])
   if not p:need(v==old,"entire metadata old value");v=copy.deepcopy(new);continue
   cursor=v
   for k in p[:-1]:cursor=cursor[k]
   need(cursor[p[-1]]==old,"complete metadata old value");cursor[p[-1]]=copy.deepcopy(new)
  return v
 need(encoded(a)==before and encoded(b)==after,"canonical complete metadata endpoints")
 need(encoded(apply(a,changes,True))==after and encoded(apply(b,list(reversed(changes)),False))==before,"whole metadata forward and inverse")
 return dict(schema="r54.matching-inspection.complete-metadata-inverse.v1",before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=changes,whole_forward_equal=True,whole_reverse_equal=True)
def derive(read,packet):
 need(type(packet)is dict and set(packet)=={"request","patch_inverse_utf8","patch_manifest_utf8"},"complete materialization packet")
 q=packet["request"];need(q==FROZEN,"one immutable prepared input request")
 patch_raw=packet["patch_inverse_utf8"].encode();manifest_raw=packet["patch_manifest_utf8"].encode()
 need(pin(patch_raw)==q["patch_inverse"]and pin(manifest_raw)==q["patch_manifest"],"entire frozen patch and fourteen-member manifest")
 patch=parse(patch_raw);manifest=parse(manifest_raw);original=patch["original_utf8"].encode();candidate=patch["candidate_utf8"].encode()
 need(pin(original)==patch["original"]and pin(candidate)==patch["candidate"],"entire original client inverse endpoints")
 normalized=dict(before=dict(**pin(original),whole_utf8=original.decode()),after=dict(**pin(candidate),whole_utf8=candidate.decode()),edits=[]);cursor=original
 for step in patch["ordered_whole_source_steps"]:
  a,b=step["before"].encode(),step["after"].encode();need(cursor.count(a)==1 and pin(cursor)==step["input"],"complete original ordered client edit")
  at=cursor.index(a);normalized["edits"].append(dict(before=step["before"],after=step["after"],offset=at,whole_before=step["input"],whole_after=step["output"]))
  cursor=cursor[:at]+b+cursor[at+len(a):];need(pin(cursor)==step["output"],"whole client edit output")
 need(cursor==candidate,"entire candidate reconstructed from original client")
 inv=inverse(normalized,candidate);need(inv["edits"]==4 and inv["before"]==q["original_tensor"]and inv["after"]==q["candidate_tensor"],"only the four exact production source edits")
 need(manifest["status"]=="PREPARED_ONLY_UNQUALIFIED"and manifest["whole_inverse_replayed"]is True
      and manifest["added_definitions"]==["_graph_inspection_preserves_owners"]and manifest["changed_original_methods"]==["_observed","request","_graph_probe"],"same narrow client derivation")
 need(all(manifest[k]is None for k in("full_SOURCE_qualification","original3043_qualification","original32_qualification"))
      and manifest["native_execution"]is False and manifest["H_execution"]is False,"no imported client qualification")
 seen={};reads=[]
 def take(e):
  row(e);b=read(e);need(type(b)is bytes and pin(b)==ident(e),"entire immutable materialization input")
  need(e["path"]not in seen or seen[e["path"]]==e,"one whole identity per input path")
  seen[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(b)));return b
 old_raw=take(q["source_index"]);origin_raw=take(q["origin_index"]);old_map_raw=take(q["member_map"])
 old=parse(old_raw);origin=parse(origin_raw);old_map=parse(old_map_raw)
 need(set(old)==set(origin)==set(q["index_keys"]),"entire original canonical sixteen-field schemas")
 need(old["original_index"]==q["origin_index"]and old_map["original_source_index"]==q["source_index"]
      and old_map["original_origin_index"]==q["origin_index"],"whole original source chain")
 need(old["limits"]==origin["limits"]==q["limits"]and {k:old[k]for k in q["counts"]}==q["counts"],"all fourteen limits and complete original HIA counts")
 need(all(old[k]is None and origin[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"original input indexes are not execution reports")
 files={};now={g:{}for g,d,c in GROUPS};relation=[];asts=[];original_client=[];new_client=[]
 out=q["output"]
 def emit(name,b):
  relative(name);need(type(b)is bytes and name not in files,"one immutable output member")
  files[name]=b;return dict(path=out+"/"+name,**pin(b))
 for g,d,count in GROUPS:
  need(type(old[g])is dict and len(old[g])==count and old[g]==origin[g],"complete equal original index group")
  for n,e in sorted(old[g].items()):
   relative(n);before=take(e);after=candidate if(g,n)==("client14","heptatorch/_tensor.py")else before
   if(g,n)==("client14","heptatorch/_tensor.py"):need(before==original,"actual original tensor equals full inverse before")
   r=emit("candidate/"+d+"/"+n,after);now[g][n]=r
   relation.append(dict(group=g,name=n,before=e,after=r,byte_equal=before==after))
   if g=="client14":original_client.append(dict(path=n,**pin(before)));new_client.append(dict(path=n,**pin(after)))
   if n.endswith(".py"):ast.parse(after,filename=r["path"]);compile(after,r["path"],"exec");asts.append(r)
 need(len(relation)==110 and sum(r["before"]["bytes"]for r in relation)==32993978
      and sum(r["after"]["bytes"]for r in relation)==32996973,"complete original and candidate byte populations")
 need([(r["group"],r["name"])for r in relation if not r["byte_equal"]]==[("client14","heptatorch/_tensor.py")],"exactly one changed source member and109 equal")
 need(original_client==manifest["original_files"]and new_client==manifest["candidate_files"],"all14 complete original/candidate identities")
 patch_row=emit("CLIENT_PATCH_WHOLE_INVERSE.json",patch_raw);manifest_row=emit("MATCHING_CLIENT_CANDIDATE.json",manifest_raw)
 derivation=dict(schema="r54.matching-inspection.complete110-derivation.v1",status="COMPLETE110_INPUT_DERIVATION_ONLY",original_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},members=relation,patch_inverse=patch_row,patch_manifest=manifest_row,all110_original_bytes_checked=True,unchanged109=True,source82_byte_equal=True,canonical_client14_byte_equal=True,matching_other13_byte_equal=True,original_hia_counts=q["counts"],original_limits=q["limits"],native_target=q["native"],native_target_whole_read=False,native_executed=False,full_SOURCE_admission=None,full3043_qualification=None)
 derivation_row=emit("COMPLETE110_DERIVATION.json",encoded(derivation))
 new_origin=copy.deepcopy(origin);new_origin.update(now)
 new_origin.update(schema="r54.matching-inspection.complete110-origin-input-index.v1",original_index=q["source_index"],parent_index=q["source_index"],composition=derivation_row)
 new_origin_raw=encoded(new_origin);new_origin_row=emit("ORIGIN_SOURCE_INDEX.prepared.json",new_origin_raw)
 new=copy.deepcopy(old);new.update(now)
 new.update(schema="r54.matching-inspection.complete110-input-index.v1",original_index=new_origin_row,parent_index=q["source_index"],composition=derivation_row)
 new_raw=encoded(new);new_row=emit("SOURCE_INDEX.prepared.json",new_raw)
 mapping=dict(schema="r54.matching-inspection.complete110-path-and-byte-relation.v1",original_source_index=q["source_index"],original_origin_index=q["origin_index"],original_member_map=q["member_map"],source_index=new_row,origin_index=new_origin_row,candidate=out+"/candidate",members=relation,member_counts={g:c for g,d,c in GROUPS},whole_derivation=derivation_row,normalization_preserves_all110_member_bytes=False,unchanged_members=109,changed_members=1,full_SOURCE_admission=None,actual_native=None)
 map_raw=encoded(mapping);map_row=emit("MEMBER_PATH_MAP.prepared.json",map_raw)
 inverses={}
 for name,a,b in(("SOURCE_INDEX",old_raw,new_raw),("ORIGIN_SOURCE_INDEX",origin_raw,new_origin_raw),("MEMBER_PATH_MAP",old_map_raw,map_raw)):
  inverses[name]=emit(name+"_WHOLE_METADATA_INVERSE.json",encoded(metadata_inverse(a,b)))
 for p in sorted(seen):take(seen[p])
 admission=dict(schema="r54.matching-inspection.source-cold-continuation.unbound.v1",ready=False,current_endpoint=dict(source_index=new_row,original_index=new_origin_row,member_path_map=map_row),prior_endpoint={k:q[k]for k in("source_index","origin_index","member_map")},physical_relation=derivation_row,patch_inverse=patch_row,native_target=q["native"],original_SOURCE_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),original32_resource=dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648),original3043=q["original3043"],HIA_effects_gate=None,full_SOURCE_actual=None,current_cold_binding=None,original32_actual=None,client_factory_request=None,original3043_actual=None,prior_qualification_inherited=False)
 admission_row=emit("SOURCE_COLD_CONTINUATION.unbound.json",encoded(admission))
 proof=dict(schema="r54.matching-inspection.source110-input-derivation-proof.v1",status="PASS_COMPLETE110_PREPARED_INPUT_BYTES_ONLY",request=q,source_index=new_row,origin_index=new_origin_row,member_path_map=map_row,derivation=derivation_row,metadata_inverses=inverses,client_inverse=inv,unbound_continuation=admission_row,source_members=110,unchanged_members=109,whole_input_rows=[seen[p]for p in sorted(seen)],ordered_whole_reads=reads,whole_reads=len(reads),python_syntax_rows=asts,source_compiler_linker_native_executed=False,models_executed=False,HIA_effects_gate_closed=False,full_SOURCE_admission=None,full3043_qualification=None,full_PyTorch_qualification=None)
 return files,proof
class Reader:
 def __init__(self):self.rows={};self.records=[]
 def read(self,e):
  row(e);p=ordinary(e["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  try:
   a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link original input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
   z=os.fstat(fd);c=p.lstat();keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
   need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in keys)and pin(b)==ident(e),"stable whole original input")
  finally:os.close(fd)
  need(e["path"]not in self.rows or self.rows[e["path"]]==e,"stable input identity")
  self.rows[e["path"]]=e;self.records.append(dict(input=e,version={k:getattr(a,k)for k in keys},result=pin(b)));return b
 def finish(self):
  for e in [self.rows[p]for p in sorted(self.rows)]:self.read(e)
def write(staging,name,b):
 p=staging/relative(name);ordinary(p);p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"entire newly written member")
 fsync_dir(p.parent)
def publish(staging,target):
 import ctypes
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
 need(rename(-100,os.fsencode(staging),-100,os.fsencode(target),1)==0,"atomic directory RENAME_NOREPLACE; staging retained on failure")
 fsync_dir(target.parent)
def closed_tree(root,expected):
 ordinary(root);need(root.is_dir(),"real complete source directory");found=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlinked source inventory")
  if p.is_file():need(p.lstat().st_nlink==1,"single-link source inventory");found.append(p.relative_to(root).as_posix())
  else:need(p.is_dir(),"only files and directories in source inventory")
 need(sorted(found)==sorted(expected),"closed entire110 source membership")
 return sorted(found)
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized materialization")
 raw=sys.stdin.buffer.read(1048577);need(pin(raw)==PACKET_PIN,"entire frozen packet below original one MiB bound")
 packet=parse(raw);R=Reader();files,proof=derive(R.read,packet)
 original_root=Path(FROZEN["source_index"]["path"]).parent/"candidate"
 original_members=[str(Path(r["path"]).relative_to(original_root))for r in proof["whole_input_rows"]if str(r["path"]).startswith(str(original_root)+"/")]
 need(len(original_members)==110,"all113 inputs contain exact110 original members")
 original_inventory=closed_tree(original_root,original_members)
 parent=ordinary(FROZEN["parent"]);target=ordinary(FROZEN["output"]);staging=ordinary(FROZEN["staging"])
 need(parent.is_dir()and target.parent==staging.parent==parent and not os.path.lexists(target)and not os.path.lexists(staging),"two fresh fixed names under original parent")
 need(set(files)==set(EXPECTED_OUTPUTS)and all(pin(b)==EXPECTED_OUTPUTS[n]for n,b in files.items()),"complete frozen output population and exact bytes before creation")
 staging.mkdir(mode=0o700);fsync_dir(parent)
 try:
  for n,b in sorted(files.items()):write(staging,n,b)
  R.finish()
  need(closed_tree(original_root,original_members)==original_inventory,"unchanged complete original source directory")
  need({p.relative_to(staging).as_posix()for p in staging.rglob("*")if p.is_file()}==set(files),"complete exact staging membership")
  for n,b in sorted(files.items()):need((staging/n).read_bytes()==b,"whole prepublication candidate readback")
  report=dict(proof,materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),runtime_input_readback=R.records,all_outputs_whole_readback=True,output_rows={n:dict(path=str(target/n),**pin(b))for n,b in sorted(files.items())})
  rr=encoded(report);write(staging,"REPORT.json",rr);write(staging,"REQUEST.original.json",raw)
  handoff=encoded(dict(schema="r54.matching-inspection.complete110-materialization-handoff.v1",status=proof["status"],report=dict(path=str(target/"REPORT.json"),**pin(rr)),source_index=proof["source_index"],continuation=proof["unbound_continuation"],ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None))
  write(staging,"HANDOFF.json",handoff)
  closed_tree(staging,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
  for directory in sorted((p for p in staging.rglob("*")if p.is_dir()),key=lambda p:len(p.parts),reverse=True):fsync_dir(directory)
  fsync_dir(staging);publish(staging,target);signal.alarm(0)
  print(json.dumps(dict(status=proof["status"],report=dict(path=str(target/"REPORT.json"),**pin(rr)),handoff=dict(path=str(target/"HANDOFF.json"),**pin(handoff)),source_members=110,changed_members=1,full_SOURCE_admission=None),sort_keys=True),flush=True)
 except BaseException as error:
  signal.alarm(0)
  if staging.is_dir()and not os.path.lexists(staging/"FAILURE.json"):
   try:write(staging,"FAILURE.json",encoded(dict(status="FAIL_NOT_PUBLISHED",error_type=type(error).__name__,error=str(error),original_inputs_untouched=True,staging_retained=True)));fsync_dir(staging)
   except BaseException:pass
  raise
if __name__=="__main__":main()
