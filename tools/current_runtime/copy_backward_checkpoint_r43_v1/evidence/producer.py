import sys,json,pathlib,hashlib,os,stat,io,tarfile,lzma,base64,traceback,subprocess,time
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False);watch={};F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,e=None):
 p=pathlib.Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents));s=p.stat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;f={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert f=={k:str(getattr(p.stat(),k))for k in F};v={**pin(b),"physical":f}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(p,b):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 os.chmod(p,0o600);assert read(p)==b;return{"path":str(p),**pin(b)}
def inventory(root):return sorted(x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file())
def parts(raw,name,decoded):
 encoded=base64.b64encode(raw);out=[]
 for i,start in enumerate(range(0,len(encoded),61440)):
  rel=name+"/part-%04d.b64"%i;p=put(O/rel,encoded[start:start+61440]+b"\n");out.append({"path":rel,**{k:p[k]for k in("bytes","sha256")}})
 return{"parts":out,"compressed":pin(raw),"decoded":decoded}
put(O/"producer.py",q["controller"].encode());put(O/"REQUEST.json",enc(q));report={"status":"RUNNING","native_executed":False}
try:
 selected={};root_members={}
 for logical,host in q["roots"].items():
  root=pathlib.Path(host);assert root.is_dir();names=inventory(root);root_members[host]=names
  for name in names:assert logical+"/"+name not in selected;selected[logical+"/"+name]=root/name
 for logical,row in q["files"].items():assert logical not in selected;selected[logical]=pathlib.Path(row["path"]);read(row["path"],row if "bytes"in row else None)
 frozen={};members={}
 for name,p in sorted(selected.items()):
  b=read(p);frozen[name]=b;members[name]={**pin(b),"mode":stat.S_IMODE(p.stat().st_mode)}
 memb=enc(members);put(O/"MEMBERS.raw.json",memb)
 data=io.BytesIO()
 with tarfile.open(fileobj=data,mode="w",format=tarfile.PAX_FORMAT)as archive:
  for name,b in frozen.items():
   r=tarfile.TarInfo(name);r.size=len(b);r.mode=members[name]["mode"];r.uid=r.gid=r.mtime=0;r.uname=r.gname="";archive.addfile(r,io.BytesIO(b))
 raw=data.getvalue();compressed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=6)
 put(O/"complete.tar.xz",compressed)
 decoder=lzma.LZMADecompressor();decoded=decoder.decompress(compressed);assert decoder.eof and not decoder.unused_data and decoded==raw
 with tarfile.open(fileobj=io.BytesIO(decoded),mode="r:")as archive:
  rows=archive.getmembers();assert [x.name for x in rows]==sorted(members)
  for r in rows:assert r.isfile()and archive.extractfile(r).read()==frozen[r.name]
 if q["publish"]:
  contract={"schema":"heptatorch.complete-evidence-archive.r43.v1","files":len(members),"bytes":sum(x["bytes"]for x in members.values()),"archive":parts(compressed,"archive",pin(raw)),"members":parts(lzma.compress(memb,format=lzma.FORMAT_XZ,preset=6),"members",pin(memb)),"native_executed":False,"runtime_qualified":False,"roots":q["roots"],"key_files":q["files"]}
  index=put(O/"EVIDENCE.json",enc(contract));put(O/"restore_evidence.py",q["restore"].encode());compile(q["restore"],"restore_evidence.py","exec")
  actual=pathlib.Path(q["restore_output"]);proc=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(O/"restore_evidence.py"),"--inputs-sha256",index["sha256"],"--output",str(actual)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False)
  put(O/"restore.stdout",proc.stdout);put(O/"restore.stderr",proc.stderr);assert proc.returncode==0,proc.stderr.decode(errors="replace");recovery=json.loads(proc.stdout);assert recovery["files"]==len(members)and recovery["status"]=="PASS_ALL_EVIDENCE_MEMBERS_RESTORED"
 else:index=None;recovery=None
 for root,names in root_members.items():assert inventory(pathlib.Path(root))==names
 for path in list(watch):read(path)
 report.update(status="PASS_COMPLETE_ARCHIVE_AND_WHOLE_BYTE_RESTORE"if q["publish"]else"PASS_COMPLETE_FIXED_HOST_ARCHIVE_VERIFIED",files=len(members),bytes=sum(x["bytes"]for x in members.values()),archive={"path":str(O/"complete.tar.xz"),**pin(compressed)},tar=pin(raw),members={"path":str(O/"MEMBERS.raw.json"),**pin(memb)},index=index,recovery=recovery,all_source_bytes_and_nine_fields_unchanged=True,source_roots_membership_unchanged=True,public_git_archive=q["publish"])
except BaseException as error:report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
r=put(O/"REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":r,"files":report.get("files"),"bytes":report.get("bytes"),"archive":report.get("archive"),"index":report.get("index"),"error":report.get("error")}),flush=True);sys.exit(report["status"]=="FAIL")
