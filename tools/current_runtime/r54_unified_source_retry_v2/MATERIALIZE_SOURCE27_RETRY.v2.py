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

FROZEN=json.loads('{"schema":"r54.matching-inspection.complete110-materialization-request.v1","parent":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1","output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1","staging":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-matching-inspection-source110-v1.staging","source_index":{"bytes":41463,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json","sha256":"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672"},"origin_index":{"bytes":41460,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json","sha256":"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e"},"member_map":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json","bytes":96385,"sha256":"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d"},"patch_inverse":{"bytes":418678,"sha256":"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},"patch_manifest":{"bytes":6115,"sha256":"a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b"},"original_tensor":{"bytes":196346,"sha256":"48347eabb21713742b59a20d36c93fce0cb24964ad8465580c29e6765f3f3fa8"},"candidate_tensor":{"bytes":199341,"sha256":"71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"},"index_keys":["actual_native","blocks","canonical_client14","client14","composition","external_calls","full_SOURCE_admission","functions","instructions","limits","original_index","parent_index","qualification","schema","source82","unit_count"],"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"counts":{"functions":4470,"blocks":44361,"instructions":211340,"external_calls":26478,"unit_count":64},"native":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch","bytes":16773120,"sha256":"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef"},"original3043":{"cases_per_client":3043,"batches_per_client":24,"batch_size":128,"last_batch":99,"native_and_replay_children_per_client":48,"prefix_seconds":600,"prefix_memory_max_bytes":4294967296,"native_seconds":1200,"native_memory_max_bytes":4294967296,"capture_seconds":30,"replay_seconds":10,"all_owner_captures_required":true,"all_comparison_predicates_retained":true}}')
PACKET_PIN={'bytes': 446947, 'sha256': '8f1deebd46d12a3c57a21fb7f081f4c8bc824c58be4a520aeb76477d95b5c84b'}
EXPECTED_OUTPUTS=json.loads('{"CLIENT_PATCH_WHOLE_INVERSE.json":{"bytes":418678,"sha256":"fa62ed8acaa9730dc5a88d5a12a10e19f0522cf109c41a0039bf49656e50460f"},"COMPLETE110_DERIVATION.json":{"bytes":90642,"sha256":"82d83fc199dc49b36de20185233640c8ccd916838d948e0d42b8de288d93ad96"},"MATCHING_CLIENT_CANDIDATE.json":{"bytes":6115,"sha256":"a596abdf71816b504a67a1442c7769fe844cbd3fd130b77103df7cd9ec80353b"},"MEMBER_PATH_MAP.prepared.json":{"bytes":90130,"sha256":"26361323c57c4b6111d17174ddae686e19b542d5e9f0a034436e72faa9ab8e4d"},"MEMBER_PATH_MAP_WHOLE_METADATA_INVERSE.json":{"bytes":405863,"sha256":"248489a9f61b9945672600879a106a3014aaecda1a963b218851caadd4c8e112"},"ORIGIN_SOURCE_INDEX.prepared.json":{"bytes":42147,"sha256":"d64fe938807288533dd238c32d2e4e7b81a08f23bd942fa1f1b0a2c210766fc3"},"ORIGIN_SOURCE_INDEX_WHOLE_METADATA_INVERSE.json":{"bytes":149036,"sha256":"038f4bf49ad29bc24a16051854a0899f0f26fd5a53bcf889824603195992fa2c"},"SOURCE_COLD_CONTINUATION.unbound.json":{"bytes":3662,"sha256":"43fdaefb7b00d1cde32b3aabd164f45d0ca33fd262db55beb8480bcf31b0bb71"},"SOURCE_INDEX.prepared.json":{"bytes":42152,"sha256":"8a60cb3b905d62d7540d62e9cfbc815c3b170f40a741fc2236b8a7c1aa65d4dc"},"SOURCE_INDEX_WHOLE_METADATA_INVERSE.json":{"bytes":149052,"sha256":"856180e2f95c2742a37d16d6bc0d8775ad1c87bfc6295230ffda4117750f3635"},"candidate/canonical-client14/heptatorch/__init__.py":{"bytes":2952,"sha256":"e824b971ff78f0b01c7e29bacb84bb0ec38a6095ed8860c735c7d62483920c1f"},"candidate/canonical-client14/heptatorch/_functional.py":{"bytes":23437,"sha256":"331ccf506a09d19de689efecf0ea6e2556d8b6eb99e205050aadf2ec6f5094d0"},"candidate/canonical-client14/heptatorch/_functional_binary.py":{"bytes":4969,"sha256":"9ebe2511bca9edc22bfbed70279145ca39aa1074e8210a78736d3a33d3678833"},"candidate/canonical-client14/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/canonical-client14/heptatorch/_functional_ops.py":{"bytes":2387,"sha256":"a7f2b80d6fb6c6ac255b4e3d84eb2de563cc0f0a2885ce369840ae387a60610e"},"candidate/canonical-client14/heptatorch/_functional_partition.py":{"bytes":6616,"sha256":"52b75ba0fb26db5b5ec713302f127e5e2fa83d4fa9f76b236385f3e9b4c3df53"},"candidate/canonical-client14/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/canonical-client14/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/canonical-client14/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/canonical-client14/heptatorch/_native.py":{"bytes":18554,"sha256":"9e66ae789fc3ced02db2df440791722b34cd6b8b1019d48de8e9f10cb866a1fe"},"candidate/canonical-client14/heptatorch/_rankn.py":{"bytes":6595,"sha256":"e816ec5bc547e2cf0fc4e145c6d2c27f8e8c353fa06848945394f956e5ef7630"},"candidate/canonical-client14/heptatorch/_tensor.py":{"bytes":144255,"sha256":"5480278d302e9da620b98a2591d6d33a3cdda94cc155dd1aac7e38fb428bdd87"},"candidate/canonical-client14/heptatorch/nn.py":{"bytes":63936,"sha256":"d1b4f455ab4353ddbcaf395eb0c61ab7ccd37759b520544e52f9ecbe8f4d8c47"},"candidate/canonical-client14/heptatorch/optim.py":{"bytes":40904,"sha256":"9a2dcc67e973fbf9e4da252f8ba987931b68f0c7a98f350aaa796b9b379f18ca"},"candidate/client14/heptatorch/__init__.py":{"bytes":3133,"sha256":"c6ce783c5682a95c8242123d61b943da3fd5523e564659b5808995088ba1dbb6"},"candidate/client14/heptatorch/_functional.py":{"bytes":57526,"sha256":"b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"},"candidate/client14/heptatorch/_functional_binary.py":{"bytes":7180,"sha256":"4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed"},"candidate/client14/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/client14/heptatorch/_functional_ops.py":{"bytes":2411,"sha256":"4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1"},"candidate/client14/heptatorch/_functional_partition.py":{"bytes":9086,"sha256":"82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"},"candidate/client14/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/client14/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/client14/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/client14/heptatorch/_native.py":{"bytes":18709,"sha256":"4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026"},"candidate/client14/heptatorch/_rankn.py":{"bytes":6812,"sha256":"8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"},"candidate/client14/heptatorch/_tensor.py":{"bytes":199341,"sha256":"71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d"},"candidate/client14/heptatorch/nn.py":{"bytes":90407,"sha256":"6a285a974788b705847b8ef38465a5194a38e4195b3d07617ee69f9f337a4777"},"candidate/client14/heptatorch/optim.py":{"bytes":40904,"sha256":"9a2dcc67e973fbf9e4da252f8ba987931b68f0c7a98f350aaa796b9b379f18ca"},"candidate/source82/CLIENT_INPUTS.json":{"bytes":1649,"sha256":"e9bf5ed0b194d750fa9114e96cc3cf22e51e22aa77c1d59d788f4cf17b19c777"},"candidate/source82/client/heptatorch/__init__.py":{"bytes":2299,"sha256":"2ebe02d082e2f1d76424b258a44df6da2c0344d7af2f3e5e5b8f0aa200c51dd8"},"candidate/source82/client/heptatorch/_functional.py":{"bytes":23714,"sha256":"45d07233f7707ecef4d3a27b78ad33ef84126ea5026c0f4bd59c4ad462211708"},"candidate/source82/client/heptatorch/_functional_binary.py":{"bytes":7133,"sha256":"794827aa111fa932f48210f18fb82828744ff52bfbee166db720e64ce52136ff"},"candidate/source82/client/heptatorch/_functional_complex.py":{"bytes":268,"sha256":"141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"},"candidate/source82/client/heptatorch/_functional_ops.py":{"bytes":2265,"sha256":"fef6bbed2d2817d3fe29ce49a82a3bc33b4c364055e0dd6787e2bb3eb88728ea"},"candidate/source82/client/heptatorch/_functional_selection.py":{"bytes":733,"sha256":"726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"},"candidate/source82/client/heptatorch/_grad_mode.py":{"bytes":3980,"sha256":"a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"},"candidate/source82/client/heptatorch/_hooks.py":{"bytes":1834,"sha256":"65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"},"candidate/source82/client/heptatorch/_native.py":{"bytes":18703,"sha256":"ce15c2ea99a847073e6b3d9cc8e65c1daee95043403c83298591c3149ea00b2b"},"candidate/source82/client/heptatorch/_rankn.py":{"bytes":6554,"sha256":"4de2c21e65e7da1b2250c93378e7f784a6f8419cf447d48e17e8e6f2865ff158"},"candidate/source82/client/heptatorch/_tensor.py":{"bytes":89189,"sha256":"96f66d1da824872739d1c97bfc14fc50d773f13db5814aac34792841c664414a"},"candidate/source82/client/heptatorch/nn.py":{"bytes":63936,"sha256":"d1b4f455ab4353ddbcaf395eb0c61ab7ccd37759b520544e52f9ecbe8f4d8c47"},"candidate/source82/client/heptatorch/optim.py":{"bytes":12637,"sha256":"d8106781f0ebe5d71d7d271242d57ab7f9c9575be12468060e9461d02e03803f"},"candidate/source82/tools/current_runtime/build.py":{"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"},"candidate/source82/tools/current_runtime/source/manifest.json":{"bytes":12259,"sha256":"6c8f64c988920a51964c17f1722df48784e855558672c1c763176f3d8b4df9d2"},"candidate/source82/tools/current_runtime/source/runtime.hepta":{"bytes":15712633,"sha256":"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395"},"candidate/source82/tools/current_runtime/source/units/alpha_f64_partition_r39_v1.hepta":{"bytes":458186,"sha256":"bc24e4ea02e757f0a0ded3809d4f0712be6afdc9dfc8a258b1514145a226cd16"},"candidate/source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1.hepta":{"bytes":159149,"sha256":"529006fda085bf5ce60d3009d3f7291c288a166bb3449b854fe9c1eccbc4d777"},"candidate/source82/tools/current_runtime/source/units/alpha_view_partition_r40_v1_extra_1.hepta":{"bytes":39732,"sha256":"6b8db0fa227e05c5632ab77d89391157ee1c70b06aca847a45425138cb3fe70e"},"candidate/source82/tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta":{"bytes":27960,"sha256":"1add854d24100f1d933670050d8c5512d50173b1c1b36cc707fc49e7762caacc"},"candidate/source82/tools/current_runtime/source/units/complex_ad_low_r46_v1.hepta":{"bytes":34177,"sha256":"31eeeb123523929bbd852d8a3ce739d3452c5b3b2473d0d94df6826bbfffa70e"},"candidate/source82/tools/current_runtime/source/units/complex_sum_r46_v1.hepta":{"bytes":14713,"sha256":"9f3d3c22fabaf201124aab92ee60f9033de422c005a5da52670dec642379370a"},"candidate/source82/tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1.hepta":{"bytes":124211,"sha256":"b5603812bdc412ed37266bda59bd419f44e9f078d17f150cc3242793f81b930b"},"candidate/source82/tools/current_runtime/source/units/f32_f64_fill_joint_partition_r40_v1_extra_1.hepta":{"bytes":587509,"sha256":"fa09b65d5ac9c437adef6d230e98b8141b518a558effa6342dc50cf058b80afa"},"candidate/source82/tools/current_runtime/source/units/f64_bcast_union_r38_v1.hepta":{"bytes":601145,"sha256":"f72030e3a4353245b393241e9998b23c7fda2c359d56082cd7d06fed12dba8e3"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_kernel_r46_v1.hepta":{"bytes":54835,"sha256":"663b81a1ec932036ad3c4bb320299cbe7503361ebe5f2ea33c6e899365ea35b0"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_low_r46_v1.hepta":{"bytes":205764,"sha256":"87c1ba63af0be471e29d0202338ccfee1d88393c8f87be44c91598c58398cc16"},"candidate/source82/tools/current_runtime/source/units/f64_normalization_math_r46_v1.hepta":{"bytes":12216,"sha256":"846d0343be2686375fe3747e554043cf0b43f4e6532c737dcd35683ed723542e"},"candidate/source82/tools/current_runtime/source/units/f64_view_dag_low_v1.hepta":{"bytes":47555,"sha256":"4aa275233a32d4a07c9974b394e1a81a88ae8aed26ce300881fdc90e58e2e7a1"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_f64_low_r46_v1.hepta":{"bytes":26152,"sha256":"886845fbcca1df66fa5757f078167cc00139c01904bf9c12e8fee2937a61baed"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_history_low_r46_v1.hepta":{"bytes":5969,"sha256":"06369a053b324288ba0f1ac63180f8a782f775dc4f5191799c84deff9f07da24"},"candidate/source82/tools/current_runtime/source/units/hardsigmoid_inplace_r46_v1.hepta":{"bytes":87141,"sha256":"f47acc51befd194ee810eb56628147d9fcac7c536225560463bdcb2e447c6607"},"candidate/source82/tools/current_runtime/source/units/hardswish_inplace_math_r46_v1.hepta":{"bytes":8118,"sha256":"a8818bad2a8eba049267b13eecea5cc12c662504302022ad808c141c89f2f90e"},"candidate/source82/tools/current_runtime/source/units/hardswish_inplace_r46_v1.hepta":{"bytes":17865,"sha256":"c944f812ee9a0bdeff201dd5f35e7142f5092aa8fede3031285480eb52810bef"},"candidate/source82/tools/current_runtime/source/units/integration3941_partition_r40_v1.hepta":{"bytes":273926,"sha256":"b259cacd8a8ec295bea8db1f749b60741b66bd370324416644128a86b011de88"},"candidate/source82/tools/current_runtime/source/units/layernorm_contract_low_r46_v1.hepta":{"bytes":51513,"sha256":"698361263668277a76947d6447ba5494b2697c0553fcbd1a13dfc816e53cd254"},"candidate/source82/tools/current_runtime/source/units/layernorm_incoming_low_r46_v1.hepta":{"bytes":2795,"sha256":"52d0d67fceb665d3902584cf6a081e8053044adda7e5b877058a53c33f54fd6d"},"candidate/source82/tools/current_runtime/source/units/layernorm_interface_r46_v1.hepta":{"bytes":199599,"sha256":"0e1e9309c13f28a52372d17dbdafbf38b50f36c2ed091ea7d87b03303419e45d"},"candidate/source82/tools/current_runtime/source/units/layernorm_math_r46_v1.hepta":{"bytes":69788,"sha256":"9b380991ec003cd5f7e644c204e8ea209b3b518dd318b1462ddffbd71a58173d"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_bridge_r46_v1.hepta":{"bytes":1202,"sha256":"e1f150acf86b63277d7dac24811650015f83c0827e3f5286a18c80b5bd8b0ec5"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_interop_high_r46_v1.hepta":{"bytes":30270,"sha256":"160745b2ab87e45be0fd9b0cdf6bfcc8ab0979b1250f28f241f82b86d085183b"},"candidate/source82/tools/current_runtime/source/units/normalization_activation_interop_low_r46_v1.hepta":{"bytes":126978,"sha256":"26dd9215b5bbe6cbf9f259bf740b3e0e572102190c80059dcec87c09279e8d4e"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_forward_r46_v1.hepta":{"bytes":48854,"sha256":"ac7701785de89496c33277f4009030fd114e26ae4be13a14d1c01f116b49c4bd"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_high_r46_v1.hepta":{"bytes":110761,"sha256":"23facab5e86aeb8c119063ff409a92dd28af6f87fe2d2bfb80dabdc25163a2dd"},"candidate/source82/tools/current_runtime/source/units/normalization_cast_low_r46_v1.hepta":{"bytes":64964,"sha256":"41b3eff95120cc1d84305ce4f686faf7f90d20a92b88961659254ffbe9c8216a"},"candidate/source82/tools/current_runtime/source/units/numeric_capacity_partition_r40_v1.hepta":{"bytes":141926,"sha256":"149cb42796ad248f1598f4e23a9a482cc67f008444d1f1b2def4d306c557b4b9"},"candidate/source82/tools/current_runtime/source/units/owners.hepta":{"bytes":20509,"sha256":"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"},"candidate/source82/tools/current_runtime/source/units/rankn_mul_pair_r41_v1.hepta":{"bytes":136037,"sha256":"92c47c29350de3b5d2203b446da21bdcca2c97df0fe328155f319c0a5931c4b9"},"candidate/source82/tools/current_runtime/source/units/resize_inplace_storage_v1.hepta":{"bytes":61146,"sha256":"79a3f81cb13f5bb17c0a76ce8ca7a86518ccff7024a542123837bbbce66600aa"},"candidate/source82/tools/current_runtime/source/units/rng03.hepta":{"bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_00.hepta":{"bytes":406806,"sha256":"e94ce03faddce1f71d4cbca379b7cf223f105f99256b7a482639d469f9633a5b"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_01.hepta":{"bytes":522610,"sha256":"ddc17f4b9b310add92fb826d1ff25c92af98bfe06a24c129056fd9e6b140fe76"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_02.hepta":{"bytes":492803,"sha256":"753326e259cb20d111c0a86e8f1d9550640a112cc3d56e275906aae120b79575"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_03.hepta":{"bytes":487715,"sha256":"a0da51554a1bd41f143f9aa33f5bdff719b9fe4974ae91096140a3dbbadcafeb"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_04.hepta":{"bytes":525098,"sha256":"1452825773c64a92c878f4de6506daa77feefa95d91747b3c41cf078a61bd8ce"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_05.hepta":{"bytes":531881,"sha256":"588d3fe4ed21a40e741afe268c2405ac552204119ad34454a99ca01883d386c5"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_06.hepta":{"bytes":281076,"sha256":"c8acb634a381b4138cd80551d3d2042b912639535bfb64f0e3c0c00c7e3c3323"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_07.hepta":{"bytes":292219,"sha256":"b7ddda8cb3e2fa3b9d0b95df4da7ebcf0229e355e0159048cbed5af77a3d3bfb"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_08.hepta":{"bytes":484766,"sha256":"d26a82d0a14cd83d93f25a2c597dc394ca681401a247d9b2f2dacc51280881fe"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_09.hepta":{"bytes":399333,"sha256":"58f7491f1b7bf5fa299b58feb0ce631f34bbb5bc24d0ccf063d9cc94b0fd13f5"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_10.hepta":{"bytes":66751,"sha256":"8394d4310cdd1045191bef9495ded4032a9e12c268f38021677ce96770d18e2a"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_11.hepta":{"bytes":449075,"sha256":"e21de96bfe514d2b138bd57ad10ec8e010950d473df36f871e8e3b007b8bbedc"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_12.hepta":{"bytes":527641,"sha256":"0e17b8bf33b399dfd6f6f6b747aaaba87c8c971d9cc570756fd84821bb116536"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_13.hepta":{"bytes":283620,"sha256":"0eac73baa127553e0788407bf1eb0bf8f471a7aa269679e58dcd3126fa88d8a2"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_14.hepta":{"bytes":303285,"sha256":"37ccca7890a720083350055f8c36e76ba5abf9de0e974e79befa7bdaba907049"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_15.hepta":{"bytes":473393,"sha256":"d9206e7e423abc00353ff0f6dde53fb656f12f437337f38f40d7e9173e761a4a"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_16.hepta":{"bytes":330945,"sha256":"09c06d186deb296ca3a4b441ad5d936ffc36035eafeac5f65bad0041c88c3867"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_17.hepta":{"bytes":366126,"sha256":"cdb69a03f74e40ffd45fc1af241cd955f58b6278bd804d78826f4da090238551"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_18.hepta":{"bytes":565493,"sha256":"01697084d9212bcaf8b07d1281d01f69e04813009c45c9eb6d91c92b4247b265"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_19.hepta":{"bytes":396912,"sha256":"df10ff26de0bf955776f5d0e83a2753a2bff82a625167b3581bda5e7c07d86fe"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_20.hepta":{"bytes":482001,"sha256":"01e754a0f5763ecf2273152d29c90339a9ffb5a5fc09471723208646675dff90"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_21.hepta":{"bytes":421999,"sha256":"9ef669b147302f61b54a3744b290acc7844c5a1996bdf9d913eaed985aeb6134"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_22.hepta":{"bytes":265953,"sha256":"511e4b899c4a19d95c29d90f1106e3db54b9da1c20e5713934a39a57f2549f29"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_23.hepta":{"bytes":261260,"sha256":"25f5383257a36993dd76fd51d9bf7db866d133c6c985a58920eca67f6247bfba"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_24.hepta":{"bytes":116137,"sha256":"9cbe361ccd0d97f9f6d62135c6cb34546b06640db811b48b42d26e508f70f3c2"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_25.hepta":{"bytes":472261,"sha256":"0fb03f0c43c266fa5272f10c92c88cb892309c33356ae2f3456125d22a842977"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_26.hepta":{"bytes":448140,"sha256":"e3fc27bbb787373822503e5cadad19918e72f2045344859ccef197769a5f573c"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_27.hepta":{"bytes":702919,"sha256":"064773d97a2415f0600df6c39980b082f0fa59bae531db2c1a415dd0a7ce1781"},"candidate/source82/tools/current_runtime/source/units/scan3920v1_28.hepta":{"bytes":512646,"sha256":"11edc6adf112bd9299e2008cc399972dc5ab8e44fbda262d089f660710ef8abe"},"candidate/source82/tools/current_runtime/source/units/silu_inplace_f32_forward_v1.hepta":{"bytes":502640,"sha256":"25bfa85ce09eb43bc09e4e06d6ee9985790e38c9b5d409460b86fbdcd255e65b"},"candidate/source82/tools/stack_budget/inspect_stack.py":{"bytes":4962,"sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}}')
def install_expand(packet,read_row):
 import base64,zlib
 need(type(packet)is dict and set(packet)=={'request'},'complete installation packet')
 q=packet['request'];need(pin(encoded(q))==INSTALL_SPEC_PIN,'entire frozen installation authority')
 need(q['ready']is True and q['schema']=='r54.matching-inspection.source-stage-install-request.v2','actual predecessor gates bound')
 need(q['resource']==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),'unchanged installation envelope')
 need(q['SOURCE_resource']==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q['outer_resource']==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),'unchanged complete SOURCE envelopes')
 parts=q['bundle_parts'];need(len(parts)==8 and len({e['path']for e in parts})==8 and all(e in q['fixed_inputs']for e in parts),'eight distinct fixed whole bundle inputs')
 values=[]
 for e in parts:
  row(e);b=read_row(e);need(type(b)is bytes and pin(b)==ident(e),'every full base64 input part');values.append(b)
 joined=b''.join(values);need(pin(joined)==q['bundle_base64'],'one complete ordered base64 authority')
 packed=base64.b64decode(joined,validate=True);need(pin(packed)==q['bundle_compressed'],'entire compressed control bundle')
 d=zlib.decompressobj();raw=d.decompress(packed,q['bundle_decoded']['bytes']+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q['bundle_decoded'],'one complete bounded control bundle')
 bundle=parse(raw);need(set(bundle)=={'stage','proofs','query_contract'},'complete control and inverse bundle roles')
 files={relative(n):s.encode('utf-8')for n,s in bundle['stage'].items()}
 need(len(files)==27 and set(files)==set(q['output_pins'])and all(pin(b)==q['output_pins'][n]for n,b in files.items()),'all27 complete frozen SOURCE controls')
 need(pin(bundle['query_contract'].encode())==q['query_contract'],'whole independently prepared Query contract')
 need(set(bundle['proofs'])==set(q['proof_pins'])and all(pin(s.encode())==q['proof_pins'][n]for n,s in bundle['proofs'].items()),'all18 whole inverse artifacts')
 return q,files,bundle

