import gzip,tarfile,ast,base64,hashlib,io,json,os,resource,signal,stat,subprocess,sys,time,traceback,types,zipfile,zlib
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git_id(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(rows):
 result={}
 for k,v in rows:need(k not in result,"unique JSON key");result[k]=v
 return result
def document(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:need(False,"finite JSON"))
def entity(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def whole(path,want=None):
 p=Path(path);need(p.is_absolute() and str(p)==os.path.normpath(str(p)),"normalized complete input")
 for x in(p,*p.parents):need(not x.is_symlink(),"no input symlink")
 with p.open("rb") as f:
  before=os.fstat(f.fileno());need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary unique input")
  raw=f.read();need(f.read(1)==b"","whole input EOF");after=os.fstat(f.fileno())
 need(entity(before)==entity(after)==entity(p.lstat()) and len(raw)==before.st_size,"whole stable nine-field read")
 if want is not None:
  need(pin(raw)=={k:want[k] for k in("bytes","sha256")},"entire expected file "+str(p))
  if "git_blob_sha"in want:need(git_id(raw)==want["git_blob_sha"],"whole Git blob identity")
 return raw,dict(path=str(p),**pin(raw),git_blob_sha=git_id(raw),entity=entity(after),whole_EOF=True)
def safe(root,name):
 need(type(name)is str and name and "\\"not in name and "\0"not in name,"explicit member name")
 p=PurePosixPath(name);need(not p.is_absolute() and p.as_posix()==name and all(x not in(".","..","")for x in p.parts),"relative closed member")
 return root.joinpath(*p.parts)
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 back,row=whole(path,pin(raw));need(back==raw,"whole actual new-file readback")
 return row


raw=sys.stdin.buffer.read(1048577)
need(pin(raw)==dict(bytes=2765,sha256="7830ad9c419c6d48da1b862a95a746af22e7e3bb89a4a44dc646e95c0a03f331"),"whole fixed original/failure custody selection")
q=document(raw);resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.signal(signal.SIGALRM,lambda *x:(_ for _ in ()).throw(TimeoutError("capture wall90")));signal.alarm(90)
out=Path(q["root"]);out.mkdir(parents=True,exist_ok=False);write(out/"SPEC.json",raw);started=time.monotonic_ns();cpu=time.process_time_ns()
values={};files=[];membership={}
for selection in q["roots"]:
 root=Path(selection["path"]);need(root.is_dir() and not root.is_symlink(),"existing owned actual evidence root")
 paths=sorted(root.rglob("*") if selection["mode"]=="recursive" else root.iterdir())
 members=[]
 for p in paths:
  need(not p.is_symlink(),"no selected evidence symlink")
  if not p.is_file():continue
  name=selection["prefix"]+"/"+p.relative_to(root).as_posix();safe(out,name)
  need(name not in values,"unique evidence member");body,row=whole(p,q["expected"].get(name))
  need(sum(map(len,values.values()))+len(body)<=q["max_decoded_bytes"],"bounded complete selected actual custody")
  values[name]=body;files.append(dict(name=name,actual_original=row));members.append(str(p))
 membership[selection["prefix"]]=members
need(set(q["expected"])<=set(values),"every fixed critical original present")
manifest=dict(schema="heptatorch.current4483.complete-selected-preparation-failure-custody.v1",files=files,count=len(files),
 logical_bytes=sum(map(len,values.values())),scope=q["roots"],source_payload_directories_not_claimed_in_this_capsule=True,
 complete26_before_after_inverses_carried=True,all_original_evidence_unchanged=True,models_executed=False,full_SOURCE_admission=None)
mr=enc(manifest);write(out/"MANIFEST.json",mr)
with io.BytesIO()as stream:
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT)as archive:
  for name,b in[("MANIFEST.json",mr),*sorted(values.items())]:
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o600;info.mtime=0;archive.addfile(info,io.BytesIO(b))
 tar_raw=stream.getvalue()
compressed=gzip.compress(tar_raw,mtime=0);need(gzip.decompress(compressed)==tar_raw,"complete gzip CRC/ISIZE/EOF inverse")
body_row=write(out/"complete.tar.gz",compressed);parts=[]
for offset in range(0,len(compressed),32768):
 chunk=compressed[offset:offset+32768];name="parts/part-%05d.json"%(offset//32768)
 payload=enc(dict(offset=offset,bytes=len(chunk),sha256=hashlib.sha256(chunk).hexdigest(),data_base64=base64.b64encode(chunk).decode()))
 parts.append(dict(name=name,**pin(payload),git_blob_sha=git_id(payload),actual=write(out/name,payload)))
transport=write(out/"TRANSPORT.json",enc(dict(schema="heptatorch.complete-gzip-canonical-JSON-parts.v1",compressed=pin(compressed),decoded_tar=pin(tar_raw),manifest=pin(mr),parts=parts)))
for entry in files:need(whole(entry["actual_original"]["path"],entry["actual_original"])[1]==entry["actual_original"],"all complete original entities unchanged after capture")
for selection in q["roots"]:
 root=Path(selection["path"]);paths=sorted(root.rglob("*")if selection["mode"]=="recursive"else root.iterdir())
 need([str(p)for p in paths if p.is_file()]==membership[selection["prefix"]],"entire selected directory membership unchanged")
report=dict(status="PASS_COMPLETE_PREPARATION_INVERSES_AND_ACTUAL_FAILED_SOURCE_RECORDS",manifest=pin(mr),transport=transport,compressed=body_row,
 members=len(files),logical_bytes=manifest["logical_bytes"],elapsed_ns=time.monotonic_ns()-started,CPU_ns=time.process_time_ns()-cpu,
 SOURCE_executed=False,native_executed=False,models_executed=False,full_SOURCE_admission=None)
row=write(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=row,compressed=pin(compressed),decoded_tar=pin(tar_raw),parts=len(parts)),sort_keys=True),flush=True)
