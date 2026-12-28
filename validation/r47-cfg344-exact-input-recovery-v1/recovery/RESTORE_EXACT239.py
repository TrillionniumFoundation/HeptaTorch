"""Restore only original frozen bytes; no source, compiler, native, or reference execution."""
import gc,hashlib,json,os,pathlib,resource,signal,stat,sys,time,traceback,zipfile,zlib
P=pathlib.Path
Q_PATH="/home/qq/HeptaTorch-work/r47-cfg344-git-recovery-v2-REQUEST.json"
Q_PIN={"bytes":63329,"sha256":"6452ed745df796d8e6ae4e7cb65d9e7141fe87b26184bc767239ad1ce6fd42f7"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def phys(s):return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def checkpath(path):
 p=P(path);need(p.is_absolute()and str(p)==str(path)and ".."not in p.parts,"exact absolute path")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"nonsymbolic path "+str(p));return p
def read(path,e=None):
 p=checkpath(path)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  b=f.read();c=os.fstat(f.fileno())
 t=p.lstat();need(phys(a)==phys(c)==phys(t),"stable whole input "+str(p))
 if e is not None:need(pin(b)==ident(e),"full original identity "+str(p))
 return b,phys(t)
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON keys");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(path,b):
 p=checkpath(path);p.parent.mkdir(parents=True,exist_ok=True);checkpath(p)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 out,st=read(p);need(out==b,"complete created output readback");return dict(path=str(p),**pin(b),physical=st)