def install_inverse(v,before,after):
 need(v['before']['whole_utf8'].encode()==before and v['after']['whole_utf8'].encode()==after,'entire inverse authority endpoints')
 need(pin(before)==ident(v['before'])and pin(after)==ident(v['after']),'entire inverse endpoint hashes')
 steps=v.get('edits',[]);value=before;states=[before]
 for e in steps:
  x=e.get('before_utf8',e.get('before')).encode();y=e.get('after_utf8',e.get('after')).encode()
  pi=e.get('input',e.get('whole_before'));po=e.get('output',e.get('whole_after'))
  need(pin(value)==pi,'whole forward input')
  if 'offset'in e:at=e['offset'];need(type(at)is int and at>=0 and value[at:at+len(x)]==x,'exact forward span')
  else:need(value.count(x)==1,'unique full original replacement');at=value.index(x)
  value=value[:at]+y+value[at+len(x):];need(pin(value)==po,'whole forward result');states.append(value)
 if steps:need(value==after,'entire forward reconstructed output')
 else:
  a,b=parse(before),parse(after);need(type(a)is dict and type(b)is dict,'both whole metadata objects retained')
  if 'changed_top_level_fields'in v:need(sorted(k for k in set(a)|set(b)if a.get(k)!=b.get(k))==v['changed_top_level_fields'],'exact metadata field difference')
  value=after
 for e in reversed(steps):
  x=e.get('before_utf8',e.get('before')).encode();y=e.get('after_utf8',e.get('after')).encode()
  pi=e.get('input',e.get('whole_before'));po=e.get('output',e.get('whole_after'))
  need(pin(value)==po,'whole reverse input')
  if 'offset'in e:at=e['offset'];need(value[at:at+len(y)]==y,'exact reverse span')
  else:need(value.count(y)==1,'unique complete reverse replacement');at=value.index(y)
  value=value[:at]+x+value[at+len(y):];need(pin(value)==pi,'whole reverse result')
 if steps:need(value==before,'entire original bytes restored')
 return dict(before=pin(before),after=pin(after),steps=len(steps),whole_forward_inverse=True),states

def install_validate_actual(q,files,cached):
 def doc(role):return parse(cached[q['actual_reports'][role]['path']])
 cr=doc('client_report');ch=doc('client_handoff');sr=doc('source110_report');sh=doc('source110_handoff');qr=doc('query_report')
 need(cr['status']=='PASS_COMPLETE_CLIENT_INPUT_DERIVATION_ONLY'and cr['all_complete_inverse_checks_before_creation']is True and cr['all_outputs_whole_readback']is True,'actual complete Client materialization')
 need(cr['output_rows']==q['client_outputs']and len(cr['whole_input_rows'])==248 and len(cr['ordered_whole_reads'])==cr['whole_reads']==610 and len(cr['runtime_input_readback'])==860,'actual original full Client input/read/output population')
 need(ch['report']==q['actual_reports']['client_report']and ch['status']==cr['status']and ch['prepared_handoff']==q['client_outputs']['CLIENT_INPUT_HANDOFF.prepared.json'],'entire actual Client handoff')
 for name in ('SOURCE_executed','model_executed','native_executed','ready_for_SOURCE_execution'):need(cr[name]is False,'Client preparation-only boundary')
 for name in ('full_SOURCE_admission','cold_qualification','original32_qualification','full3043_qualification'):need(cr[name]is None and ch[name]is None,'no inherited Client qualification')
 need(sr['status']=='PASS_COMPLETE110_PREPARED_INPUT_BYTES_ONLY'and sr['source_members']==110 and sr['unchanged_members']==109 and sr['all_outputs_whole_readback']is True,'actual complete110 materialization')
 need(sr['output_rows']==q['source110_outputs']and len(sr['output_rows'])==120 and sr['source_index']==q['current_endpoint']['source_index'],'whole actual source110 output authority')
 need(sh['report']==q['actual_reports']['source110_report']and sh['source_index']==sr['source_index']and sh['status']==sr['status'],'actual source110 handoff')
 need(sr['models_executed']is False and sr['source_compiler_linker_native_executed']is False and sr['full_SOURCE_admission']is None,'source110 input bytes only')
 need(qr['status']=='PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY'and qr['written_files']==q['query_written']and len(qr['written_files'])==27,'actual complete Query27 materialization')
 need(qr['asset_binding']==q['query_binding']and len(qr['all27_complete_readbacks'])==27 and all(x['entire_bytes_read']is True and q['query_written'][x['name']]==x['row']for x in qr['all27_complete_readbacks']),'actual entire Query readbacks and binding')
 need(all(qr[k]is False for k in ('SOURCE_executed','model_executed','native_executed'))and qr['full_SOURCE_admission']is None,'Query materialization-only scope')
 need(qr['resource']==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),'original Query installation resource')
 need(cr['materialization_resource']==sr['materialization_resource']==q['resource'],'original Client and source110 installation budgets')
 return dict(source110_report=q['actual_reports']['source110_report'],client_report=q['actual_reports']['client_report'],query_report=q['actual_reports']['query_report'],all_raw_whole_reports_rechecked=True,qualification_transferred=False)

def install_validate_prior_failure(q,cached):
 prior=q['prior_attempt'];fixed=prior['files'];docs={k:parse(cached[e['path']])for k,e in fixed.items()}
 need(set(fixed)=={'report','handoff','start_raw','status_raw','streams_raw'},'complete prior failure and original raw MCP custody')
 need(prior['stage']!=q['stage']and prior['actual_output']!=q['actual_output']and prior['proposal_output']!=q['proposal_output']and prior['unit']!=q['unit'],'fresh retry namespaces preserve the failed attempt')
 old={n:cached[e['path']]for n,e in prior['controls'].items()};manifest=parse(old['CONTROL_MANIFEST.json']);ci=parse(old['CURRENT_INPUTS.json']);run=parse(old['RUN_SOURCE_INPUTS.json'])
 need(len(old)==26 and set(old)==set(manifest['files'])|{'CONTROL_MANIFEST.json'}and all(pin(old[n])==p for n,p in manifest['files'].items()),'all26 complete failed-stage control bytes retained')
 need(ci['current_endpoint']==q['current_endpoint']and ci['resource']==q['SOURCE_resource']and run['stage']['unit']==prior['unit']and run['stage']['name']==prior['stage_name'],'the actual failure belongs to the same matching source population')
 need(run['actual_output']==prior['actual_output']and run['proposal_output']==prior['proposal_output'],'exact prior output namespaces')
 r,h,start,status,streams=(docs[k]for k in('report','handoff','start_raw','status_raw','streams_raw'))
 expected='FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS'
 need(r['status']==h['status']==expected and r['phase']=='original64_14_SSA_CFG_current110','genuine prior physical-binding failure')
 need(r['error']['type']=='AssertionError'and r['error']['message']=='three exact current4470 canonical endpoint rows','exact original endpoint error preserved')
 need(r['scope']==h['scope']=='PHYSICAL_MATCHING_INSPECTION_AND_COMPLETE_ORIGINAL_POPULATIONS'and r['resource']==q['SOURCE_resource'],'prior complete population and original SOURCE budget')
 need(r['current_input_manifest']==h['current_input_manifest']==prior['controls']['CURRENT_INPUTS.json']and h['report']==fixed['report'],'entire prior failure report and control linkage')
 need(r['source_gate_executed']is True and r['prior_qualification_transferred']is False,'prior execution was genuine and did not inherit qualification')
 for name in('HIA_interpreter_executed','Torch_executed','compiler_executed','linker_executed','native_executed','model_replayed','full_original_semantic_core_reexecuted'):
  need(r[name]is False,'failed SOURCE cannot confer model or execution qualification')
 for name in('qualification','full_SOURCE_admission','source_gate_qualification','model_qualification','native_qualification','cold_qualification'):
  need(r[name]is None,'all prior failure qualification fields remain null')
 need(h['full_SOURCE_admission']is None and all(h[name]is None for name in('actual_source','actual_model','actual_native','actual_cold'))and h['full_original_semantic_core_reexecuted']is False,'prior handoff is explicitly unqualified')
 need([p['name']for p in r['phases']]==['all220_and28component_and163query_inputs_complete','all110_original_FP8_query_and_current_root_orders_and_inverses','complete_current110_canonical_origin_mapping_and_exact_function_union','complete110_fsync_readback','query_original_groups_child_started_same180s2GiB_cgroup','early_core_preparation_child_started_no_gate_authority'],'complete prior phase sequence without promoting child starts to passes')
 job=prior['job_id'];need(start['job']['id']==status['job_id']==streams['job_id']==job,'one original actual process identity')
 a=prior['outer_args'];j=start['job']
 need(j['args']==a['args']and j['cwd']==a['cwd']==prior['stage']and j['executable']==a['executable']and j['host']==a['host']and j['execution_mode']==a.get('execution_mode','operator')=='operator'and j['idempotency_key']==a['idempotency_key'],'whole frozen prior launch matches original START')
 need(a['timeout_seconds']==q['outer_resource']['timeout_seconds']and a['memory_max_bytes']==q['outer_resource']['memory_max_bytes']and a['nice']==q['outer_resource']['nice'],'original outer budget retained across retry')
 need(start['audit_recorded']is True and start['launch']['ok']is True and start['reused']is False and start['local_record_pending']is False,'original START was genuinely launched and durable')
 need(status['state']=='failed'and status['exit_code']==1 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False,'original failure is terminal without timeout or retry')
 need(all(status[k]is True for k in('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))and status['terminal_publication_protocol']==1,'complete durable original terminal authority')
 need(streams['audit_recorded']is True,'original stream custody recorded')
 for name,size in [('stdout',1001),('stderr',0)]:
  item=streams[name];b=bytes.fromhex(item['bytes_hex'])
  need(item['offset']==0 and item['next_offset']==item['size']==size==len(b)and item['eof']is True and item['text'].encode()==b,'whole original streams and both EOF')
  need(status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None,'full durable original stream counters')
 lines=streams['stdout']['text'].splitlines();need(len(lines)==2 and lines[0].startswith('R47_C188_STAGE='),'complete prior outer output protocol')
 first=parse(lines[0].split('=',1)[1].encode());last=parse(lines[1].encode())
 need(first['exit_code']==1 and first['stage']==prior['stage_name']and last['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS','original stdout records the failed stage')
 need(last['handoff']['path']==prior['actual_output']+'/HANDOFF.json','original outer handoff namespace preserved')
 need(type(j['request_fingerprint'])is int and j['request_fingerprint']==13567916257789809803,'lossless original unsafe-in-JavaScript integer')
 return dict(job_id=job,status=expected,phase=r['phase'],error=dict(type=r['error']['type'],message=r['error']['message']),whole_original_files=fixed,whole_failed_controls=prior['controls'],original_raw_MCP_text_read_verbatim=True,unsafe_integer_parsed_losslessly=True,previous_failure_preserved=True,qualification_transferred=False,full_SOURCE_admission=None)


def install_validate_latest_failure(q,cached):
 prior=q['latest_attempt'];fixed=prior['files'];docs={k:parse(cached[e['path']])for k,e in fixed.items()}
 need(set(fixed)=={'report','handoff','start_raw','status_raw','streams_raw'},'complete prior failure and original raw MCP custody')
 need(prior['stage']!=q['stage']and prior['actual_output']!=q['actual_output']and prior['proposal_output']!=q['proposal_output']and prior['unit']!=q['unit'],'fresh retry namespaces preserve the failed attempt')
 old={n:cached[e['path']]for n,e in prior['controls'].items()};manifest=parse(old['CONTROL_MANIFEST.json']);ci=parse(old['CURRENT_INPUTS.json']);run=parse(old['RUN_SOURCE_INPUTS.json'])
 need(len(old)==27 and set(old)==set(manifest['files'])|{'CONTROL_MANIFEST.json'}and all(pin(old[n])==p for n,p in manifest['files'].items()),'all27 complete failed-stage control bytes retained')
 need(ci['current_endpoint']==q['current_endpoint']and ci['resource']==q['SOURCE_resource']and run['stage']['unit']==prior['unit']and run['stage']['name']==prior['stage_name'],'the actual failure belongs to the same matching source population')
 need(run['actual_output']==prior['actual_output']and run['proposal_output']==prior['proposal_output'],'exact prior output namespaces')
 r,h,start,status,streams=(docs[k]for k in('report','handoff','start_raw','status_raw','streams_raw'))
 expected='FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS'
 need(r['status']==h['status']==expected and r['phase']=='completed query collection and model-independent inverse work','genuine prior physical-binding failure')
 need(r['error']['type']=='AssertionError'and r['error']['message']=='original three-group child complete exit0','exact original endpoint error preserved')
 need(r['scope']==h['scope']=='PHYSICAL_MATCHING_INSPECTION_AND_COMPLETE_ORIGINAL_POPULATIONS'and r['resource']==q['SOURCE_resource'],'prior complete population and original SOURCE budget')
 need(r['current_input_manifest']==h['current_input_manifest']==prior['controls']['CURRENT_INPUTS.json']and h['report']==fixed['report'],'entire prior failure report and control linkage')
 need(r['source_gate_executed']is True and r['prior_qualification_transferred']is False,'prior execution was genuine and did not inherit qualification')
 for name in('HIA_interpreter_executed','Torch_executed','compiler_executed','linker_executed','native_executed','model_replayed','full_original_semantic_core_reexecuted'):
  need(r[name]is False,'failed SOURCE cannot confer model or execution qualification')
 for name in('qualification','full_SOURCE_admission','source_gate_qualification','model_qualification','native_qualification','cold_qualification'):
  need(r[name]is None,'all prior failure qualification fields remain null')
 need(h['full_SOURCE_admission']is None and all(h[name]is None for name in('actual_source','actual_model','actual_native','actual_cold'))and h['full_original_semantic_core_reexecuted']is False,'prior handoff is explicitly unqualified')
 need([p['name']for p in r['phases']]==['all220_and28component_and163query_inputs_complete','all110_original_FP8_query_and_current_root_orders_and_inverses','complete_current110_canonical_origin_mapping_and_exact_function_union','complete110_fsync_readback','query_original_groups_child_started_same180s2GiB_cgroup','early_core_preparation_child_started_no_gate_authority','all64_current_original14_SSA_CFG','actual_parent_physical_gate_authorized_early_prepared_core','eight_original_projection_rejections_complete_core_projection_collected_later','original_model_records_reverified_at_exact_root_then_query_inverse_corner_no_model_replay'],'complete prior phase sequence without promoting child starts to passes')
 job=prior['job_id'];need(start['job']['id']==status['job_id']==streams['job_id']==job,'one original actual process identity')
 a=prior['outer_args'];j=start['job']
 need(j['args']==a['args']and j['cwd']==a['cwd']==prior['stage']and j['executable']==a['executable']and j['host']==a['host']and j['execution_mode']==a.get('execution_mode','operator')=='operator'and j['idempotency_key']==a['idempotency_key'],'whole frozen prior launch matches original START')
 need(a['timeout_seconds']==q['outer_resource']['timeout_seconds']and a['memory_max_bytes']==q['outer_resource']['memory_max_bytes']and a['nice']==q['outer_resource']['nice'],'original outer budget retained across retry')
 need(start['audit_recorded']is True and start['launch']['ok']is True and start['reused']is False and start['local_record_pending']is False,'original START was genuinely launched and durable')
 need(status['state']=='failed'and status['exit_code']==1 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False,'original failure is terminal without timeout or retry')
 need(all(status[k]is True for k in('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))and status['terminal_publication_protocol']==1,'complete durable original terminal authority')
 need(streams['audit_recorded']is True,'original stream custody recorded')
 for name,size in [('stdout',1001),('stderr',0)]:
  item=streams[name];b=bytes.fromhex(item['bytes_hex'])
  need(item['offset']==0 and item['next_offset']==item['size']==size==len(b)and item['eof']is True and item['text'].encode()==b,'whole original streams and both EOF')
  need(status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None,'full durable original stream counters')
 lines=streams['stdout']['text'].splitlines();need(len(lines)==2 and lines[0].startswith('R47_C188_STAGE='),'complete prior outer output protocol')
 first=parse(lines[0].split('=',1)[1].encode());last=parse(lines[1].encode())
 need(first['exit_code']==1 and first['stage']==prior['stage_name']and last['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS','original stdout records the failed stage')
 need(last['handoff']['path']==prior['actual_output']+'/HANDOFF.json','original outer handoff namespace preserved')
 need(type(j['request_fingerprint'])is int and j['request_fingerprint']==8106866740047388758,'lossless original unsafe-in-JavaScript integer')
 child=prior['query_child'];need(set(child)=={'actual','wait4','stdout','stderr'},'all four complete original Query child records')
 ca=parse(cached[child['actual']['path']]);cw=parse(cached[child['wait4']['path']]);co=cached[child['stdout']['path']];ce=cached[child['stderr']['path']]
 need(ca['status']=='FAIL_QUERY_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP'and ca['exit_code']==cw['exit_code']==1,'genuine complete failed Query child')
 need(ca['error']['type']=='AssertionError'and ca['error']['message']=='unknown input path is not an owned output '+q['current_endpoint']['source_index']['path'].rsplit('/',1)[0]+'/candidate','exact rejected lexical candidate directory')
 need('Path(mapping["candidate"])'in ca['error']['traceback']and 'query_path'in ca['error']['traceback'],'original lexical Path failure retained')
 need(ca['outer_resource']==q['SOURCE_resource']and ca['original_callables_and_all_predicates_unchanged']is True,'original complete Query callables and180s2GiB')
 need(ca['compiler_executed']is False and ca['native_executed']is False,'failed child conveys no execution qualification')
 need(ca['controller']==prior['query_controller']and ca['pid']==cw['pid'],'exact original controller and waited child')
 need(cw['both_streams_EOF']is True and cw['cancelled_due_to_parent_failure']is False and cw['terminated_by_parent']is False,'actual failure was neither truncated nor parent cancellation')
 need(cw['stdout']==child['stdout']and cw['stderr']==child['stderr']and len(co)==325 and ce==b'','complete child streams and exact rows')
 cs=parse(co);need(cs==dict(actual=child['actual'],status=ca['status']),'whole child stdout links exact ACTUAL')
 cg=ca['initial_cgroup'];need(cg==cw['source_cgroup_at_launch']and cg['memory_max']=='2147483648\n'and cg['path'].endswith('/'+prior['unit']),'actual original SOURCE cgroup and memory boundary')
 for m in(ca['initial_memory'],cw['memory_at_launch'],cw['memory_at_collection']):
  need(all(m['events'][k]==0 for k in('oom','oom_kill','oom_group_kill')),'actual lexical failure has no OOM event')
 need(ca['elapsed_ns']==296539559 and ca['cpu_ns']==296510911,'exact original child timing retained without extrapolation')
 return dict(job_id=job,status=expected,phase=r['phase'],error=dict(type=r['error']['type'],message=r['error']['message']),whole_original_files=fixed,whole_failed_controls=prior['controls'],whole_query_child_files=child,query_child_failure_preserved=True,original_raw_MCP_text_read_verbatim=True,unsafe_integer_parsed_losslessly=True,previous_failure_preserved=True,qualification_transferred=False,full_SOURCE_admission=None)


def install_validate_actual_preload(q,cached):
 p=q['actual_preload'];r=parse(cached[p['report']['path']]);x=parse(cached[p['request']['path']])
 need(r['status']=='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'and r['file_count']==14 and r['complete_bytes']==955587,'actual complete fourteen-file preload')
 need(r['written_files']==p['files']and r['closed_names']==sorted(p['files'])and r['request']==p['request'],'exact preload request, directory closure and written identities')
 need(len(r['all14_complete_readbacks'])==14 and all(e['entire_bytes_read']is True and p['files'][e['name']]==e['row']for e in r['all14_complete_readbacks']),'all fourteen complete actual readbacks')
 need(r['atomic_directory_publish']is True and r['all_validation_before_creation']is True and r['all_original_MCP_utf8_bytes_preserved']is True,'actual atomic and lossless preload')
 need(r['materialization_resource']==q['resource']and r['directory']==p['directory'],'original installation resources and fixed preload namespace')
 need(all(r[k]is False for k in('SOURCE_executed','model_executed','native_executed'))and r['full_SOURCE_admission']is None,'preload has no SOURCE or native qualification')
 need(x['schema']=='r54.matching-inspection.source-retry-complete-preload.v3'and x['create_only']is True and x['expected_version']=='absent'and x['no_overwrite_or_delete']is True,'original create-only preload authority')
 need(x['file_count']==14 and x['complete_bytes']==955587 and x['closed_names']==r['closed_names']and x['directory']==p['directory'],'complete actual original preload request')
 need(x['bundle']['parts']==q['bundle_parts']and all(x['bundle'][k]==q['bundle_'+k]for k in('base64','compressed','decoded')),'exact unchanged whole SOURCE27 bundle')
 need(len(x['files'])==14 and {e['name']:e['row']for e in x['files']}==p['files'],'complete preload file roles')
 for e in x['files']:need(e['utf8'].encode()==cached[e['row']['path']]and pin(e['utf8'].encode())==ident(e['row']),'all original preload bytes and raw MCP preserved')
 return dict(report=p['report'],request=p['request'],whole_written_files=p['files'],complete_files=14,complete_bytes=955587,actual_atomic_publication=True,qualification_transferred=False)

def install_validate_core_failure(q,cached):
 prior=q['core_attempt'];fixed=prior['files']
 need(set(fixed)=={'report','handoff','outer_report','outer_handoff','receipt','stdout','stderr'},'all complete v3 parent failure records')
 docs={k:parse(cached[fixed[k]['path']])for k in('report','handoff','outer_report','outer_handoff','receipt')}
 raw=prior['raw_MCP'];need(set(raw)=={'start_raw','status_raw','streams_raw'},'all three exact original raw process receipts')
 for name,item in raw.items():
  b=item['whole_utf8'].encode();need(pin(b)==ident(item),'whole original raw MCP identity')
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==item['git_blob_sha1'],'actual archived raw MCP Git identity')
  docs[name]=parse(b)
 need(prior['stage']!=q['stage']and prior['actual_output']!=q['actual_output']and prior['proposal_output']!=q['proposal_output']and prior['unit']!=q['unit'],'fresh v4 namespaces retain the complete v3 failure')
 old={n:cached[e['path']]for n,e in prior['controls'].items()};manifest=parse(old['CONTROL_MANIFEST.json']);ci=parse(old['CURRENT_INPUTS.json']);run=parse(old['RUN_SOURCE_INPUTS.json'])
 need(len(old)==27 and set(old)==set(manifest['files'])|{'CONTROL_MANIFEST.json'}and all(pin(old[n])==p for n,p in manifest['files'].items()),'all27 genuine failed-stage controls retained')
 need(ci['current_endpoint']==q['current_endpoint']and ci['resource']==q['SOURCE_resource']and run['stage']['unit']==prior['unit']and run['stage']['name']==prior['stage_name'],'the actual v3 failure binds the same complete matching endpoint')
 need(run['actual_output']==prior['actual_output']and run['proposal_output']==prior['proposal_output'],'complete v3 output namespaces')
 r,h,outer,oh,receipt=(docs[k]for k in('report','handoff','outer_report','outer_handoff','receipt'))
 expected='FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS'
 need(r['status']==h['status']==expected and r['phase']=='all five complete original semantic populations','genuine original Core collection failure')
 need(r['error']['type']=='AssertionError'and r['error']['message']=='complete authorized original Core exit0','exact v3 Core parent error')
 need(r['scope']==h['scope']=='PHYSICAL_MATCHING_INSPECTION_AND_COMPLETE_ORIGINAL_POPULATIONS'and r['resource']==q['SOURCE_resource'],'original complete SOURCE population and resource')
 need(r['current_input_manifest']==h['current_input_manifest']==prior['controls']['CURRENT_INPUTS.json']and h['report']==fixed['report'],'complete failed report and installed control linkage')
 need(r['source_gate_executed']is True and r['prior_qualification_transferred']is False and r['HIA_interpreter_executed']is True and r['model_replayed']is True,'actual v3 passed through physical and Query execution without inherited qualification')
 need(all(r[k]is False for k in('Torch_executed','compiler_executed','linker_executed','native_executed','full_original_semantic_core_reexecuted')),'no complete Core/native qualification follows this partial execution')
 need(all(r[k]is None for k in('qualification','full_SOURCE_admission','source_gate_qualification','model_qualification','native_qualification','cold_qualification')),'all v3 failure qualifications remain null')
 need(h['full_SOURCE_admission']is None and all(h[k]is None for k in('actual_source','actual_model','actual_native','actual_cold'))and h['full_original_semantic_core_reexecuted']is False,'v3 handoff remains explicitly unqualified')
 phases=['all220_and28component_and163query_inputs_complete','all110_original_FP8_query_and_current_root_orders_and_inverses','complete_current110_canonical_origin_mapping_and_exact_function_union','complete110_fsync_readback','query_original_groups_child_started_same180s2GiB_cgroup','early_core_preparation_child_started_no_gate_authority','all64_current_original14_SSA_CFG','actual_parent_physical_gate_authorized_early_prepared_core','eight_original_projection_rejections_complete_core_projection_collected_later','original_model_records_reverified_at_exact_root_then_query_inverse_corner_no_model_replay','completed_query_and_all_original_static_inverse_work_before_core_collection']
 need([p['name']for p in r['phases']]==phases,'all real v3 phases including completed Query preserved')
 need(outer['status']==oh['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS'and outer['error']['message']=='complete observed structural exit0','complete outer failure preserved')
 need(oh['report']==fixed['outer_report']and oh['actual_receipt']==outer['actual_receipt']==fixed['receipt'],'whole outer report/handoff/receipt linkage')
 need(outer['full_SOURCE_admission']is None and oh['full_SOURCE_admission']is None and all(oh[k]is None for k in('actual_source','actual_model','actual_native','actual_cold')),'outer failure has no transferred qualification')
 need(receipt['command']==run['stage']['command']and receipt['cwd']==prior['stage']and receipt['name']==prior['stage_name']and receipt['unit']==prior['unit'],'original complete supervised command and unit')
 need(receipt['timeout_seconds']==180 and receipt['memory_max_bytes']==2147483648 and receipt['exit_code']==1 and receipt['observation_check']is True and receipt['output_complete']is True and receipt['supervisor_timeout']is False and receipt['error']is None,'complete observed genuine failure under original resource')
 need(receipt['new_local_execution']is True and receipt['old_H_job_replayed']is False and receipt['GitHub_execution']is False,'actual execution was neither inherited nor replayed')
 need(receipt['stdout']==fixed['stdout']and receipt['stderr']==fixed['stderr']and cached[fixed['stderr']['path']]==b'','complete inner stream identities')
 lines=cached[fixed['stdout']['path']].splitlines();need(len(lines)==len(phases)+1,'all original inner stdout records')
 need([parse(x)['structure_phase']for x in lines[:-1]]==r['phases']and parse(lines[-1])==dict(handoff=fixed['handoff'],status=expected),'whole inner stdout exactly preserves actual phases and failure')
 start,status,streams=(docs[k]for k in('start_raw','status_raw','streams_raw'));job=prior['job_id'];j=start['job'];a=prior['outer_args']
 need(j['id']==status['job_id']==streams['job_id']==job,'one actual v3 outer process identity')
 need(j['args']==a['args']and j['cwd']==a['cwd']==prior['stage']and j['executable']==a['executable']and j['host']==a['host']and j['execution_mode']==a.get('execution_mode','operator')=='operator'and j['idempotency_key']==a['idempotency_key'],'entire original SOURCE launch identity')
 need(a['timeout_seconds']==q['outer_resource']['timeout_seconds']and a['memory_max_bytes']==q['outer_resource']['memory_max_bytes']and a['nice']==q['outer_resource']['nice'],'all original outer limits retained')
 need(start['audit_recorded']is True and start['launch']['ok']is True and start['reused']is False and start['local_record_pending']is False,'real durable v3 process launch')
 need(status['state']=='failed'and status['exit_code']==1 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False,'complete known original terminal failure')
 need(all(status[k]is True for k in('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))and status['terminal_publication_protocol']==1 and streams['audit_recorded']is True,'complete durable process and stream custody')
 for name,size in [('stdout',1001),('stderr',0)]:
  item=streams[name];b=bytes.fromhex(item['bytes_hex'])
  need(item['offset']==0 and item['next_offset']==item['size']==size==len(b)and item['eof']is True and item['text'].encode()==b,'whole original outer streams and both EOF')
  need(status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None,'durable outer stream counters and no truncation')
 lines=streams['stdout']['text'].splitlines();need(len(lines)==2 and lines[0].startswith('R47_C188_STAGE='),'original complete outer output protocol')
 first=parse(lines[0].split('=',1)[1].encode());last=parse(lines[1].encode())
 need(first==dict(exit_code=1,observed_cgroup=receipt['observed_cgroup'],receipt=fixed['receipt'],stage=prior['stage_name'])and last==dict(handoff=fixed['outer_handoff'],status=outer['status']),'outer stdout links the exact complete failure receipt and handoff')
 need(type(j['request_fingerprint'])is int and j['request_fingerprint']==2354546965958315143,'original unsafe JavaScript integer preserved and parsed losslessly')
 child=prior['core_child'];need(set(child)=={'actual','wait4','stdout','stderr'},'all four complete real Core child records')
 ca=parse(cached[child['actual']['path']]);cw=parse(cached[child['wait4']['path']]);co=cached[child['stdout']['path']];ce=cached[child['stderr']['path']]
 need(ca['status']=='FAIL_CORE_PREPARATION_OR_ORIGINAL_MODELS'and ca['exit_code']==cw['exit_code']==1,'actual original Core child failure')
 need(ca['error']['type']=='AssertionError'and ca['error']['message']=='one complete source preimage'and 'a=once(b,ga,gb)'in ca['error']['traceback'],'exact full Graph request derivation failure')
 need(ca['outer_resource']==q['SOURCE_resource']and ca['model_gate_authorized']is True and ca['barrier_calls']==1 and ca['original_four_callables_unchanged']is True and ca['current_client_derived_callable_explicit']is True,'actual physical gate and complete original Core callables')
 need(ca['compiler_executed']is False and ca['native_executed']is False and ca['pid']==cw['pid'],'one real child with no compiler/native qualification')
 need(cw['both_streams_EOF']is True and cw['cancelled_due_to_parent_failure']is False and cw['terminated_owned_process_group']is False and cw['remaining_group_sigkill']is False and cw['direct_child_reaped']is True,'actual child failed without parent cancellation and was completely reaped')
 need(all(cw[k]==[]for k in('descendants_at_child_exit','group_members_at_child_exit','group_members_after_cleanup','live_descendants_after_cleanup')),'no retained descendant process')
 need(cw['stdout']==child['stdout']and cw['stderr']==child['stderr']and len(co)==846 and ce==b'','entire original child streams')
 child_lines=co.splitlines();need(len(child_lines)==4 and [parse(x)['core_group_phase']for x in child_lines[:-1]]==ca['phases']and parse(child_lines[-1])==dict(actual=child['actual'],status=ca['status']),'every original Core stdout phase and final failure row')
 cg=ca['initial_cgroup'];need(cg==cw['source_cgroup_at_launch']and cg['memory_max']=='2147483648\n'and cg['path'].endswith('/'+prior['unit']),'original SOURCE memory cgroup retained')
 for m in(ca['initial_memory'],ca['memory_after_gate'],cw['memory_at_launch'],cw['memory_at_collection']):need(all(m['events'][k]==0 for k in('oom','oom_kill','oom_group_kill')),'real Graph input failure is not an OOM result')
 need([x['name']for x in ca['phases']]==['exact_current4470_projection_and130plus14_inverse_complete','original_core_preparation_complete_waiting_for_real_gate','actual_physical_gate_verified_original_models_authorized'],'all original Core child phases retained')
 return dict(job_id=job,status=expected,phase=r['phase'],error=dict(type=r['error']['type'],message=r['error']['message']),whole_parent_files=fixed,whole_failed_controls=prior['controls'],whole_core_child_files=child,complete_query_phase_retained=True,original_raw_MCP_text_read_verbatim=True,unsafe_integer_parsed_losslessly=True,previous_failure_preserved=True,qualification_transferred=False,full_SOURCE_admission=None)


def install_validate_current_preload(q,cached):
 p=q['actual_preload'];r=parse(cached[p['report']['path']]);x=parse(cached[p['request']['path']])
 need(r['status']=='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'and r['file_count']==14 and r['complete_bytes']==963107,'actual complete fourteen-file preload')
 need(r['written_files']==p['files']and r['closed_names']==sorted(p['files'])and r['request']==p['request'],'exact preload request, directory closure and written identities')
 need(len(r['all14_complete_readbacks'])==14 and all(e['entire_bytes_read']is True and p['files'][e['name']]==e['row']for e in r['all14_complete_readbacks']),'all fourteen complete actual readbacks')
 need(r['atomic_directory_publish']is True and r['all_validation_before_creation']is True and r['all_original_MCP_utf8_bytes_preserved']is True,'actual atomic and lossless preload')
 need(r['materialization_resource']==q['resource']and r['directory']==p['directory'],'original installation resources and fixed preload namespace')
 need(all(r[k]is False for k in('SOURCE_executed','model_executed','native_executed'))and r['full_SOURCE_admission']is None,'preload has no SOURCE or native qualification')
 need(x['schema']=='r54.matching-inspection.source-retry-complete-preload.v4'and x['create_only']is True and x['expected_version']=='absent'and x['no_overwrite_or_delete']is True,'original create-only preload authority')
 need(x['file_count']==14 and x['complete_bytes']==963107 and x['closed_names']==r['closed_names']and x['directory']==p['directory'],'complete actual original preload request')
 need(x['bundle']['parts']==q['bundle_parts']and all(x['bundle'][k]==q['bundle_'+k]for k in('base64','compressed','decoded')),'exact unchanged whole SOURCE27 bundle')
 need(len(x['files'])==14 and {e['name']:e['row']for e in x['files']}==p['files'],'complete preload file roles')
 for e in x['files']:need(e['utf8'].encode()==cached[e['row']['path']]and pin(e['utf8'].encode())==ident(e['row']),'all original preload bytes and raw MCP preserved')
 return dict(report=p['report'],request=p['request'],whole_written_files=p['files'],complete_files=14,complete_bytes=963107,actual_atomic_publication=True,qualification_transferred=False)


def install_validate_revision_failure(q,cached):
 prior=q['revision_attempt'];fixed=prior['files']
 need(set(fixed)=={'report','handoff','outer_report','outer_handoff','receipt','stdout','stderr'},'all complete v4 parent failure records')
 docs={k:parse(cached[fixed[k]['path']])for k in('report','handoff','outer_report','outer_handoff','receipt')}
 raw=prior['raw_MCP'];need(set(raw)=={'start_raw','status_raw','streams_raw'},'all three exact original raw process receipts')
 for name,item in raw.items():
  b=item['whole_utf8'].encode();need(pin(b)==ident(item),'whole original raw MCP identity')
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==item['git_blob_sha1'],'actual archived raw MCP Git identity')
  docs[name]=parse(b)
 need(prior['stage']!=q['stage']and prior['actual_output']!=q['actual_output']and prior['proposal_output']!=q['proposal_output']and prior['unit']!=q['unit'],'fresh v5 namespaces retain the complete v4 failure')
 old={n:cached[e['path']]for n,e in prior['controls'].items()};manifest=parse(old['CONTROL_MANIFEST.json']);ci=parse(old['CURRENT_INPUTS.json']);run=parse(old['RUN_SOURCE_INPUTS.json'])
 need(len(old)==27 and set(old)==set(manifest['files'])|{'CONTROL_MANIFEST.json'}and all(pin(old[n])==p for n,p in manifest['files'].items()),'all27 genuine failed-stage controls retained')
 need(ci['current_endpoint']==q['current_endpoint']and ci['resource']==q['SOURCE_resource']and run['stage']['unit']==prior['unit']and run['stage']['name']==prior['stage_name'],'the actual v4 failure binds the same complete matching endpoint')
 need(run['actual_output']==prior['actual_output']and run['proposal_output']==prior['proposal_output'],'complete v4 output namespaces')
 r,h,outer,oh,receipt=(docs[k]for k in('report','handoff','outer_report','outer_handoff','receipt'))
 expected='FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS'
 need(r['status']==h['status']==expected and r['phase']=='both complete110 composition orders','genuine frozen matching revision failure')
 need(r['error']['type']=='AssertionError'and r['error']['message']=='whole frozen matching revision contract','exact v4 frozen revision error')
 need(r['scope']==h['scope']=='PHYSICAL_MATCHING_INSPECTION_AND_COMPLETE_ORIGINAL_POPULATIONS'and r['resource']==q['SOURCE_resource'],'original complete SOURCE population and resource')
 need(r['current_input_manifest']==h['current_input_manifest']==prior['controls']['CURRENT_INPUTS.json']and h['report']==fixed['report'],'complete failed report and installed control linkage')
 need(r['source_gate_executed']is True and r['prior_qualification_transferred']is False and r['HIA_interpreter_executed']is False and r['model_replayed']is False,'actual v4 stopped before HIA and model execution with no inherited qualification')
 need(all(r[k]is False for k in('Torch_executed','compiler_executed','linker_executed','native_executed','full_original_semantic_core_reexecuted')),'no complete Core/native qualification follows this partial execution')
 need(all(r[k]is None for k in('qualification','full_SOURCE_admission','source_gate_qualification','model_qualification','native_qualification','cold_qualification')),'all v4 failure qualifications remain null')
 need(h['full_SOURCE_admission']is None and all(h[k]is None for k in('actual_source','actual_model','actual_native','actual_cold'))and h['full_original_semantic_core_reexecuted']is False,'v4 handoff remains explicitly unqualified')
 phases=['all220_and28component_and163query_inputs_complete', 'all110_original_FP8_query_and_current_root_orders_and_inverses']
 need([p['name']for p in r['phases']]==phases,'all two real v4 phases preserved before the failing revision guard')
 need(outer['status']==oh['status']=='FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS'and outer['error']['message']=='complete observed structural exit0','complete outer failure preserved')
 need(oh['report']==fixed['outer_report']and oh['actual_receipt']==outer['actual_receipt']==fixed['receipt'],'whole outer report/handoff/receipt linkage')
 need(outer['full_SOURCE_admission']is None and oh['full_SOURCE_admission']is None and all(oh[k]is None for k in('actual_source','actual_model','actual_native','actual_cold')),'outer failure has no transferred qualification')
 need(receipt['command']==run['stage']['command']and receipt['cwd']==prior['stage']and receipt['name']==prior['stage_name']and receipt['unit']==prior['unit'],'original complete supervised command and unit')
 need(receipt['timeout_seconds']==180 and receipt['memory_max_bytes']==2147483648 and receipt['exit_code']==1 and receipt['observation_check']is True and receipt['output_complete']is True and receipt['supervisor_timeout']is False and receipt['error']is None,'complete observed genuine failure under original resource')
 need(receipt['new_local_execution']is True and receipt['old_H_job_replayed']is False and receipt['GitHub_execution']is False,'actual execution was neither inherited nor replayed')
 need(receipt['stdout']==fixed['stdout']and receipt['stderr']==fixed['stderr']and cached[fixed['stderr']['path']]==b'','complete inner stream identities')
 lines=cached[fixed['stdout']['path']].splitlines();need(len(lines)==len(phases)+1,'all original inner stdout records')
 need([parse(x)['structure_phase']for x in lines[:-1]]==r['phases']and parse(lines[-1])==dict(handoff=fixed['handoff'],status=expected),'whole inner stdout exactly preserves actual phases and failure')
 start,status,streams=(docs[k]for k in('start_raw','status_raw','streams_raw'));job=prior['job_id'];j=start['job'];a=prior['outer_args']
 need(j['id']==status['job_id']==streams['job_id']==job,'one actual v4 outer process identity')
 need(j['args']==a['args']and j['cwd']==a['cwd']==prior['stage']and j['executable']==a['executable']and j['host']==a['host']and j['execution_mode']==a.get('execution_mode','operator')=='operator'and j['idempotency_key']==a['idempotency_key'],'entire original SOURCE launch identity')
 need(a['timeout_seconds']==q['outer_resource']['timeout_seconds']and a['memory_max_bytes']==q['outer_resource']['memory_max_bytes']and a['nice']==q['outer_resource']['nice'],'all original outer limits retained')
 need(start['audit_recorded']is True and start['launch']['ok']is True and start['reused']is False and start['local_record_pending']is False,'real durable v4 process launch')
 need(status['state']=='failed'and status['exit_code']==1 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False,'complete known original terminal failure')
 need(all(status[k]is True for k in('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))and status['terminal_publication_protocol']==1 and streams['audit_recorded']is True,'complete durable process and stream custody')
 for name,size in [('stdout',1001),('stderr',0)]:
  item=streams[name];b=bytes.fromhex(item['bytes_hex'])
  need(item['offset']==0 and item['next_offset']==item['size']==size==len(b)and item['eof']is True and item['text'].encode()==b,'whole original outer streams and both EOF')
  need(status['log_bytes'][name]==dict(seen=size,stored=size)and status['log_synced'][name]is True and status['log_truncated'][name]is False and status['log_errors'][name]is None,'durable outer stream counters and no truncation')
 lines=streams['stdout']['text'].splitlines();need(len(lines)==2 and lines[0].startswith('R47_C188_STAGE='),'original complete outer output protocol')
 first=parse(lines[0].split('=',1)[1].encode());last=parse(lines[1].encode())
 need(first==dict(exit_code=1,observed_cgroup=receipt['observed_cgroup'],receipt=fixed['receipt'],stage=prior['stage_name'])and last==dict(handoff=fixed['outer_handoff'],status=outer['status']),'outer stdout links the exact complete failure receipt and handoff')
 need(type(j['request_fingerprint'])is int and j['request_fingerprint']==18269621972674958815,'original unsafe JavaScript integer preserved and parsed losslessly')
 probe=prior['core_child_probe_raw'];missing=probe['whole_utf8'].encode()
 need(pin(missing)==ident(probe)and hashlib.sha1(b'blob '+str(len(missing)).encode()+b'\0'+missing).hexdigest()==probe['git_blob_sha1'],'whole original missing-child MCP response')
 need(probe['path']==prior['proposal_output']+'/core-group-child/ACTUAL.json'and missing==b"remote helper on ai395-lan failed with 1\nstdout:\n\nstderr:\nFileNotFoundError: [Errno 2] No such file or directory: 'core-group-child'",'exact actual v4 missing child observation retained')
 need(q['previous_v4_install_packet']==prior['install_packet'],'one entire v4 installation packet authority')
 oldpacket=parse(cached[prior['install_packet']['path']]);need(set(oldpacket)=={'request'},'whole actual v4 stdin packet')
 oldq=oldpacket['request'];installed=parse(cached[prior['install_report']['path']])
 need(oldq['stage']==prior['stage']and oldq['stage_name']==prior['stage_name']and oldq['unit']==prior['unit']and oldq['outer_args']==prior['outer_args'],'complete installed v4 execution authority')
 need(installed['status']=='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY'and installed['complete_files']==27 and installed['original_execution_roles']==23 and installed['additional_shared_roles']==3,'actual complete v4 installation boundary')
 need(installed['output_rows']==prior['controls']and all(pin(old[n])==oldq['output_pins'][n]for n in old),'all27 actual installed controls linked to original packet and failure')
 need(installed['all_inverse_checks_before_creation']is True and installed['all_outputs_whole_readback']is True and installed['stage_atomic_publish_completed']is True,'actual all27 before-creation checks and atomic complete readback')
 need(installed['SOURCE_resource']==oldq['SOURCE_resource']==q['SOURCE_resource']and installed['outer_resource']==oldq['outer_resource']==q['outer_resource']and installed['materialization_resource']==oldq['resource']==q['resource'],'all actual and current original resource envelopes equal')
 need(all(installed[k]is False for k in('SOURCE_executed','model_executed','native_executed'))and all(installed[k]is None for k in('full_SOURCE_admission','cold_qualification','original32_qualification','full3043_qualification')),'v4 materialization is not SOURCE or native qualification')
 need(len(installed['AST'])==16 and sorted(installed['AST'])==sorted(n for n in old if n.endswith('.py')),'all actual original16 syntax checks')
 inv=installed['whole_inverse_checks'];need(len(inv)==21 and sum(x.get('independent_Query_copy')is True for x in inv)==4 and sum(x.get('whole_forward_inverse')is True for x in inv)==17,'all actual17 entire inverse relations and4 Query copies')
 need(all(x.get('independent_Query_copy')is True or x.get('whole_forward_inverse')is True for x in inv),'each actual whole inverse check passed')
 need(oldq['fixed_input_count']==len(oldq['fixed_inputs'])==524 and len(oldq['bundle_parts'])==8,'entire original v4 read populations')
 need(installed['predecode_bundle_input_rows']==oldq['bundle_parts']and installed['whole_input_rows']==oldq['fixed_inputs']and installed['ordered_whole_input_reads']==oldq['bundle_parts']+oldq['fixed_inputs']and installed['whole_reads']==532,'all ordered original v4 derivation reads')
 expected_reads=oldq['bundle_parts']+oldq['fixed_inputs']+oldq['fixed_inputs'];actual_reads=installed['runtime_input_readback'];need(len(actual_reads)==len(expected_reads)==1056,'all1056 actual runtime reads retained')
 versions={}
 for entry,expected_row in zip(actual_reads,expected_reads):
  need(entry['input']==expected_row and entry['result']==ident(expected_row),'every complete ordered actual v4 read identity')
  version=entry['version'];need(set(version)=={'st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'}and all(type(x)is int for x in version.values())and version['st_size']==expected_row['bytes'],'all five original POSIX integer fields retained losslessly')
  path=expected_row['path'];need(path not in versions or versions[path]==version,'all repeated actual before/after versions exactly unchanged');versions[path]=version
 return dict(job_id=job,status=expected,phase=r['phase'],error=dict(type=r['error']['type'],message=r['error']['message']),whole_parent_files=fixed,whole_failed_controls=prior['controls'],actual_installation_report=prior['install_report'],actual_installation_packet=prior['install_packet'],actual_installation_reads=1056,actual_installation_complete_outputs=27,original_raw_MCP_text_read_verbatim=True,unsafe_integer_parsed_losslessly=True,missing_core_child_original_response=probe,previous_failure_preserved=True,qualification_transferred=False,full_SOURCE_admission=None)


def install_validate_exact_revision_bindings(q,files,cached):
 prior=q['revision_attempt'];old={n:cached[e['path']]for n,e in prior['controls'].items()}
 original=parse(old['CURRENT_STATIC_REQUEST.json']);current=parse(files['CURRENT_STATIC_REQUEST.json'])
 def constants(raw):
  tree=ast.parse(raw);node=next(n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='K')
  need(isinstance(node.value,ast.Call)and isinstance(node.value.func,ast.Attribute)and node.value.func.attr=='loads','whole original K JSON constructor')
  return parse(ast.literal_eval(node.value.args[0]).encode())
 before=old['CURRENT_TARGET_INTEGRATION.py'];after=files['CURRENT_TARGET_INTEGRATION.py'];oldK=constants(before);newK=constants(after)
 need(pin(encoded(original['matching_revision']))==dict(bytes=238388,sha256='e9539344f1ec370cc38072b0c2dc7d4a049517d36ea473838c85939199d8244f')and oldK['matching_revision']==dict(bytes=238388,sha256='1545997ffaf9e23593b2c8d8e3c08a8f56be9319803e9353da513099be01591a'),'whole actual v4 contract and exact stale K mismatch retained')
 revision=pin(encoded(current['matching_revision']));need(revision['bytes']==238388 and revision==newK['matching_revision'],'exact whole current revision matches every shared consumer')
 expectedK=dict(oldK);expectedK['matching_revision']=revision;need(newK==expectedK,'every other frozen shared constant unchanged')
 oldsha=oldK['matching_revision']['sha256'].encode();newsha=revision['sha256'].encode();need(before.count(oldsha)==1 and after.count(newsha)==1 and before.replace(oldsha,newsha,1)==after,'only one exact64-character helper digest replacement')
 def definitions(raw):return {n.name:ast.get_source_segment(raw.decode(),n)for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(definitions(before)==definitions(after),'all entire shared computational predicates unchanged')
 consumers={}
 for node in ast.parse(after).body:
  if isinstance(node,ast.FunctionDef):
   count=sum(isinstance(v,ast.Subscript)and isinstance(v.value,ast.Name)and v.value.id=='K'and isinstance(v.slice,ast.Constant)and v.slice.value=='matching_revision'for v in ast.walk(node))
   if count:consumers[node.name]=count
 need(consumers==dict(prior_environment=1,load_endpoint=1,static_input_plan=1),'all three original revision digest consumers retained')
 expected_revision=parse(encoded(original['matching_revision']));expected_revision['physical_gate_rebind']['after']['path']=q['stage']+'/CURRENT_PHYSICAL_GATE.py';expected_revision['query_integration']=dict(path=q['query_root']+'/query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py',**pin(files['PAGE_CURSOR_QUERY_INTEGRATION.py']))
 need(current['matching_revision']==expected_revision,'entire matching revision only changes physical locator and exact current Query identity')
 need(set(original)==set(current)and all(original[k]==current[k]for k in original if k not in('helper','physical_gate','matching_revision')),'every other whole original static contract role unchanged')
 need(current['helper']==dict(path=q['stage']+'/CURRENT_TARGET_INTEGRATION.py',**pin(after))and current['physical_gate']==dict(path=q['stage']+'/CURRENT_PHYSICAL_GATE.py',**pin(files['CURRENT_PHYSICAL_GATE.py'])),'exact helper and physical controller locators')
 need(files['CURRENT_PHYSICAL_GATE.py']==old['CURRENT_PHYSICAL_GATE.py'],'whole original physical computation unchanged')
 known={q['stage']+'/'+n:b for n,b in files.items()}
 for entry in list(q['query_written'].values())+[q['query_binding']]:
  raw=cached[entry['path']];need(pin(raw)==ident(entry),'whole actual Query input for current binding');known[entry['path']]=raw
 checked=[]
 def visit(value,where):
  if isinstance(value,dict):
   if {'path','bytes','sha256'}<=set(value)and(value['path'].startswith(q['stage']+'/')or value['path'].startswith(q['query_root']+'/')):
    need(value['path']in known and ident(value)==pin(known[value['path']]),'every exact current control row '+where);checked.append(dict(location=where,path=value['path'],**ident(value)))
   for key,item in value.items():visit(item,where+'/'+key)
  elif isinstance(value,list):
   for index,item in enumerate(value):visit(item,where+'/'+str(index))
 for name,raw in files.items():
  if name.endswith('.json'):visit(parse(raw),name)
 need(len(checked)==116,'entire116 current control-row population')
 def value_of(name,variable):
  tree=ast.parse(files[name]);node=next(n for n in tree.body if isinstance(n,ast.Assign)and isinstance(n.targets[0],ast.Name)and n.targets[0].id==variable)
  return ast.literal_eval(node.value)
 expected_pins=dict(core=pin(files['FULL_SEMANTIC_CORE_CURRENT.py']),core_task=pin(files['CORE_GROUP_TASK_CURRENT.py']),helper=pin(after),query=pin(files['PAGE_CURSOR_QUERY_INTEGRATION.py']),query_task=pin(files['PAGE_CURSOR_QUERY_GROUP_TASK.py']))
 need(value_of('RUN_SOURCE_CURRENT.py','CONTROL_PINS')==expected_pins,'all five exact runner control pins')
 need(value_of('RUN_SOURCE_CURRENT.py','SOURCE_CURRENT')==pin(files['SOURCE_CURRENT.py'])and value_of('RUN_SOURCE_CURRENT.py','SUPPORT')==pin(files['CURRENT_SOURCE_SUPPORT.py']),'whole runner Source and Support pins')
 need(value_of('AI_SOURCE_IO.py','QUERY_PIN')==pin(files['PAGE_CURSOR_QUERY_INTEGRATION.py']),'whole finite IO Query pin')
 for name in('FULL_SEMANTIC_CORE_CURRENT.py','CORE_GROUP_TASK_CURRENT.py'):
  need(value_of(name,'CURRENT_MANIFEST')==pin(files['CURRENT_ASSETS.json']),'whole Core manifest binding '+name)
 need(value_of('CURRENT_SOURCE_SUPPORT.py','CORE_MANIFEST')==pin(files['CURRENT_ASSETS.json'])and value_of('CURRENT_SOURCE_SUPPORT.py','QUERY_ASSET_REPORT')==pin(files['QUERY_ASSET_UNIT_BINDING.json']),'whole Support Core and Query authorities')
 need(parse(files['CONTROL_MANIFEST.json'])['files']=={n:pin(b)for n,b in files.items()if n!='CONTROL_MANIFEST.json'},'every complete26 manifest binding')
 return dict(actual_old_revision=pin(encoded(original['matching_revision'])),actual_old_stale_K=oldK['matching_revision'],current_revision=revision,helper_before=pin(before),helper_after=pin(after),only_exact_digest_changed=True,all_original_shared_functions_unchanged=True,all_three_original_consumers=consumers,all116_complete_current_rows=checked,all_current_runner_IO_Core_Support_manifest_bindings=True,full_SOURCE_admission=None)


def install_validate_v5_preload(q,cached):
 p=q['actual_preload'];r=parse(cached[p['report']['path']]);x=parse(cached[p['request']['path']])
 need(r['status']=='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'and r['file_count']==14 and r['complete_bytes']==968755,'actual complete fourteen-file preload')
 need(r['written_files']==p['files']and r['closed_names']==sorted(p['files'])and r['request']==p['request'],'exact preload request, directory closure and written identities')
 need(len(r['all14_complete_readbacks'])==14 and all(e['entire_bytes_read']is True and p['files'][e['name']]==e['row']for e in r['all14_complete_readbacks']),'all fourteen complete actual readbacks')
 need(r['atomic_directory_publish']is True and r['all_validation_before_creation']is True and r['all_original_MCP_utf8_bytes_preserved']is True,'actual atomic and lossless preload')
 need(r['materialization_resource']==q['resource']and r['directory']==p['directory'],'original installation resources and fixed preload namespace')
 need(all(r[k]is False for k in('SOURCE_executed','model_executed','native_executed'))and r['full_SOURCE_admission']is None,'preload has no SOURCE or native qualification')
 need(x['schema']=='r54.matching-inspection.source-retry-complete-preload.v5'and x['create_only']is True and x['expected_version']=='absent'and x['no_overwrite_or_delete']is True,'original create-only preload authority')
 need(x['file_count']==14 and x['complete_bytes']==968755 and x['closed_names']==r['closed_names']and x['directory']==p['directory'],'complete actual original preload request')
 need(x['bundle']['parts']==q['bundle_parts']and all(x['bundle'][k]==q['bundle_'+k]for k in('base64','compressed','decoded')),'exact unchanged whole SOURCE27 bundle')
 need(len(x['files'])==14 and {e['name']:e['row']for e in x['files']}==p['files'],'complete preload file roles')
 for e in x['files']:need(e['utf8'].encode()==cached[e['row']['path']]and pin(e['utf8'].encode())==ident(e['row']),'all original preload bytes and raw MCP preserved')
 return dict(report=p['report'],request=p['request'],whole_written_files=p['files'],complete_files=14,complete_bytes=968755,actual_atomic_publication=True,qualification_transferred=False)


def derive_install(read_row,packet):
 q,files,bundle=install_expand(packet,read_row)
 fixed=q['fixed_inputs'];need(len({e['path']for e in fixed})==len(fixed)==q['fixed_input_count']and sum(e['bytes']for e in fixed)==q['fixed_input_bytes'],'finite complete installation read closure')
 keep=set(q['cache_paths']);need(keep.issubset({e['path']for e in fixed}),'cache is a subset of fixed full reads');cached={};reads=[]
 for e in fixed:
  row(e);b=read_row(e);need(type(b)is bytes and pin(b)==ident(e),'every complete fixed installation input')
  if e['path']in keep:cached[e['path']]=b
  reads.append(e)
 actual=install_validate_actual(q,files,cached);prior_failure=install_validate_prior_failure(q,cached);latest_failure=install_validate_latest_failure(q,cached);previous_q=parse(cached[q['previous_install_request']['path']]);previous_preload=install_validate_actual_preload(previous_q,cached);previous_v4_q=parse(cached[q['previous_v4_install_packet']['path']])['request'];previous_v4_preload=install_validate_current_preload(previous_v4_q,cached);actual_preload=install_validate_v5_preload(q,cached);core_failure=install_validate_core_failure(q,cached);revision_failure=install_validate_revision_failure(q,cached);revision_binding=install_validate_exact_revision_bindings(q,files,cached)
 original={n:cached[e['path']]for n,e in q['original_stage'].items()};old_manifest=parse(original['CONTROL_MANIFEST.json']);manifest=parse(files['CONTROL_MANIFEST.json'])
 need(set(original)==set(old_manifest['files'])|{'CONTROL_MANIFEST.json'}and len(old_manifest['files'])==23,'complete original23 plus manifest')
 need(set(files)==set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(manifest['files'])==26,'original23 execution roles plus three explicit shared controls')
 need(all(pin(original[n])==p for n,p in old_manifest['files'].items())and all(pin(files[n])==p for n,p in manifest['files'].items()),'every old and new manifest payload')
 proofs={n:parse(s.encode())for n,s in bundle['proofs'].items()};checks=[];query_contract=parse(bundle['query_contract'].encode());need(query_contract['current_endpoint']==q['current_endpoint'],'exact Query endpoint')
 query_states={}
 for filename,model_path in [('WHOLE_INTEGRATION_INVERSE.json','query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py'),('WHOLE_TASK_INVERSE.json','query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py'),('WHOLE_MODEL_INVERSE.json','query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py')]:
  v=parse(cached[q['query_root']+'/'+filename]);after=cached[q['query_root']+'/'+model_path];before=v['before']['whole_utf8'].encode();checked,states=install_inverse(v,before,after);checks.append(dict(name='Query/'+filename,**checked));query_states[model_path]=states
 for name,v in sorted(proofs.items()):
  if name.startswith('stage/'):
   n=name[len('stage/'):].removesuffix('.inverse.json');before=original[n];after=files[n]
   if v['schema']=='r54.matching-inspection.independently-frozen-query-stage-copy.v1':
    rel=v['source_relative_path'];need(pin(before)==v['before']and pin(after)==v['after']and v['producer_contract']==q['query_contract']and cached[q['query_root']+'/'+rel]==after,'exact independently derived Query copy')
    if rel in query_states:need(before in query_states[rel],'complete prior Query stage is an actual cumulative inverse state')
    checks.append(dict(name=n,before=pin(before),after=pin(after),independent_Query_copy=True));continue
  elif name=='physical/PHYSICAL_GATE_WHOLE_INVERSE.json':
   n='CURRENT_PHYSICAL_GATE.py';before=cached[q['original_physical_gate']['path']];after=files[n]
  else:
   n={'shared/SHARED_HELPER_WHOLE_SOURCE_INVERSE.json':'CURRENT_TARGET_INTEGRATION.py','shared/STATIC_REQUEST_WHOLE_METADATA_INVERSE.json':'CURRENT_STATIC_REQUEST.json'}[name]
   before=cached[q['original_shared'][n]['path']];after=files[n]
  checked,states=install_inverse(v,before,after);checks.append(dict(name=n,**checked))
 changed={name[len('stage/'):].removesuffix('.inverse.json')for name in proofs if name.startswith('stage/')}
 need(all(files[n]==original[n]for n in original if n not in changed),'all otherwise unchanged original stage bytes')
 syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith('.py'):ast.parse(b);compile(b,n,'exec');syntax.append(n)
 ci=parse(files['CURRENT_INPUTS.json']);io=parse(files['IO_BINDINGS.json']);run=parse(files['RUN_SOURCE_INPUTS.json']);assets=parse(files['CURRENT_ASSETS.json'])
 need(ci['resource']==io['resource']==assets['resource']==manifest['resource']==q['SOURCE_resource']and {k:run['stage'][k]for k in q['SOURCE_resource']}==q['SOURCE_resource'],'all original SOURCE180s/2GiB envelopes')
 need(ci['current_endpoint']==io['current_endpoint']==q['current_endpoint']and run['stage']['unit']==q['unit']and run['stage']['name']==q['stage_name'],'exact new source endpoint and service identity')
 need(io['current_input_count']==347 and io['current_input_bytes']==157860302 and len(io['current_inputs'])==347,'full SOURCE347 current fixed input declarations retained')
 for k,n in [('source','SOURCE_CURRENT.py'),('support','CURRENT_SOURCE_SUPPORT.py'),('core_assets','CURRENT_ASSETS.json'),('static_request','CURRENT_STATIC_REQUEST.json')]:need(ci[k]==dict(path=q['stage']+'/'+n,**pin(files[n])),'entire installed SOURCE interface')
 need(run['io_bindings']==manifest['explicit_io_settings']==dict(path=q['stage']+'/IO_BINDINGS.json',**pin(files['IO_BINDINGS.json'])),'whole exact installed IO authority')
 need(run['actual_output']==q['actual_output']and run['proposal_output']==q['proposal_output'],'two fresh full SOURCE output directories')
 proof=dict(schema='r54.matching-inspection.source-stage-install-proof.v2',status='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY',complete_files=27,original_execution_roles=23,additional_shared_roles=3,whole_inverse_checks=checks,AST=syntax,predecessor_actuals=actual,prior_failure=prior_failure,latest_failure=latest_failure,previous_preload=previous_preload,actual_preload=actual_preload,core_failure=core_failure,previous_v4_preload=previous_v4_preload,revision_failure=revision_failure,revision_binding=revision_binding,whole_input_rows=reads,predecode_bundle_input_rows=q['bundle_parts'],ordered_whole_input_reads=q['bundle_parts']+reads,whole_reads=len(reads)+len(q['bundle_parts']),SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],materialization_resource=q['resource'],current_endpoint=q['current_endpoint'],current_SOURCE_input_count=347,current_SOURCE_input_bytes=157860302,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,SOURCE_executed=False,model_executed=False,native_executed=False)
 return files,proof

def install_main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated unoptimized complete SOURCE control installation')
 raw=sys.stdin.buffer.read(1048577);need(pin(raw)==INSTALL_PACKET_PIN,'entire exact installation packet below one MiB')
 packet=parse(raw);R=Reader();files,proof=derive_install(R.read,packet);q=packet['request']
 parent=ordinary(q['parent']);target=ordinary(q['stage']);staging=ordinary(q['staging']);audit=ordinary(q['audit'])
 need(parent.is_dir()and target.parent==staging.parent==audit.parent==parent and len({target,staging,audit})==3,'three explicit sibling output names')
 need(not any(os.path.lexists(p)for p in (target,staging,audit,ordinary(q['actual_output']),ordinary(q['proposal_output']))),'all new installation and execution outputs absent')
 inventories={root:closed_tree(Path(root),names)for root,names in q['closed_directories'].items()}
 published=False;audit.mkdir(mode=0o700);fsync_dir(parent)
 try:
  write(audit,'REQUEST.original.json',raw);need(pin(encoded(q['outer_args']))==ident(q['outer_launch']),'exact frozen outer launch');write(audit,'SOURCE_EXECUTION_ARGS.json',encoded(q['outer_args']));staging.mkdir(mode=0o700);fsync_dir(parent)
  for n,b in sorted(files.items()):write(staging,n,b)
  need(closed_tree(staging,files)==sorted(files),'closed exact27 staging before reread')
  for n,b in sorted(files.items()):need((staging/n).read_bytes()==b,'whole installed control readback')
  R.finish()
  need(all(closed_tree(Path(root),names)==inventories[root]for root,names in q['closed_directories'].items()),'all original input directories unchanged')
  fsync_dir(staging);fsync_dir(audit);publish(staging,target);published=True
  need(closed_tree(target,files)==sorted(files)and all((target/n).read_bytes()==b for n,b in sorted(files.items())),'complete whole27 post-publication readback')
  report=dict(proof,runtime_input_readback=R.records,all_outputs_whole_readback=True,all_inverse_checks_before_creation=True,output_rows={n:dict(path=str(target/n),**pin(b))for n,b in sorted(files.items())},stage_atomic_publish_completed=True,audit_output=str(audit))
  rr=encoded(report);write(audit,'REPORT.json',rr)
  handoff=encoded(dict(schema='r54.matching-inspection.source-stage-install-handoff.v2',status=proof['status'],report=dict(path=str(audit/'REPORT.json'),**pin(rr)),stage=str(target),manifest=dict(path=str(target/'CONTROL_MANIFEST.json'),**pin(files['CONTROL_MANIFEST.json'])),outer_launch=q['outer_launch'],current_endpoint=q['current_endpoint'],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None))
  write(audit,'HANDOFF.json',handoff);closed_tree(audit,{'REQUEST.original.json','SOURCE_EXECUTION_ARGS.json','REPORT.json','HANDOFF.json'})
  fsync_dir(audit);signal.alarm(0)
  print(json.dumps(dict(status=proof['status'],stage=str(target),report=dict(path=str(audit/'REPORT.json'),**pin(rr)),handoff=dict(path=str(audit/'HANDOFF.json'),**pin(handoff)),complete_files=27,full_SOURCE_admission=None),sort_keys=True),flush=True)
 except BaseException as error:
  signal.alarm(0)
  if audit.is_dir()and not os.path.lexists(audit/'FAILURE.json'):
   try:write(audit,'FAILURE.json',encoded(dict(status='FAIL_WITH_DURABLE_STATE_RETAINED',error_type=type(error).__name__,error=str(error),stage_publish_completed=published,stage_exists=os.path.lexists(target),staging_exists=os.path.lexists(staging),all_original_inputs_untouched=True,no_overwrite_or_delete=True)));fsync_dir(audit)
   except BaseException:pass
  raise


INSTALL_SPEC_PIN={"bytes":418175,"sha256":"952dccab6628f46d0f7b5d5cb7cc14bc4e281ce713ac00d95558ed35a7205366"}
INSTALL_PACKET_PIN={"bytes":430560,"sha256":"3a258f0d137eeb2c851b7cb156d4698cde144db7c6b5608744e47a0efcec7155"}
if False and __name__=="__main__":install_main()


# Exact original filesystem functions and install_main are retained by the builder.
def unified_normalize_inverse(v):
 x=copy.deepcopy(v)
 for side in("before","after"):
  if "whole_utf8"not in x[side]:x[side]["whole_utf8"]=x[side].pop("text")
 return x

def unified_source_inverse(v,before=None,after=None):
 x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
 if before is not None:need(a==before,"entire required original source side")
 if after is not None:need(b==after,"entire required current source side")
 return install_inverse(x,a,b)

def unified_json_inverse(v,before=None,after=None):
 x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
 if before is not None:need(a==before,"whole metadata original endpoint")
 if after is not None:need(b==after,"whole metadata current endpoint")
 need(pin(a)==ident(x["before"])and pin(b)==ident(x["after"]),"complete metadata endpoint hashes")
 first=parse(a);last=parse(b);need(encoded(first)==a and encoded(last)==b,"canonical complete metadata bytes")
 def apply(value,steps,forward):
  value=copy.deepcopy(value)
  for e in steps:
   path=e["path"];old,new=(e.get("before"),e.get("after"))if forward else(e.get("after"),e.get("before"))
   old_exists=e.get("before_exists",True)if forward else e.get("after_exists",True)
   new_exists=e.get("after_exists",True)if forward else e.get("before_exists",True)
   if not path:need(old_exists and new_exists and value==old,"whole root metadata edit");value=copy.deepcopy(new);continue
   parent=value
   for k in path[:-1]:parent=parent[k]
   key=path[-1];exists=(key in parent)if type(parent)is dict else(type(key)is int and 0<=key<len(parent))
   need(exists==old_exists and(not exists or parent[key]==old),"exact metadata path old value")
   if new_exists:parent[key]=copy.deepcopy(new)
   else:del parent[key]
  return value
 need(encoded(apply(first,x["edits"],True))==b and encoded(apply(last,list(reversed(x["edits"])),False))==a,"entire path-based metadata forward and reverse")
 return dict(before=pin(a),after=pin(b),steps=len(x["edits"]),whole_forward_inverse=True)

def unified_function(raw,name,last=False):
 source=raw.decode();nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))and n.name==name]
 need(nodes and(last or len(nodes)==1),"complete uniquely selected source function "+name)
 n=nodes[-1]if last else nodes[0];lines=source.splitlines(keepends=True)
 return "".join(lines[n.lineno-1:n.end_lineno]).encode()

def unified_producer_inverses(bundle,files,cached,q):
 p={n:parse(s.encode())for n,s in bundle["producer_proofs"].items()};checks=[]
 need(set(p)=={"Core","Task","Manifest","Physical","Shared","QueryIntegration","QueryTask","QueryModel"},"all eight complete producer inverse authorities")
 for name,target,steps in(("Core","FULL_SEMANTIC_CORE_CURRENT.py",6),("Task","CORE_GROUP_TASK_CURRENT.py",4)):
  c,_=unified_source_inverse(p[name],after=files[target]);need(c["steps"]==steps,"all original producer edits");checks.append(dict(name=name,**c))
 c=unified_json_inverse(p["Manifest"],after=files["CURRENT_ASSETS.json"]);need(c["steps"]==3,"all three exact Owner134/Adjoint asset edits");checks.append(dict(name="Manifest",**c))
 for name,target,append_key in(("Physical","CURRENT_PHYSICAL_GATE.py","whole_prefix_append"),("Shared","CURRENT_TARGET_INTEGRATION.py","whole_append")):
  v=p[name];x=unified_normalize_inverse(v);a=x["before"]["whole_utf8"].encode();b=x["after"]["whole_utf8"].encode()
  e=dict(v[append_key],input=pin(a),output=pin(b));c,_=unified_source_inverse(dict(x,edits=[e]),after=files[target])
  need(e["before"]==""and e["offset"]==len(a)and b.startswith(a),"entire original control remains a byte-equal prefix")
  checks.append(dict(name=name+"/complete-prefix",**c))
  functions=[("physical_gate","current_gate_function_before","current_gate_function_after","current_gate_function_edits",8)]if name=="Physical"else[
   ("verify_semantic_construction","semantic_function_before","semantic_function_after","semantic_function_edits",7),
   ("finalize_static_endpoint","finalizer_before","finalizer_after","finalizer_edit",1)]
  for function,bk,ak,ek,count in functions:
   edits=v[ek]if type(v[ek])is list else[v[ek]];fv=dict(before=v[bk],after=v[ak],edits=edits);c,_=unified_source_inverse(fv)
   first=unified_normalize_inverse(fv)["before"]["whole_utf8"].encode();last=unified_normalize_inverse(fv)["after"]["whole_utf8"].encode()
   need(unified_function(a,function,last=True).rstrip(b"\n")==first.rstrip(b"\n")and unified_function(b,function,last=True).rstrip(b"\n")==last.rstrip(b"\n")and c["steps"]==count,"complete original/current function and every producer edit")
   checks.append(dict(name=name+"/"+function,**c))
 query_rel={"QueryIntegration":"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py","QueryTask":"query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py","QueryModel":"query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"}
 for name,rel in query_rel.items():
  target=cached[q["query_root"]+"/"+rel];c,states=unified_source_inverse(p[name],after=target)
  need(c["steps"]=={"QueryIntegration":36,"QueryTask":18,"QueryModel":3}[name],"all original cumulative Query producer edits")
  if name!="QueryModel":
   n="PAGE_CURSOR_QUERY_INTEGRATION.py"if name=="QueryIntegration"else"PAGE_CURSOR_QUERY_GROUP_TASK.py"
   need(files[n]==target and cached[q["original_stage"][n]["path"]]in states,"actual original stage is a complete cumulative Query state")
  checks.append(dict(name=name,**c))
 return checks

def unified_stable_actual(v,unique_count,ordered_count,runtime_count,extra_rows=()):
 rows=v["whole_input_rows"];ordered=v.get("ordered_whole_reads",v.get("ordered_whole_input_reads"))
 need(len(rows)==unique_count and len({r["path"]for r in rows})==unique_count and len(ordered)==v["whole_reads"]==ordered_count and len(v["runtime_input_readback"])==runtime_count,"every actual full unique/ordered/runtime population")
 expected={r["path"]:row(r)for r in rows};versions={};observed=[]
 for rec in v["runtime_input_readback"]:
  e=row(rec["input"]);version=rec["version"]
  need(expected.get(e["path"])==e and rec["result"]==ident(e),"each actual full read identity belongs to complete unique inputs")
  need(set(version)=={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}and all(type(x)is int for x in version.values())and version["st_size"]==e["bytes"],"all original exact POSIX integer fields")
  need(e["path"]not in versions or versions[e["path"]]==version,"all complete actual before/after versions equal")
  versions[e["path"]]=version;observed.append(dict(input=e,result=ident(e)))
 def normalized(x):return dict(input=x["input"],result=x["result"])if"input"in x else dict(input=x,result=ident(x))
 sequence=[normalized(x)for x in ordered]+[dict(input=r,result=ident(r))for r in extra_rows]+[dict(input=expected[p],result=ident(expected[p]))for p in sorted(expected)]
 need(observed==sequence and set(versions)==set(expected),"all complete actual ordered reads and final sorted rereads")
 return dict(unique_inputs=unique_count,ordered_reads=ordered_count,runtime_reads=runtime_count,all_original_integer_versions_preserved=True,all_ordered_read_identities_equal=True)

def unified_validate_actual(q,files,cached):
 def doc(k):return parse(cached[q["actual_reports"][k]["path"]])
 sr,sh,cr,ch,qr,ow,previous=(doc(k)for k in("source110_report","source110_handoff","client_report","client_handoff","query_report","owner_adjoint_report","previous_install_report"))
 need(sr["status"]=="PASS_COMPLETE110_PREPARED_INPUT_BYTES_ONLY"and sr["source_members"]==110 and sr["unchanged_members"]==109 and sr["all_outputs_whole_readback"]is True,"actual complete unified110 materialization")
 need(sr["output_rows"]==q["source110_outputs"]and len(sr["output_rows"])==120 and sr["source_index"]==q["current_endpoint"]["source_index"],"all120 whole current source payload rows")
 need(sh["report"]==q["actual_reports"]["source110_report"]and sh["source_index"]==sr["source_index"]and sh["status"]==sr["status"]and sh["ready_for_SOURCE_execution"]is False,"actual unqualified source110 handoff")
 need(sr["models_executed"]is False and sr["source_compiler_linker_native_executed"]is False and sr["full_SOURCE_admission"]is None,"current source bytes are not a SOURCE qualification")
 source_review=unified_stable_actual(sr,115,230,345)
 need(cr["status"]=="PASS_COMPLETE_CLIENT_INPUT_DERIVATION_ONLY"and cr["all_complete_inverse_checks_before_creation"]is True and cr["all_outputs_whole_readback"]is True,"actual complete current Client materialization")
 need(cr["output_rows"]==q["client_outputs"]and len(cr["output_rows"])==17 and sorted(cr["output_rows"])==cr["complete_output_names"],"all17 complete actual Client payloads")
 need(ch["report"]==q["actual_reports"]["client_report"]and ch["status"]==cr["status"]and ch["prepared_handoff"]==q["client_outputs"]["CLIENT_INPUT_HANDOFF.prepared.json"]and ch["derivation"]==q["client_outputs"]["CLIENT_INPUT_DERIVATION.json"],"whole actual Client handoff and derivation")
 for key in("SOURCE_executed","model_executed","native_executed","ready_for_SOURCE_execution"):need(cr[key]is False,"Client actual preparation boundary")
 for key in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"):need(cr[key]is None and ch[key]is None,"no transferred Client qualification")
 client_review=unified_stable_actual(cr,505,1528,2038,q["client_extra_runtime_reads"])
 need(qr["status"]=="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY"and qr["written_files"]==q["query_written"]and len(qr["written_files"])==27,"actual complete Query27 payloads")
 need(qr["asset_binding"]==q["query_binding"]and len(qr["all27_complete_readbacks"])==27 and all(r["entire_bytes_read"]is True and q["query_written"][r["name"]]==r["row"]for r in qr["all27_complete_readbacks"]),"all27 complete actual Query readbacks")
 need(len(qr["AST"])==8 and len(qr["inputs"])==31 and qr["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),"all original Query installation inputs/AST/resources")
 need(all(qr[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and qr["full_SOURCE_admission"]is None,"no inherited Query qualification")
 need(ow["status"]=="PASS_TWO_COMPLETE_OWNER_ADJOINT_MODULES_MATERIALIZED_ONLY"and ow["written_files"]==q["owner_adjoint_outputs"]and ow["file_count"]==2 and ow["complete_bytes"]==53594,"actual complete two fixed Owner/Adjoint source modules")
 need(ow["closed_names"]==sorted(q["owner_adjoint_outputs"])and len(ow["all2_complete_readbacks"])==2 and all(r["entire_bytes_read"]is True and q["owner_adjoint_outputs"][r["name"]]==r["row"]for r in ow["all2_complete_readbacks"]),"all two module whole readbacks and closed inventory")
 for k in("all2_AST_compiled_without_execution","all_complete_source_utf8_bytes_preserved","all_validation_before_creation","atomic_directory_publish"):need(ow[k]is True,"complete actual module installation "+k)
 need(all(ow[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and ow["full_SOURCE_admission"]is None,"module preparation is not SOURCE/model execution")
 need(cr["materialization_resource"]==sr["materialization_resource"]==ow["materialization_resource"]==q["resource"],"original15/30/35/256MiB installation budgets")
 need(previous["status"]=="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY"and previous["output_rows"]==q["original_stage"]and len(previous["output_rows"])==27 and previous["stage_atomic_publish_completed"]is True and previous["all_outputs_whole_readback"]is True,"whole actual prior27 installation authority")
 need(previous["current_SOURCE_input_count"]==347 and previous["current_SOURCE_input_bytes"]==157860302 and previous["SOURCE_resource"]==q["SOURCE_resource"]and previous["outer_resource"]==q["outer_resource"]and previous["materialization_resource"]==q["resource"],"prior original budgets and complete population retained as historical evidence")
 previous_review=unified_stable_actual(previous,605,613,1218)
 need(all(previous[k]is None for k in("full_SOURCE_admission","cold_qualification","original32_qualification","full3043_qualification"))and all(previous[k]is False for k in("SOURCE_executed","model_executed","native_executed")),"original installation is not current SOURCE acceptance")
 return dict(reports=q["actual_reports"],source110_actual=source_review,Client_actual=client_review,Query_complete_payloads=27,Owner_Adjoint_complete_modules=2,prior_install_actual=previous_review,
  all_complete_actual_report_bytes_pinned=True,all_historical_failure_fields_preserved_in_whole_prior_report=True,historical_failure_controllers_reexecuted=False,qualification_transferred=False)

def unified_validate_preloads(q,cached):
 need(len(q["actual_preloads"])==len(q["bundle_parts"])==5,"all five actual transport closures");checked=[]
 for i,entry in enumerate(q["actual_preloads"]):
  need(set(entry)=={"request","report","part"}and entry["part"]==q["bundle_parts"][i],"exact actual preload role")
  raw=cached[entry["request"]["path"]];x=parse(raw);v=parse(cached[entry["report"]["path"]]);part=entry["part"]
  need(x["schema"]=="r54.unified.complete-source27.one-part-preload.v1"and x["part_index"]==i and x["part_count"]==5 and x["create_only"]is True and x["expected_version"]=="absent"and x["no_overwrite_or_delete"]is True,"complete exact original create-only request")
  need(x["bundle"]==q["complete_bundle"]and x["files"]==[dict(name=Path(part["path"]).name,row=part,utf8=cached[part["path"]].decode())],"whole actual preload payload and full bundle identity")
  need(x["directory"]==str(Path(part["path"]).parent)and x["parent"]==q["parent"]and x["materialization_resource"]==q["resource"],"fixed actual preload namespace/resource")
  need(v["status"]=="PASS_ONE_EXACT_SOURCE_BUNDLE_PART_ONLY"and v["file_count"]==1 and v["complete_bytes"]==part["bytes"]and v["written_files"]=={Path(part["path"]).name:part},"one complete actually published part")
  need(v["request"]==entry["request"]and v["directory"]==x["directory"]and v["closed_names"]==x["closed_names"]==[Path(part["path"]).name],"all actual transport request/report/member links")
  need(v["all1_complete_readbacks"]==[dict(name=Path(part["path"]).name,row=part,entire_bytes_read=True)]and v["part_index"]==i and v["part_count"]==5 and v["complete_bundle"]==q["complete_bundle"],"entire actual postpublication readback and ordered aggregate binding")
  for k in("atomic_directory_publish","all_validation_before_creation","all_complete_part_utf8_bytes_preserved"):need(v[k]is True,"complete actual preload invariant")
  need(v["entire_bundle_decoded"]is False and v["materialization_resource"]==q["resource"]and all(v[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and v["full_SOURCE_admission"]is None,"transport remains exactly part-only and unqualified")
  checked.append(entry)
 return checked

def unified_validate_aliases(q,files,cached):
 io=parse(files["IO_BINDINGS.json"]);a=parse(cached[q["aliases"]["path"]]);d=parse(cached[q["directories"]["path"]])
 need(io["read_aliases"]==q["aliases"]and io["directory_aliases"]==q["directories"]and a["schema"]==io["read_alias_schema"]and d["schema"]==io["directory_alias_schema"],"whole unchanged original alias and directory authorities")
 need(len(a["aliases"])==io["input_count"]==1046 and io["input_bytes"]==249582537 and d["complete_file_aliases"]==q["aliases"]and len(d["directories"])==io["directory_count"]==169,"all original fixed alias and directory populations")
 mapping={};physical={}
 for x in a["aliases"]:
  need(set(x)=={"logical","actual","complete_bytes_equal","evidence"}and x["complete_bytes_equal"]is True,"complete original alias record")
  l,r=row(x["logical"]),row(x["actual"]);need(ident(l)==ident(r)and r["path"]==io["input_root"]+"/logical"+l["path"],"whole exact one-to-one physical alias")
  need(l["path"]not in mapping and r["path"]not in physical,"unique complete original alias keys");mapping[l["path"]]=x;physical[r["path"]]=r
 need(sum(r["bytes"]for r in physical.values())==249582537,"all original alias bytes")
 current=[]
 for e in io["current_inputs"]:
  row(e)
  if e["path"]in mapping:
   x=mapping[e["path"]];need(x["logical"]==e,"logical current input exact original authority");r=x["actual"]
  else:r=e
  need(not r["path"].startswith("/home/qian-qi/"),"every legacy logical input has a recorded exact actual alias");current.append(r)
 need(pin(encoded(current))==q["current_input_actual_identity"]and len(current)==io["current_input_count"]==1191 and sum(r["bytes"]for r in current)==io["current_input_bytes"]==365517152,"all1191 logical/physical input identities and whole byte totals")
 need(pin(encoded(sorted(physical.values(),key=lambda r:r["path"])))==q["original_alias_actual_identity"],"all1046 original physical input rows remain in complete read closure")
 fixed={r["path"]:r for r in q["fixed_inputs"]}
 for r in current+list(physical.values()):need(fixed.get(r["path"])==r,"all full current and original input roles are actually read")
 need(len(d["closed_scopes"])==10 and {r["name"]:r["expected_count"]for r in d["closed_scopes"]}==io["closed_scope_counts"],"all ten whole original directory scopes")
 for scope in d["closed_scopes"]:
  names=scope["expected_relative_files"];need(names==scope["actual_relative_files"]==sorted(set(names))and len(names)==scope["expected_count"]and scope["all_real_rglob_files_checked"]is True,"full unchanged original closed inventory")
  need(q["closed_directories"].get(scope["actual"])==names,"all original whole directories checked by unchanged closed_tree")
 return dict(original_alias_count=1046,original_alias_bytes=249582537,current_input_count=1191,current_input_bytes=365517152,whole_original_directories=169,closed_original_scopes=10,complete_actual_input_alias_rows=current)

def unified_constants(raw):
 result={}
 for n in ast.parse(raw).body:
  if isinstance(n,(ast.Assign,ast.AnnAssign)):
   targets=n.targets if isinstance(n,ast.Assign)else[n.target]
   for target in targets:
    if isinstance(target,ast.Name):
     try:
      value=n.value
      if isinstance(value,ast.Call)and isinstance(value.func,ast.Attribute)and isinstance(value.func.value,ast.Name)and value.func.value.id=="json"and value.func.attr=="loads"and len(value.args)==1 and not value.keywords:
       text=ast.literal_eval(value.args[0]);need(type(text)is str,"literal JSON constant");result[target.id]=parse(text.encode())
      elif isinstance(value,ast.Call)and isinstance(value.func,ast.Name)and value.func.id=="dict"and not value.args and all(k.arg is not None for k in value.keywords):result[target.id]={k.arg:ast.literal_eval(k.value)for k in value.keywords}
      else:result[target.id]=ast.literal_eval(value)
     except(ValueError,TypeError):pass
 return result

def unified_validate_stage(q,files,bundle,cached):
 original={n:cached[r["path"]]for n,r in q["original_stage"].items()};old_manifest=parse(original["CONTROL_MANIFEST.json"]);manifest=parse(files["CONTROL_MANIFEST.json"])
 need(set(files)==set(original)==set(manifest["files"])|{"CONTROL_MANIFEST.json"}==set(old_manifest["files"])|{"CONTROL_MANIFEST.json"}and len(files)==27,"all27 original and current complete stage roles")
 need(all(pin(original[n])==p for n,p in old_manifest["files"].items())and all(pin(files[n])==p for n,p in manifest["files"].items()),"whole original and current manifest payloads")
 changed={n for n in files if files[n]!=original[n]};need(changed==set(bundle["proofs"])and len(changed)==18,"all18 complete declared stage changes")
 checks=[]
 for n,text in sorted(bundle["proofs"].items()):
  v=parse(text.encode())
  if n.endswith(".json"):c=unified_json_inverse(v,original[n],files[n])
  else:c,_=unified_source_inverse(v,original[n],files[n])
  checks.append(dict(name=n,**c))
 need(all(files[n]==original[n]for n in files if n not in changed),"all nine unchanged original controls remain byte exact")
 producer_checks=unified_producer_inverses(bundle,files,cached,q);syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith(".py"):ast.parse(b);compile(b,n,"exec");syntax.append(n)
 need(len(syntax)==16,"all16 full Python AST and compile checks")
 ci=parse(files["CURRENT_INPUTS.json"]);io=parse(files["IO_BINDINGS.json"]);run=parse(files["RUN_SOURCE_INPUTS.json"]);assets=parse(files["CURRENT_ASSETS.json"]);static=parse(files["CURRENT_STATIC_REQUEST.json"])
 query=parse(bundle["query_contract"].encode());component=parse(bundle["component_contract"].encode());packet=parse(files["PAGE_CURSOR_QUERY_INPUTS.json"]);binding=parse(files["QUERY_ASSET_UNIT_BINDING.json"])
 need(ci["resource"]==io["resource"]==assets["resource"]==manifest["resource"]==query["resource"]==component["source_resource"]==packet["resource"]==q["SOURCE_resource"],"all complete original SOURCE180s/2GiB envelopes")
 need({k:run["stage"][k]for k in q["SOURCE_resource"]}==q["SOURCE_resource"]and {k:q["outer_args"][k]for k in q["outer_resource"]}==q["outer_resource"],"original inner and outer execution budgets")
 need(ci["current_endpoint"]==io["current_endpoint"]==static["current_endpoint"]==query["current_endpoint"]==packet["current_endpoint"]==binding["current_endpoint"]==q["current_endpoint"],"every entire current endpoint consumer agrees")
 need(run["stage"]["unit"]==assets["source_unit"]==query["unit"]==component["source_unit"]==packet["unit"]==binding["unit"]==q["unit"]and run["stage"]["name"]==query["stage_name"]==component["stage_name"]==packet["stage_name"]==q["stage_name"],"all full exact stage/unit identities")
 need(run["actual_output"]==io["actual_output"]==component["source_actual"]==q["actual_output"]and run["proposal_output"]==io["source_output"]==component["source_proposal"]==q["proposal_output"]and io["stage_root"]==component["stage"]==q["stage"],"all fresh independent output namespaces")
 for k,n in(("source","SOURCE_CURRENT.py"),("support","CURRENT_SOURCE_SUPPORT.py"),("core_assets","CURRENT_ASSETS.json"),("static_request","CURRENT_STATIC_REQUEST.json")):need(ci[k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed SOURCE interface "+k)
 for k,n in(("core","FULL_SEMANTIC_CORE_CURRENT.py"),("core_task","CORE_GROUP_TASK_CURRENT.py"),("helper","CURRENT_TARGET_INTEGRATION.py")):need(ci["modules"][k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed module "+k)
 for k in("query","query_task"):need(ci["modules"][k]==query["modules"][k]and cached[ci["modules"][k]["path"]]==files["PAGE_CURSOR_QUERY_INTEGRATION.py"if k=="query"else"PAGE_CURSOR_QUERY_GROUP_TASK.py"],"complete actual Query module reused")
 need(ci["query_inputs"]==query["query_inputs"]and ci["query_asset_manifest"]==query["query_asset_manifest"]==q["query_binding"],"actual Query input and binding identities")
 need(cached[q["query_binding"]["path"]]==files["QUERY_ASSET_UNIT_BINDING.json"]and cached[ci["query_inputs"]["path"]]==files["PAGE_CURSOR_QUERY_INPUTS.json"],"two complete actual Query metadata copies")
 need(run["io_bindings"]==manifest["explicit_io_settings"]==dict(path=q["stage"]+"/IO_BINDINGS.json",**pin(files["IO_BINDINGS.json"])),"whole installed IO authority")
 need(static["helper"]==ci["modules"]["helper"]and static["physical_gate"]==dict(path=q["stage"]+"/CURRENT_PHYSICAL_GATE.py",**pin(files["CURRENT_PHYSICAL_GATE.py"])),"whole shared and physical gates explicitly bound")
 constants={n:unified_constants(files[n])for n in("RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","CURRENT_SOURCE_SUPPORT.py")};outer=constants["RUN_SOURCE_CURRENT.py"]
 need(outer["EP"]==q["current_endpoint"]and outer["COUNTS"]==q["physical_counts"]and outer["SOURCE_CURRENT"]==pin(files["SOURCE_CURRENT.py"])and outer["SUPPORT"]==pin(files["CURRENT_SOURCE_SUPPORT.py"]),"all whole outer control identities")
 need(outer["CONTROL_PINS"]=={k:ident(r)for k,r in ci["modules"].items()}and ci["core_assets"]==dict(path=q["stage"]+"/CURRENT_ASSETS.json",**pin(files["CURRENT_ASSETS.json"])),"all complete outer module/asset identities")
 need(constants["AI_SOURCE_IO.py"]["QUERY_PIN"]==pin(files["PAGE_CURSOR_QUERY_INTEGRATION.py"])and constants["AI_SOURCE_IO.py"]["SSA_PIN"]==ident(q["query_written"]["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"]),"entire Query and SSA adapter bodies")
 need(query["asset_count"]==22 and query["asset_total_bytes"]==705375 and len(query["all26_control_rows"])==26 and query["all26_total_bytes"]==1487648 and len(query["endpoint_read_rows"])==469,"all original Query asset/control/endpoint populations")
 need(component["current_asset_count"]==46 and component["current_asset_bytes"]==106148052 and component["current_collection_roles"]==131 and component["original_base_collection_roles"]==85 and component["owner_function_rows"]==134 and component["owner_helper_rows"]==14,"entire explicit Core/Owner134 collection")
 def collect(v,rows):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    r=row({k:v[k]for k in("path","bytes","sha256")});need(r["path"]not in rows or rows[r["path"]]==r,"one immutable embedded current asset");rows[r["path"]]=r
   for x in v.values():collect(x,rows)
  elif type(v)is list:
   for x in v:collect(x,rows)
 asset_rows={};collect(assets,asset_rows)
 need([asset_rows[k]for k in sorted(asset_rows)]==component["all_current_asset_rows"]and len(asset_rows)==46 and sum(r["bytes"]for r in asset_rows.values())==106148052,"all46 complete Core asset rows")
 need({r["path"]:{k:r[k]for k in("path","bytes","sha256")}for r in component["exact_external_module_rows"]}=={r["path"]:r for r in q["owner_adjoint_outputs"].values()},"two actually materialized modules are exact current Core assets")
 current={r["path"]:r for r in io["current_inputs"]}
 for r in component["all_current_asset_rows"]+query["all26_control_rows"]+query["endpoint_read_rows"]:need(current.get(r["path"])==r,"every Core/Query fixed read remains declared")
 shared=unified_constants(files["CURRENT_TARGET_INTEGRATION.py"])["K"]
 need(pin(encoded(static["matching_revision"]))==shared["matching_revision"]and shared["source_index"]==q["current_endpoint"]["source_index"]and shared["original_index"]==q["current_endpoint"]["original_index"],"entire unified lineage pin consumed by bound original shared gate")
 return dict(direct=checks,producer=producer_checks,AST=syntax,all_current_consumers_exact=True)

def install_expand(packet,read_row):
 import base64,zlib
 need(type(packet)is dict and set(packet)=={"request"},"complete unified installation packet")
 q=packet["request"];need(pin(encoded(q))==INSTALL_SPEC_PIN and q["ready"]is True and q["schema"]=="r54.unified.complete-source27.install-request.v1","entire ready frozen unified installation authority")
 need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)and q["SOURCE_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and q["outer_resource"]==dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),"all original installation and complete SOURCE budgets")
 parts=q["bundle_parts"];need(len(parts)==5 and len({r["path"]for r in parts})==5 and all(r in q["fixed_inputs"]for r in parts),"all five distinct fixed whole transport inputs");values=[]
 for r in parts:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"whole exact part");values.append(b)
 joined=b"".join(values);need(pin(joined)==q["complete_bundle"]["base64"]and parts==q["complete_bundle"]["parts"],"whole ordered aggregate identity")
 packed=base64.b64decode(joined,validate=True);need(pin(packed)==q["complete_bundle"]["compressed"],"entire compressed SOURCE bundle")
 d=zlib.decompressobj();raw=d.decompress(packed,q["complete_bundle"]["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["complete_bundle"]["decoded"],"whole bounded single-stream SOURCE bundle")
 bundle=parse(raw);need(set(bundle)=={"stage","proofs","producer_proofs","query_contract","component_contract","stage_declaration"},"all complete source, inverse, contract and declaration roles")
 files={relative(n):s.encode()for n,s in bundle["stage"].items()}
 need(len(files)==27 and set(files)==set(q["output_pins"])and all(pin(b)==q["output_pins"][n]for n,b in files.items()),"all27 frozen complete SOURCE payloads")
 for key in("proofs","producer_proofs"):need(set(bundle[key])==set(q[key+"_pins"])and all(pin(s.encode())==q[key+"_pins"][n]for n,s in bundle[key].items()),"entire exact inverse population "+key)
 for key in("query_contract","component_contract","stage_declaration"):need(pin(bundle[key].encode())==q[key],"whole frozen "+key)
 return q,files,bundle

def derive_install(read_row,packet):
 q,files,bundle=install_expand(packet,read_row);fixed=q["fixed_inputs"]
 need(len(fixed)==q["fixed_input_count"]and [r["path"]for r in fixed]==sorted({r["path"]for r in fixed})and sum(r["bytes"]for r in fixed)==q["fixed_input_bytes"],"finite complete sorted physical input closure")
 keep=set(q["cache_paths"]);need(keep.issubset({r["path"]for r in fixed}),"bounded metadata cache is a fixed-input subset");cached={};reads=[]
 for r in fixed:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"every complete physical installation input")
  if r["path"]in keep:cached[r["path"]]=b
  reads.append(r)
 aliases=unified_validate_aliases(q,files,cached);actual=unified_validate_actual(q,files,cached);preloads=unified_validate_preloads(q,cached);stage=unified_validate_stage(q,files,bundle,cached)
 need(pin(encoded(q["outer_args"]))==ident(q["outer_launch"])and q["outer_args"]["args"]==["-I","-S","-B",q["stage"]+"/RUN_SOURCE_CURRENT.py"]and q["outer_args"]["cwd"]==q["stage"]and q["outer_args"]["host"]=="ai395"and q["outer_args"]["executable"]=="/usr/bin/python3","whole exact original-resource outer execution projection")
 proof=dict(schema="r54.unified.complete-source27.install-proof.v1",status="PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY",complete_files=27,original_execution_roles=23,additional_shared_roles=3,
  whole_inverse_checks=stage["direct"],complete_producer_inverse_checks=stage["producer"],AST=stage["AST"],all_current_consumers_exact=stage["all_current_consumers_exact"],
  predecessor_actuals=actual,actual_preloads=preloads,complete_original_and_current_alias_closure=aliases,whole_input_rows=reads,predecode_bundle_input_rows=q["bundle_parts"],
  ordered_whole_input_reads=q["bundle_parts"]+reads,whole_reads=len(reads)+5,SOURCE_resource=q["SOURCE_resource"],outer_resource=q["outer_resource"],materialization_resource=q["resource"],
  current_endpoint=q["current_endpoint"],current_SOURCE_input_count=1191,current_SOURCE_input_bytes=365517152,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,
  SOURCE_executed=False,model_executed=False,native_executed=False)
 return files,proof

INSTALL_SPEC_PIN={'bytes': 840729, 'sha256': 'af317623b2911cf908fc889a89061d8148fe63310d8e5ca39462d13a30e69da8'}
INSTALL_PACKET_PIN={'bytes': 864916, 'sha256': '4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425'}
_retry_original_derive=derive_install
_retry_factory={"__name__":"_complete_exact_reader_closure_factory"}
exec(compile(b'"""Derive a fresh SOURCE stage by adding one exact pre-existing Query packet row."""\nimport ast\nimport copy\nimport hashlib\nimport json\nfrom pathlib import Path\n\nH=\'/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1\'\nSPEC_PIN={\'bytes\':840729,\'sha256\':\'af317623b2911cf908fc889a89061d8148fe63310d8e5ca39462d13a30e69da8\'}\nFAILURE_PIN={\'bytes\':3745,\'sha256\':\'2a3c2730b9b90c8cf04e4432a456d733177ad46be13098895d8e08284d3af35b\'}\nROOT=Path(\'/dev/shm/heptatorch-unified-source-retry-v2\')\nORIGINAL=Path(\'/tmp/heptatorch-unified-source-retry-v2\')\n\ndef need(v,m):\n if not v:raise ValueError(m)\ndef pin(b):\n need(type(b)is bytes,\'whole bytes\')\n return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())\ndef pairs(xs):\n d={}\n for k,v in xs:\n  need(k not in d,\'unique JSON key\');d[k]=v\n return d\ndef parse(b):return json.loads(b,object_pairs_hook=pairs)\ndef encoded(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+\'\\n\').encode()\ndef identity(r):return{k:r[k]for k in(\'bytes\',\'sha256\')}\ndef at(v,path):\n for k in path:v=v[k]\n return v\ndef parent(v,path):return at(v,path[:-1]),path[-1]\n\ndef derive_files(before,q,failure_raw):\n need(pin(encoded(q))==SPEC_PIN,\'entire unchanged original installer request\')\n need(set(before)==set(q[\'output_pins\'])and len(before)==27 and all(pin(b)==q[\'output_pins\'][n]for n,b in before.items()),\'all27 original installed whole sources\')\n need(pin(failure_raw)==FAILURE_PIN,\'complete real original SOURCE preflight failure\')\n failure=parse(failure_raw)\n missing=parse(before[\'CURRENT_INPUTS.json\'])[\'query_inputs\']\n need(failure[\'status\']==\'FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS\'\n  and failure[\'error\'][\'type\']==\'AssertionError\'\n  and failure[\'error\'][\'message\']==\'unknown input path is not an owned output \'+missing[\'path\']\n  and failure.get(\'actual_receipt\')is None,\'exact reader-closure failure before the bounded inner call\')\n for k in(\'HIA_interpreter_executed\',\'model_replayed\',\'native_executed\',\'compiler_executed\',\'Torch_executed\',\'full_original_semantic_core_reexecuted\'):need(failure[k]is False,\'no later old execution \'+k)\n need(failure[\'full_SOURCE_admission\']is None,\'failed original SOURCE is not qualified\')\n fixed={r[\'path\']:r for r in q[\'fixed_inputs\']}\n need(len(fixed)==1833 and sum(r[\'bytes\']for r in fixed.values())==503882159 and fixed.get(missing[\'path\'])==missing,\'new declaration is already an original1833 input\')\n need(missing[\'bytes\']==7565 and missing[\'sha256\']==\'79be3b87f04fed5882c96080e2c59845c2e136989d920590f115cf73547c8c30\'\n  and pin(before[\'PAGE_CURSOR_QUERY_INPUTS.json\'])==identity(missing),\'exact existing7565 packet and byte-equal stage copy\')\n old_io=parse(before[\'IO_BINDINGS.json\'])\n need(len(old_io[\'current_inputs\'])==old_io[\'current_input_count\']==1191 and old_io[\'current_input_bytes\']==sum(r[\'bytes\']for r in old_io[\'current_inputs\'])==365517152,\'entire original1191 declared population\')\n need(missing[\'path\']not in{r[\'path\']for r in old_io[\'current_inputs\']},\'exact omitted row\')\n stage=H+\'/r54-unified-matching-copy-phase64-source-controls-v2\'\n actual=H+\'/r54-unified-matching-copy-phase64-source-actual-v2\'\n proposal=H+\'/r54-unified-matching-copy-phase64-source-proposal-v2\'\n audit=H+\'/r54-unified-matching-copy-phase64-source-materialization-v2\'\n replacement={q[\'stage\']:stage,q[\'actual_output\']:actual,q[\'proposal_output\']:proposal}\n files=dict(before);steps={n:[]for n in before}\n def literal(n,a,b):\n  old=files[n];aa=a.encode();bb=b.encode();count=old.count(aa)\n  need(count>0 and aa!=bb,\'nonempty exact literal edit\')\n  new=old.replace(aa,bb)\n  steps[n].append(dict(kind=\'literal\',before=a,after=b,occurrences=count,whole_before=pin(old),whole_after=pin(new)));files[n]=new\n def change(n,path,value,operation=\'set\'):\n  old=files[n];v=parse(old);need(encoded(v)==old,\'original canonical JSON formatting\')\n  p,k=parent(v,path)\n  if operation==\'set\':\n   previous=copy.deepcopy(p[k])\n   if previous==value:return\n   p[k]=copy.deepcopy(value);e=dict(kind=\'json_set\',path=path,before=previous,after=value)\n  elif operation==\'insert\':\n   need(type(p)is list and type(k)is int,\'exact list insertion\')\n   p.insert(k,copy.deepcopy(value));e=dict(kind=\'json_insert\',path=path,after=value)\n  else:raise ValueError(\'unknown exact edit\')\n  new=encoded(v);e.update(whole_before=pin(old),whole_after=pin(new));steps[n].append(e);files[n]=new\n for n in sorted(files):\n  for a,b in replacement.items():\n   if a.encode()in files[n]:literal(n,a,b)\n io=parse(files[\'IO_BINDINGS.json\'])\n index=next((i for i,r in enumerate(io[\'current_inputs\'])if r[\'path\']>missing[\'path\']),len(io[\'current_inputs\']))\n change(\'IO_BINDINGS.json\',[\'current_inputs\',index],missing,\'insert\')\n change(\'IO_BINDINGS.json\',[\'current_input_count\'],1192)\n change(\'IO_BINDINGS.json\',[\'current_input_bytes\'],365524717)\n for key,n in [(\'relation\',\'MODEL_ENTITY_RELOCATION.py\'),(\'binding\',\'MODEL_BINDING_CHECK_RELOCATED.py\'),(\'postcheck\',\'CHECK_MODELS_RELOCATED.py\'),(\'configuration\',\'MODEL_ENTITY_BINDING.json\'),(\'binding_inverse\',\'ORIGINAL_BINDING_WHOLE_INVERSE.json\'),(\'postcheck_inverse\',\'ORIGINAL_POSTCHECK_WHOLE_INVERSE.json\')]:\n  change(\'IO_BINDINGS.json\',[\'model_relocation\',key],dict(path=stage+\'/\'+n,**pin(files[n])))\n for key,n in [(\'helper\',\'CURRENT_TARGET_INTEGRATION.py\'),(\'physical_gate\',\'CURRENT_PHYSICAL_GATE.py\')]:\n  change(\'CURRENT_STATIC_REQUEST.json\',[key],dict(path=stage+\'/\'+n,**pin(files[n])))\n def bind_io(n):\n  s=files[n].decode();tree=ast.parse(s)\n  fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name==\'bind_ai_io\')\n  assignment=next(x for x in fn.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id==\'settings_row\')\n  old=ast.get_source_segment(s,assignment.value)\n  need(ast.literal_eval(assignment.value)==dict(path=stage+\'/IO_BINDINGS.json\',**pin(before[\'IO_BINDINGS.json\'])),\'whole original mapped settings pin\')\n  new=json.dumps(dict(path=stage+\'/IO_BINDINGS.json\',**pin(files[\'IO_BINDINGS.json\'])),sort_keys=True,separators=(\',\',\':\'))\n  literal(n,old,new)\n bind_io(\'SOURCE_CURRENT.py\');bind_io(\'RUN_SOURCE_CURRENT.py\')\n for key,n in [(\'source\',\'SOURCE_CURRENT.py\'),(\'support\',\'CURRENT_SOURCE_SUPPORT.py\'),(\'static_request\',\'CURRENT_STATIC_REQUEST.json\'),(\'core_assets\',\'CURRENT_ASSETS.json\')]:\n  change(\'CURRENT_INPUTS.json\',[key],dict(path=stage+\'/\'+n,**pin(files[n])))\n for key,n in [(\'helper\',\'CURRENT_TARGET_INTEGRATION.py\'),(\'core\',\'FULL_SEMANTIC_CORE_CURRENT.py\'),(\'core_task\',\'CORE_GROUP_TASK_CURRENT.py\')]:\n  change(\'CURRENT_INPUTS.json\',[\'modules\',key],dict(path=stage+\'/\'+n,**pin(files[n])))\n s=files[\'RUN_SOURCE_CURRENT.py\'].decode();tree=ast.parse(s)\n target=next(x for x in tree.body if isinstance(x,ast.Assign)and len(x.targets)==1 and isinstance(x.targets[0],ast.Name)and x.targets[0].id==\'SOURCE_CURRENT\')\n old=ast.get_source_segment(s,target.value);need(ast.literal_eval(target.value)==pin(before[\'SOURCE_CURRENT.py\']),\'whole old SOURCE constant\')\n literal(\'RUN_SOURCE_CURRENT.py\',old,json.dumps(pin(files[\'SOURCE_CURRENT.py\']),sort_keys=True,separators=(\',\',\':\')))\n change(\'RUN_SOURCE_INPUTS.json\',[\'io_bindings\'],dict(path=stage+\'/IO_BINDINGS.json\',**pin(files[\'IO_BINDINGS.json\'])))\n manifest=parse(files[\'CONTROL_MANIFEST.json\'])\n for n in sorted(manifest[\'files\']):change(\'CONTROL_MANIFEST.json\',[\'files\',n],pin(files[n]))\n change(\'CONTROL_MANIFEST.json\',[\'explicit_io_settings\'],dict(path=stage+\'/IO_BINDINGS.json\',**pin(files[\'IO_BINDINGS.json\'])))\n inverses={}\n for n,after in files.items():\n  value=after\n  for e in reversed(steps[n]):\n   need(pin(value)==e[\'whole_after\'],\'complete reverse step after\')\n   if e[\'kind\']==\'literal\':\n    need(value.count(e[\'after\'].encode())==e[\'occurrences\'],\'all exact reversed literal occurrences\')\n    value=value.replace(e[\'after\'].encode(),e[\'before\'].encode())\n   else:\n    data=parse(value);p,k=parent(data,e[\'path\'])\n    need(p[k]==e[\'after\'],\'exact reverse metadata value\')\n    if e[\'kind\']==\'json_insert\':p.pop(k)\n    else:p[k]=e[\'before\']\n    value=encoded(data)\n   need(pin(value)==e[\'whole_before\'],\'complete reverse step before\')\n  need(value==before[n],\'whole inverse restores the entire original file\')\n  if steps[n]:\n   inverses[n]=encoded(dict(schema=\'r54.unified.source-retry-v2.whole-file-inverse.v1\',before=dict(**pin(before[n]),utf8=before[n].decode()),after=dict(**pin(after),utf8=after.decode()),edits=steps[n],whole_reverse_replayed=True))\n need(files[\'AI_SOURCE_IO.py\']==before[\'AI_SOURCE_IO.py\'],\'entire original IO implementation remains unchanged\')\n new_io=parse(files[\'IO_BINDINGS.json\'])\n need(new_io[\'current_inputs\']==sorted(old_io[\'current_inputs\']+[missing],key=lambda r:r[\'path\'])\n  and[new for new in new_io[\'current_inputs\']if new[\'path\']!=missing[\'path\']]==old_io[\'current_inputs\'],\'all1191 original rows remain byte-equivalent and in original order\')\n need(len(new_io[\'current_inputs\'])==new_io[\'current_input_count\']==1192\n  and sum(r[\'bytes\']for r in new_io[\'current_inputs\'])==new_io[\'current_input_bytes\']==365524717,\'complete1192 exact current declaration\')\n for key in(\'resource\',\'input_root\',\'input_count\',\'input_bytes\',\'read_aliases\',\'directory_aliases\',\'directory_count\',\'closed_scope_counts\',\'current_endpoint\'):\n  need(new_io[key]==old_io[key],\'all original non-output IO authority \'+key)\n need(new_io[\'source_output\']==proposal and new_io[\'actual_output\']==actual and new_io[\'stage_root\']==stage,\'three fresh exact roots\')\n ci=parse(files[\'CURRENT_INPUTS.json\']);run=parse(files[\'RUN_SOURCE_INPUTS.json\']);cm=parse(files[\'CONTROL_MANIFEST.json\'])\n need(ci[\'query_inputs\']==missing and ci[\'query_asset_manifest\']==parse(before[\'CURRENT_INPUTS.json\'])[\'query_asset_manifest\']\n  and files[\'PAGE_CURSOR_QUERY_INPUTS.json\']==before[\'PAGE_CURSOR_QUERY_INPUTS.json\']\n  and files[\'QUERY_ASSET_UNIT_BINDING.json\']==before[\'QUERY_ASSET_UNIT_BINDING.json\'],\'complete original actual Query authority and copies unchanged\')\n need(all(cm[\'files\'][n]==pin(files[n])for n in cm[\'files\'])and set(cm[\'files\'])==set(files)-{\'CONTROL_MANIFEST.json\'},\'all26 full manifest payload identities\')\n need(run[\'stage\'][\'name\']==q[\'stage_name\']and run[\'stage\'][\'unit\']==q[\'unit\']\n  and run[\'stage\'][\'timeout_seconds\']==180 and run[\'stage\'][\'memory_max_bytes\']==2147483648,\'unchanged not-yet-called original inner unit and complete budget\')\n need(run[\'actual_output\']==actual and run[\'proposal_output\']==proposal\n  and run[\'io_bindings\']==cm[\'explicit_io_settings\'],\'all fresh output and IO identities close\')\n need(ci[\'source\']==dict(path=stage+\'/SOURCE_CURRENT.py\',**pin(files[\'SOURCE_CURRENT.py\']))\n  and ci[\'static_request\']==dict(path=stage+\'/CURRENT_STATIC_REQUEST.json\',**pin(files[\'CURRENT_STATIC_REQUEST.json\'])),\'full updated current consumer identities\')\n function_rows=[];changed_functions={}\n for n,b in files.items():\n  if n.endswith(\'.py\'):\n   old_tree,new_tree=ast.parse(before[n]),ast.parse(b)\n   old_defs={x.name:ast.get_source_segment(before[n].decode(),x).encode()for x in old_tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}\n   new_defs={x.name:ast.get_source_segment(b.decode(),x).encode()for x in new_tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}\n   need(set(old_defs)==set(new_defs),\'all original complete function/class names\')\n   names=[]\n   for name,body in old_defs.items():\n    same=body==new_defs[name]\n    if not same:names.append(name)\n    function_rows.append(dict(file=n,name=name,before=pin(body),after=pin(new_defs[name]),whole_bytes_unchanged=same))\n   if names:changed_functions[n]=names\n need(changed_functions=={\'RUN_SOURCE_CURRENT.py\':[\'bind_ai_io\'],\'SOURCE_CURRENT.py\':[\'bind_ai_io\']},\'only the two exact path/hash input binders change; every computational function stays byte-identical\')\n outer=copy.deepcopy(q[\'outer_args\']);outer[\'args\'][-1]=stage+\'/RUN_SOURCE_CURRENT.py\';outer[\'cwd\']=stage\n outer[\'idempotency_key\']=\'r54-unified-matching-copy-phase64-source-v2-complete-original-populations-owner134-CPUWeight100\'\n need({k:v for k,v in outer.items()if k not in(\'args\',\'cwd\',\'idempotency_key\')}=={k:v for k,v in q[\'outer_args\'].items()if k not in(\'args\',\'cwd\',\'idempotency_key\')},\'only exact outer path/id metadata changes\')\n proof=dict(schema=\'r54.unified.source-retry-v2.complete-reader-closure-derivation.v1\',status=\'PASS_PREPARED_EXACT_ONE_ROW_READER_CLOSURE_ONLY\',\n  prior_actual_failure=FAILURE_PIN,original_stage=q[\'stage\'],stage=stage,actual_output=actual,proposal_output=proposal,audit=audit,\n  original_inner_stage_name=q[\'stage_name\'],original_inner_unit=q[\'unit\'],inner_was_not_called_in_prior_actual=True,\n  original_complete_installer_inputs=1833,original_complete_installer_bytes=503882159,\n  original_current_inputs=1191,original_current_input_bytes=365517152,current_inputs=1192,current_input_bytes=365524717,\n  exactly_one_added_row=missing,added_row_already_in_original1833=True,stage_copy_byte_equal=True,all1191_original_rows_unchanged=True,\n  original_AliasIO_whole_bytes=pin(files[\'AI_SOURCE_IO.py\']),unknown_input_refusal_unchanged=True,\n  output_pins={n:pin(b)for n,b in sorted(files.items())},whole_inverses={n:pin(b)for n,b in sorted(inverses.items())},\n  complete_function_rows=function_rows,changed_functions=changed_functions,original_SOURCE_resource=q[\'SOURCE_resource\'],original_outer_resource=q[\'outer_resource\'],\n  current_endpoint=q[\'current_endpoint\'],physical_runtime={\'bytes\':15711275,\'sha256\':\'1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755\'},\n  matching_client={\'bytes\':199374,\'sha256\':\'05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd\'},\n  SOURCE_executed=False,full_SOURCE_admission=None,actual_cold=None,actual_native=None)\n return files,inverses,encoded(proof),encoded(outer)\n\ndef local_main():\n bundle_raw=(ORIGINAL/\'ORIGINAL_COMPLETE_BUNDLE.json\').read_bytes()\n need(pin(bundle_raw)=={\'bytes\':10613024,\'sha256\':\'aed87faed144fc68e07c4817204a7985a8cdf66f1fd7665245b6db5040eb5eae\'},\'whole actual original installation bundle\')\n packet_raw=Path(\'/tmp/heptatorch-unified-alias-recovery-actual-v1/inputs/original_request.json\').read_bytes()\n need(pin(packet_raw)=={\'bytes\':864916,\'sha256\':\'4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425\'},\'whole original actual packet\')\n bundle=parse(bundle_raw);before={n:s.encode()for n,s in bundle[\'stage\'].items()}\n failure_raw=(ORIGINAL/\'SOURCE_FAILURE_FINAL_REPORT.json\').read_bytes()\n files,inverses,proof,outer=derive_files(before,parse(packet_raw)[\'request\'],failure_raw)\n def put(p,b):\n  p.parent.mkdir(parents=True,exist_ok=True)\n  if p.exists():need(p.read_bytes()==b,\'existing local derived bytes equal\')\n  else:\n   with p.open(\'xb\')as f:f.write(b)\n for n,b in files.items():put(ROOT/\'stage\'/n,b)\n for n,b in inverses.items():put(ROOT/\'whole-inverses\'/(n+\'.json\'),b)\n put(ROOT/\'STAGE_DERIVATION.json\',proof);put(ROOT/\'SOURCE_EXECUTION_ARGS.json\',outer)\n print(json.dumps(dict(status=\'PASS_EXACT_READER_CLOSURE_DERIVATION_LOCAL_ONLY\',outputs=len(files),changed_files=len(inverses),derivation=pin(proof),outer=pin(outer),H_executed=False)))\n\nif __name__==\'__main__\':local_main()\n',"/immutable/BUILD_SOURCE_RETRY_V2.py","exec"),_retry_factory)
def retry_validate_after(q,files,bundle,cached):
 manifest=parse(files["CONTROL_MANIFEST.json"])
 ci=parse(files["CURRENT_INPUTS.json"]);io=parse(files["IO_BINDINGS.json"]);run=parse(files["RUN_SOURCE_INPUTS.json"]);assets=parse(files["CURRENT_ASSETS.json"]);static=parse(files["CURRENT_STATIC_REQUEST.json"])
 query=parse(bundle["query_contract"].encode());component=parse(bundle["component_contract"].encode());packet=parse(files["PAGE_CURSOR_QUERY_INPUTS.json"]);binding=parse(files["QUERY_ASSET_UNIT_BINDING.json"])
 need(ci["resource"]==io["resource"]==assets["resource"]==manifest["resource"]==query["resource"]==component["source_resource"]==packet["resource"]==q["SOURCE_resource"],"all complete original SOURCE180s/2GiB envelopes")
 need({k:run["stage"][k]for k in q["SOURCE_resource"]}==q["SOURCE_resource"]and {k:q["outer_args"][k]for k in q["outer_resource"]}==q["outer_resource"],"original inner and outer execution budgets")
 need(ci["current_endpoint"]==io["current_endpoint"]==static["current_endpoint"]==query["current_endpoint"]==packet["current_endpoint"]==binding["current_endpoint"]==q["current_endpoint"],"every entire current endpoint consumer agrees")
 need(run["stage"]["unit"]==assets["source_unit"]==query["unit"]==component["source_unit"]==packet["unit"]==binding["unit"]==q["unit"]and run["stage"]["name"]==query["stage_name"]==component["stage_name"]==packet["stage_name"]==q["stage_name"],"all full exact stage/unit identities")
 need(run["actual_output"]==io["actual_output"]==component["source_actual"]==q["actual_output"]and run["proposal_output"]==io["source_output"]==component["source_proposal"]==q["proposal_output"]and io["stage_root"]==component["stage"]==q["stage"],"all fresh independent output namespaces")
 for k,n in(("source","SOURCE_CURRENT.py"),("support","CURRENT_SOURCE_SUPPORT.py"),("core_assets","CURRENT_ASSETS.json"),("static_request","CURRENT_STATIC_REQUEST.json")):need(ci[k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed SOURCE interface "+k)
 for k,n in(("core","FULL_SEMANTIC_CORE_CURRENT.py"),("core_task","CORE_GROUP_TASK_CURRENT.py"),("helper","CURRENT_TARGET_INTEGRATION.py")):need(ci["modules"][k]==dict(path=q["stage"]+"/"+n,**pin(files[n])),"whole installed module "+k)
 for k in("query","query_task"):need(ci["modules"][k]==query["modules"][k]and cached[ci["modules"][k]["path"]]==files["PAGE_CURSOR_QUERY_INTEGRATION.py"if k=="query"else"PAGE_CURSOR_QUERY_GROUP_TASK.py"],"complete actual Query module reused")
 need(ci["query_inputs"]==query["query_inputs"]and ci["query_asset_manifest"]==query["query_asset_manifest"]==q["query_binding"],"actual Query input and binding identities")
 need(cached[q["query_binding"]["path"]]==files["QUERY_ASSET_UNIT_BINDING.json"]and cached[ci["query_inputs"]["path"]]==files["PAGE_CURSOR_QUERY_INPUTS.json"],"two complete actual Query metadata copies")
 need(run["io_bindings"]==manifest["explicit_io_settings"]==dict(path=q["stage"]+"/IO_BINDINGS.json",**pin(files["IO_BINDINGS.json"])),"whole installed IO authority")
 need(static["helper"]==ci["modules"]["helper"]and static["physical_gate"]==dict(path=q["stage"]+"/CURRENT_PHYSICAL_GATE.py",**pin(files["CURRENT_PHYSICAL_GATE.py"])),"whole shared and physical gates explicitly bound")
 constants={n:unified_constants(files[n])for n in("RUN_SOURCE_CURRENT.py","AI_SOURCE_IO.py","CURRENT_SOURCE_SUPPORT.py")};outer=constants["RUN_SOURCE_CURRENT.py"]
 need(outer["EP"]==q["current_endpoint"]and outer["COUNTS"]==q["physical_counts"]and outer["SOURCE_CURRENT"]==pin(files["SOURCE_CURRENT.py"])and outer["SUPPORT"]==pin(files["CURRENT_SOURCE_SUPPORT.py"]),"all whole outer control identities")
 need(outer["CONTROL_PINS"]=={k:ident(r)for k,r in ci["modules"].items()}and ci["core_assets"]==dict(path=q["stage"]+"/CURRENT_ASSETS.json",**pin(files["CURRENT_ASSETS.json"])),"all complete outer module/asset identities")
 need(constants["AI_SOURCE_IO.py"]["QUERY_PIN"]==pin(files["PAGE_CURSOR_QUERY_INTEGRATION.py"])and constants["AI_SOURCE_IO.py"]["SSA_PIN"]==ident(q["query_written"]["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"]),"entire Query and SSA adapter bodies")
 need(query["asset_count"]==22 and query["asset_total_bytes"]==705375 and len(query["all26_control_rows"])==26 and query["all26_total_bytes"]==1487648 and len(query["endpoint_read_rows"])==469,"all original Query asset/control/endpoint populations")
 need(component["current_asset_count"]==46 and component["current_asset_bytes"]==106148052 and component["current_collection_roles"]==131 and component["original_base_collection_roles"]==85 and component["owner_function_rows"]==134 and component["owner_helper_rows"]==14,"entire explicit Core/Owner134 collection")
 def collect(v,rows):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    r=row({k:v[k]for k in("path","bytes","sha256")});need(r["path"]not in rows or rows[r["path"]]==r,"one immutable embedded current asset");rows[r["path"]]=r
   for x in v.values():collect(x,rows)
  elif type(v)is list:
   for x in v:collect(x,rows)
 asset_rows={};collect(assets,asset_rows)
 need([asset_rows[k]for k in sorted(asset_rows)]==component["all_current_asset_rows"]and len(asset_rows)==46 and sum(r["bytes"]for r in asset_rows.values())==106148052,"all46 complete Core asset rows")
 need({r["path"]:{k:r[k]for k in("path","bytes","sha256")}for r in component["exact_external_module_rows"]}=={r["path"]:r for r in q["owner_adjoint_outputs"].values()},"two actually materialized modules are exact current Core assets")
 current={r["path"]:r for r in io["current_inputs"]}
 for r in component["all_current_asset_rows"]+query["all26_control_rows"]+query["endpoint_read_rows"]:need(current.get(r["path"])==r,"every Core/Query fixed read remains declared")
 shared=unified_constants(files["CURRENT_TARGET_INTEGRATION.py"])["K"]
 need(pin(encoded(static["matching_revision"]))==shared["matching_revision"]and shared["source_index"]==q["current_endpoint"]["source_index"]and shared["original_index"]==q["current_endpoint"]["original_index"],"entire unified lineage pin consumed by bound original shared gate")
 return dict(all_original_consumer_predicates_reexecuted=True,whole_original_predicate_block={'bytes': 6022, 'sha256': 'd21d8a6073a0f2be5ff8f6878905570148acadde6112b99a9c26f38be0515fc1'},all27_roles=True,Query22_26_469=True,Core46_131_Owner134=True,original180_420_resources=True)

"""Narrow actual-reader closure retry, run after the entire original installer derivation."""
import base64,zlib

def retry_original_packet(packet):
 need(type(packet)is dict and set(packet)=={"request"},"one complete reader-closure retry packet")
 q=packet["request"]
 need(q["schema"]=="r54.unified.source27.exact-one-row-retry-request.v2"and q["ready"]is True,"bound exact retry authority")
 packed=base64.b64decode(q["original_packet_zlib_base64"],validate=True)
 need(pin(packed)==q["original_packet_compressed"],"complete frozen original request transport")
 d=zlib.decompressobj();raw=d.decompress(packed,864917)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)=={"bytes":864916,"sha256":"4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425"},"entire original actual installation packet")
 prior=parse(raw);old=prior["request"]
 need(pin(encoded(old))==INSTALL_SPEC_PIN,"entire original1833 request remains unchanged")
 need(q["resource"]==old["resource"]and q["SOURCE_resource"]==old["SOURCE_resource"]and q["outer_resource"]==old["outer_resource"],"unchanged15/30/35/256MiB and180/420/2GiB limits")
 need(q["current_endpoint"]==old["current_endpoint"]and q["stage_name"]==old["stage_name"]and q["unit"]==old["unit"],"same historical1cf8/199374 endpoint and not-yet-called inner identity")
 return prior

def retry_component_contract(before,old,new):
 value=before
 for k in("stage","actual_output","proposal_output"):
  a,b=old[k].encode(),new[k].encode()
  need(a in value and a!=b,"exact component root propagation")
  value=value.replace(a,b)
 a,b=parse(before),parse(value)
 need(set(a)==set(b),"all original component contract fields")
 need(b["stage"]==new["stage"]and b["source_actual"]==new["actual_output"]and b["source_proposal"]==new["proposal_output"],"exact three current component roots")
 for k in a:
  if k not in("stage","source_actual","source_proposal","exact_stage_rows"):need(a[k]==b[k],"unchanged component computation and population "+k)
 need(len(a["exact_stage_rows"])==len(b["exact_stage_rows"])==4,"all four component whole bodies")
 for x,y in zip(a["exact_stage_rows"],b["exact_stage_rows"]):
  need(y==dict(x,path=x["path"].replace(old["stage"],new["stage"])),"only component exact locator changes")
 relation=metadata_inverse(before,value)
 need(len(relation["edits"])==4,"three root fields plus one complete four-row component locator list inverse")
 return value,relation

def retry_prior_actual(old,old_files,old_proof,old_records,additional):
 report_raw=additional["prior_install_report"];report=parse(report_raw)
 need(all(report.get(k)==v for k,v in old_proof.items()),"entire freshly recomputed original deterministic install proof equals real prior report")
 extra={"runtime_input_readback","all_outputs_whole_readback","all_inverse_checks_before_creation","output_rows","stage_atomic_publish_completed","audit_output"}
 need(set(report)==set(old_proof)|extra,"complete original actual report schema")
 need(all(report[k]is True for k in("all_outputs_whole_readback","all_inverse_checks_before_creation","stage_atomic_publish_completed"))and report["audit_output"]==old["audit"],"real original complete atomic installation")
 output_rows={n:dict(path=old["stage"]+"/"+n,**pin(b))for n,b in sorted(old_files.items())}
 need(report["output_rows"]==output_rows,"all27 original actual output rows")
 ordered=old["bundle_parts"]+old["fixed_inputs"]+old["fixed_inputs"];records=report["runtime_input_readback"]
 need(len(records)==3671 and [v["input"]for v in records]==ordered,"all3671 real original ordered complete reads")
 versions={};keys={"st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"}
 for v in records:
  r=v["input"];version=v["version"]
  need(v["result"]==ident(r)and set(version)==keys and all(type(t)is int and t>=0 for t in version.values())and version["st_size"]==r["bytes"],"complete original input readback and lossless version integers")
  need(r["path"]not in versions or versions[r["path"]]==version,"every original before/after version unchanged")
  versions[r["path"]]=version
 need(len(versions)==1833 and len(old_records)==1838 and [v["input"]for v in old_records]==old["bundle_parts"]+old["fixed_inputs"],"fresh original all1833 plus five predecode reads")
 for v in old_records:
  need(v["result"]==ident(v["input"])and v["version"]==versions[v["input"]["path"]],"entire actual original1833 versions retained in fresh reads")
 handoff=parse(additional["prior_install_handoff"]);outer=additional["prior_source_launch"]
 need(outer==encoded(old["outer_args"])and pin(outer)==ident(old["outer_launch"]),"original actual SOURCE launch bytes")
 expected=dict(schema="r54.matching-inspection.source-stage-install-handoff.v2",status=old_proof["status"],report=dict(path=old["audit"]+"/REPORT.json",**pin(report_raw)),stage=old["stage"],manifest=output_rows["CONTROL_MANIFEST.json"],outer_launch=old["outer_launch"],current_endpoint=old["current_endpoint"],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 need(handoff==expected,"whole actual original installation handoff")
 failure=parse(additional["source_failure_report"]);failed_handoff=parse(additional["source_failure_handoff"])
 need(failed_handoff["report"]==dict(path=old["actual_output"]+"/FINAL_REPORT.json",**pin(additional["source_failure_report"]))and failed_handoff["status"]==failure["status"]=="FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS","exact full prior failure and handoff relation")
 for k in("actual_cold","actual_native","actual_receipt","actual_model","actual_source","full_SOURCE_admission"):need(failed_handoff[k]is None,"failed execution cannot authorize "+k)
 return dict(original_actual_report=pin(report_raw),original_actual_handoff=pin(additional["prior_install_handoff"]),original_actual_source_launch=pin(outer),prior_source_failure=pin(additional["source_failure_report"]),prior_source_failure_handoff=pin(additional["source_failure_handoff"]),original_deterministic_proof=pin(encoded(old_proof)),all3671_prior_actual_records_verified=True,all1833_prior_versions_equal_fresh_original_reads=True,original27_outputs_exact=True)

def retry_after_original(packet,old_files,old_proof,old_records,cached,additional):
 q=packet["request"];prior=retry_original_packet(packet);old=prior["request"]
 need(set(additional)==set(q["actual_evidence"]),"complete five actual evidence roles")
 for k,b in additional.items():need(type(b)is bytes and pin(b)==ident(q["actual_evidence"][k]),"whole pinned actual evidence "+k)
 actual=retry_prior_actual(old,old_files,old_proof,old_records,additional)
 for n,b in old_files.items():need(cached[old["stage"]+"/"+n]==b,"all27 original installed sources equal freshly derived bytes")
 _,same_files,bundle=install_expand(prior,lambda r:cached[r["path"]])
 need(same_files==old_files,"same entire original bundle reused after all real reads")
 files,inverses,derivation_raw,outer_raw=_retry_factory["derive_files"](old_files,old,additional["source_failure_report"])
 derivation=parse(derivation_raw)
 need(derivation["stage"]==q["stage"]and derivation["actual_output"]==q["actual_output"]and derivation["proposal_output"]==q["proposal_output"]and derivation["audit"]==q["audit"]and q["staging"]==q["stage"]+".staging"and q["parent"]==old["parent"],"all five fresh output locators")
 need(pin(derivation_raw)==q["expected_derivation"]and {n:pin(b)for n,b in sorted(files.items())}==q["output_pins"]and {n:pin(b)for n,b in sorted(inverses.items())}==q["whole_inverse_pins"],"complete27 derived outputs and all7 whole-source inverse identities")
 need(outer_raw==encoded(q["outer_args"])and pin(outer_raw)==ident(q["outer_launch"])and q["outer_launch"]["path"]==q["audit"]+"/SOURCE_EXECUTION_ARGS.json","exact new original-budget SOURCE639 projection")
 need(set(q["closed_directories"])==set(old["closed_directories"])|{old["stage"]}and all(q["closed_directories"][p]==v for p,v in old["closed_directories"].items())and q["closed_directories"][old["stage"]]==sorted(old_files),"all26 original closed directories plus exact27 old stage")
 need(len(q["actual_evidence"])==5 and len(q["additional_inputs"])==32,"all27 prior outputs plus five actual records")
 expected_additional=sorted([dict(path=old["stage"]+"/"+n,**pin(b))for n,b in old_files.items()]+list(q["actual_evidence"].values()),key=lambda r:r["path"])
 need(q["additional_inputs"]==expected_additional and len({r["path"]for r in expected_additional})==32,"one exact whole authority per added read")
 all_rows=sorted(old["fixed_inputs"]+expected_additional,key=lambda r:r["path"])
 need(len(all_rows)==len({r["path"]for r in all_rows})==q["fixed_input_count"]==1865 and sum(r["bytes"]for r in all_rows)==q["fixed_input_bytes"],"original1833 unchanged plus complete32 actual linkage inputs")
 after_q=copy.deepcopy(old)
 for k in("stage","staging","actual_output","proposal_output","audit","outer_args","outer_launch"):after_q[k]=copy.deepcopy(q[k])
 component_raw,component_inverse=retry_component_contract(bundle["component_contract"].encode(),old,after_q)
 after_bundle=dict(bundle,component_contract=component_raw.decode())
 consumers=retry_validate_after(after_q,files,after_bundle,cached)
 missing=parse(files["CURRENT_INPUTS.json"])["query_inputs"];before_io=parse(old_files["IO_BINDINGS.json"]);after_io=parse(files["IO_BINDINGS.json"])
 need([r for r in after_io["current_inputs"]if r["path"]==missing["path"]]==[missing]and missing in old["fixed_inputs"]and cached[missing["path"]]==files["PAGE_CURSOR_QUERY_INPUTS.json"],"actual existing packet declared exactly once and whole stage copy equal")
 need([r for r in after_io["current_inputs"]if r["path"]!=missing["path"]]==before_io["current_inputs"],"all1191 original reader declarations intact")
 need(files["AI_SOURCE_IO.py"]==old_files["AI_SOURCE_IO.py"],"entire original path/refusal/directory implementation unchanged")
 inert=[parse(old_files["CONTROL_MANIFEST.json"])["prior_ai_stage_manifest"]["path"],old["parent"]+"/r54-c8fd-supervised65-actual-v2/cold/heptatorch"]
 need(all(p not in {r["path"]for r in after_io["current_inputs"]}for p in inert),"both inert provenance/native paths still excluded")
 syntax=[]
 for n,b in sorted(files.items()):
  if n.endswith(".py"):ast.parse(b);compile(b,n,"exec");syntax.append(n)
 need(syntax==old_proof["AST"]and len(syntax)==16,"all16 complete current Python bodies compile")
 proof=copy.deepcopy(old_proof)
 proof.update(schema="r54.unified.complete-source27.exact-one-row-retry-proof.v2",
  whole_input_rows=all_rows,predecode_bundle_input_rows=old["bundle_parts"],
  ordered_whole_input_reads=old["bundle_parts"]+old["fixed_inputs"]+expected_additional,whole_reads=1870,
  current_SOURCE_input_count=1192,current_SOURCE_input_bytes=365524717,original_complete_installer_input_count=1833,
  total_linked_fixed_input_count=1865,original_closed_directory_count=26,current_closed_directory_count=27,
  actual_original_install_and_failure=actual,reader_closure_derivation=derivation,
  exact_reader_closure_whole_inverses={n:pin(b)for n,b in sorted(inverses.items())},
  complete_component_contract_inverse=component_inverse,all_current_consumer_checks=consumers,
  all1191_original_rows_retained=True,exact_added_query_packet=missing,unknown_path_implementation_unchanged=True,
  original_computational_functions_unchanged=True,stage=q["stage"],actual_output=q["actual_output"],proposal_output=q["proposal_output"],
  original_inverse_checks_scope="original full1833 derivation is reexecuted unchanged; seven subsequent full source inverses and seven component locator edits bind the fresh stage",
  qualification_scope="historical runtime1cf8 and matching199374 only; all SOURCE/cold/native/original32/original3043 qualifications remain null")
 return files,proof,inverses,component_raw

def derive_install(read_row,packet):
 prior=retry_original_packet(packet);old=prior["request"];q=packet["request"];cached={};keep=set(old["cache_paths"])
 owner=getattr(read_row,"__self__",None)
 need(type(owner)is Reader and owner.records==[],"original untouched Reader owns all fresh physical reads")
 def take(r):
  b=read_row(r)
  if r["path"]in keep:cached[r["path"]]=b
  return b
 old_files,old_proof=_retry_original_derive(take,prior);records=list(owner.records)
 additional={}
 evidence_by_path={r["path"]:k for k,r in q["actual_evidence"].items()}
 for r in q["additional_inputs"]:
  row(r);b=read_row(r);need(type(b)is bytes and pin(b)==ident(r),"whole exact added actual/source input")
  cached[r["path"]]=b
  if r["path"]in evidence_by_path:additional[evidence_by_path[r["path"]]]=b
 files,proof,_,_=retry_after_original(packet,old_files,old_proof,records,cached,additional)
 need(len(owner.records)==1870 and [v["input"]for v in owner.records]==proof["ordered_whole_input_reads"],"all1870 real before-creation reads in exact order")
 need(pin(encoded(proof))==q["expected_proof"],"entire newly derived retry proof equals frozen expected bytes")
 return files,proof

INSTALL_PACKET_PIN={'bytes': 259436, 'sha256': 'f86794d14fceb16e6682cf86c9c53e26f278728df5c2769ce57bd9a1d81b2cf8'}
if __name__=="__main__":install_main()