qb,qs=read(Q_PATH,Q_PIN);Q=parse(qb)
resource.setrlimit(resource.RLIMIT_CPU,(Q["limits"]["cpu_seconds"],Q["limits"]["cpu_seconds"]))
resource.setrlimit(resource.RLIMIT_AS,(Q["limits"]["address_space_bytes"],Q["limits"]["address_space_bytes"]))
signal.alarm(Q["limits"]["wall_alarm_seconds"])
out=checkpath(Q["root"]);out.mkdir(parents=True,exist_ok=False)
started=time.monotonic();R=dict(schema="r47.cfg344.exact-input-recovery-report.v2",status="STARTING",request=dict(path=Q_PATH,**pin(qb),physical=qs),limits=Q["limits"],cgroup_claim=False,source_executed=False,compiler_executed=False,native_executed=False,reference_executed=False,old_failures_preserved=True,donor_inputs=[],archives=[],created=[],already_identical=[],unresolved=[],candidate_qualification=None)
donors={};used_inputs=[];targets=Q["targets"]
try:
 rb,rst=read(Q["source_report"]["path"],Q["source_report"]);R["original_cold_report"]=dict(Q["source_report"],physical=rst);original=parse(rb)["watched_inputs"]
 need(len(targets)==239 and len({e["path"]for e in targets})==239,"fixed 239 missing paths")
 for e in targets:need(e["path"]in original and ident(original[e["path"]])==ident(e),"original cold watched identity")
 wanted={(e["bytes"],e["sha256"])for e in targets}
 sizes={k[0]for k in wanted}
 def add(raw,origin):
  p=pin(raw);k=(p["bytes"],p["sha256"])
  if k not in wanted:return False
  if k in donors:need(donors[k][0]==raw,"same digest exact bytes")
  else:donors[k]=(raw,origin)
  return True
 for row in Q["packets"]:
  b,st=read(row["path"],row);j=parse(b);need(j["schema"]=="r47.exact-git-donor-transport.v1","exact donor packet")
  for git,v in j["donors"].items():
   raw=v["whole_utf8"].encode();need(pin(raw)==ident(v),"complete donor UTF8")
   need(hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()==git==v["git_blob_sha1"],"complete Git object identity")
   add(raw,dict(kind="complete-git-original",git_blob_sha1=git,packet=row,provenance=v.get("provenance",v.get("source",v.get("name")))))
  R["donor_inputs"].append(dict(row,physical=st,members=len(j["donors"])))
  used_inputs.append(row);del b,j
 for row in Q["single_file_donors"]:
  try:
   b,st=read(row["path"],row);add(b,dict(kind="same-byte-fixed-donor",file=row,physical=st));used_inputs.append(row);R["donor_inputs"].append(dict(row,physical=st))
  except FileNotFoundError:R["donor_inputs"].append(dict(row,status="MISSING_NO_REPLACEMENT"))
 def scan(v,at,origin):
  if isinstance(v,str):
   if len(v)>max(sizes):return
   b=v.encode()
   if len(b)in sizes:add(b,dict(origin,json_pointer=at,complete_string=True))
  elif isinstance(v,dict):
   for k,x in v.items():scan(x,at+"/"+k.replace("~","~0").replace("/","~1"),origin)
  elif isinstance(v,list):
   for i,x in enumerate(v):scan(x,at+"/"+str(i),origin)
 for row in Q["archives"]:
  if wanted<=set(donors):break
  try:
   packed,st=read(row["path"],row)
  except FileNotFoundError:
   R["archives"].append(dict(row,status="MISSING_NO_REPLACEMENT"));continue
  dz=zlib.decompressobj();raw=dz.decompress(packed,Q["limits"]["max_decoded_archive_bytes"]+1)
  need(len(raw)<=Q["limits"]["max_decoded_archive_bytes"]and dz.eof and not dz.unused_data and not dz.unconsumed_tail,"one complete bounded zlib stream")
  tail=dz.flush();need(not tail,"no deferred decoded bytes")
  decoded=pin(raw);obj=parse(raw);before=len(donors)
  scan(obj,"",dict(kind="fixed-complete-archive",file=row,decoded=decoded))
  R["archives"].append(dict(row,physical=st,decoded=decoded,schema=obj.get("schema"),new_unique_donors=len(donors)-before,strict_single_stream=True))
  used_inputs.append(row);del packed,raw,obj,dz;gc.collect()
 if not wanted<=set(donors):
  row=Q["zip"];p=checkpath(row["path"])
  try:
   f=p.open("rb")
  except FileNotFoundError:R["archives"].append(dict(row,status="MISSING_NO_REPLACEMENT"))
  else:
   with f:
    a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link ZIP")
    h=hashlib.sha256();total=0
    while True:
     chunk=f.read(1<<20)
     if not chunk:break
     h.update(chunk);total+=len(chunk)
    need(dict(bytes=total,sha256=h.hexdigest())==ident(row),"full fixed ZIP identity")
    f.seek(0);before=len(donors);selected=[]
    with zipfile.ZipFile(f)as z:
     need(len(z.namelist())==len(set(z.namelist())),"unique ZIP members")
     names={P(e["path"]).name for e in targets if(e["bytes"],e["sha256"])not in donors}
     for info in z.infolist():
      if info.is_dir()or info.file_size not in sizes or pathlib.PurePosixPath(info.filename).name not in names:continue
      need(info.file_size<=max(sizes),"bounded original member")
      b=z.read(info)
      if add(b,dict(kind="fixed-whole-ZIP-member",file=row,member=info.filename,member_crc32=info.CRC,header_offset=info.header_offset)):
       selected.append(dict(member=info.filename,**pin(b),crc32=info.CRC,header_offset=info.header_offset))
    c=os.fstat(f.fileno());need(phys(a)==phys(c)==phys(p.lstat()),"ZIP input unchanged")
   R["archives"].append(dict(row,physical=phys(a),matched_members=selected,new_unique_donors=len(donors)-before,whole_zip_hash_verified=True))
   used_inputs.append(row)
 for e in targets:
  p=checkpath(e["path"]);key=(e["bytes"],e["sha256"])
  if p.exists():
   b,st=read(p,e);R["already_identical"].append(dict(e,physical=st));continue
  if key not in donors:R["unresolved"].append(e);continue
  b,origin=donors[key];need(pin(b)==ident(e),"original expected bytes before publication")
  row=put(p,b);R["created"].append(dict(row,provenance=origin))
 for row in R["created"]+R["already_identical"]:
  b,st=read(row["path"],row);need(st==row["physical"],"created/existing physical identity stable");row["final_physical"]=st
 for row in used_inputs:
  b,st=read(row["path"],row);del b
 R["status"]="PASS_EXACT239_INPUT_RECOVERY"if not R["unresolved"]else"PARTIAL_EXACT_INPUT_RECOVERY"
 R.update(original_target_count=len(targets),unique_verified_donors=len(donors),restored_count=len(R["created"]),already_identical_count=len(R["already_identical"]),unresolved_count=len(R["unresolved"]),all_restored_full_bytes_and_sha256=True,original_test_controls_unchanged=True,scope="Only exact frozen original bytes restored. This is not a prefix/source/cold/native qualification.")
except BaseException as e:R.update(status="FAIL_EXACT_INPUT_RECOVERY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R["elapsed_seconds"]=time.monotonic()-started
rp=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=rp,restored=R.get("restored_count",len(R["created"])),already_identical=len(R["already_identical"]),unresolved=R["unresolved"],error=R.get("error"),elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_EXACT239_INPUT_RECOVERY"else 1)
