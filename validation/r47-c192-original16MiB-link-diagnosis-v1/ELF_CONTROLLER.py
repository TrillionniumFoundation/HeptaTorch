import hashlib,io,json,os,resource,signal,stat,struct,sys,time,traceback,zipfile
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
q=json.loads(sys.argv[1]);O=Path(q["output"]);O.mkdir()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(x):return {k:x[k]for k in("bytes","sha256")}
def need(v,m):
 if not v:raise ValueError(m)
def read(p,e=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"no links")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable")
 if e is not None:need(pin(b)==ident(e),"pin "+str(p))
 return b
def cs(b,i):
 need(0<=i<len(b),"string offset");j=b.find(b"\0",i);need(j>=0,"terminated string");return b[i:j].decode()
def elf(b,name):
 need(b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<2H",b,16)==(1,62),"ELF64")
 off=struct.unpack_from("<Q",b,40)[0];en,n,si=struct.unpack_from("<3H",b,58)
 need(en==64 and 0<si<n and off+en*n<=len(b),"section table")
 sh=[struct.unpack_from("<IIQQQQIIQQ",b,off+i*en)for i in range(n)];h=sh[si];names=b[h[4]:h[4]+h[5]]
 rows=[];syms={};exports={};undef=set();rt={}
 for i,h in enumerate(sh):
  need(h[1]==8 or h[4]+h[5]<=len(b),"section range")
  rows.append(dict(name=cs(names,h[0]),type=h[1],flags=h[2],offset=h[4],bytes=h[5],alignment=h[8],entry_bytes=h[9]))
  if h[1]!=2:continue
  need(h[9]==24 and h[5]%24==0 and h[6]<n,"symtab");st=sh[h[6]];ss=b[st[4]:st[4]+st[5]];a=[]
  for at in range(h[4],h[4]+h[5],24):
   no,info,other,idx,val,size=struct.unpack_from("<IBBHQQ",b,at);sn=cs(ss,no);s=dict(name=sn,binding=info>>4,kind=info&15,section=idx,value=val,bytes=size);a.append(s)
   if info>>4 in(1,2)and sn:
    if idx==0:undef.add(sn)
    else:need(sn not in exports,"duplicate local");exports[sn]=s
  syms[i]=a
 for h in sh:
  if h[1]!=4:continue
  need(h[9]==24 and h[5]%24==0 and h[6]in syms and h[7]<n,"rela")
  for at in range(h[4],h[4]+h[5],24):
   ro,ri,add=struct.unpack_from("<QQq",b,at);need(ri>>32<len(syms[h[6]])and ro<sh[h[7]][5],"reloc bounds");k=str(ri&0xffffffff);rt[k]=rt.get(k,0)+1
 return dict(name=name,object=pin(b),sections=rows,text_bytes=sum(h[5]for h in sh if h[2]&4),alloc_bytes=sum(h[5]for h in sh if h[2]&2),relocations=sum(rt.values()),relocation_types=rt,exports=exports,undefined=sorted(undef))
def units(j,get):
 need(len(j["units"])==64,"64");out=[];objects=[]
 for u in j["units"]:
  b=get(u["name"]+".o");need(pin(b)==dict(bytes=u["object_bytes"],sha256=u["object_sha256"]),"object pin "+u["name"]);out.append(elf(b,u["name"]));objects.append(b)
 return out,objects
def total(rows):
 p={};dups=[]
 for r in rows:
  for n in r["exports"]:
   if n in p:dups.append(dict(name=n,owners=[p[n],r["name"]]))
   else:p[n]=r["name"]
 return dict(objects=len(rows),object_bytes=sum(r["object"]["bytes"]for r in rows),text_bytes=sum(r["text_bytes"]for r in rows),alloc_bytes=sum(r["alloc_bytes"]for r in rows),relocations=sum(r["relocations"]for r in rows),exports=len(p),duplicate_globals=dups,unresolved_globals=sorted({n for r in rows for n in r["undefined"]if n not in p}))
R=dict(schema="r47.actual-cold-readonly-ELF-link-diagnosis.v1",request=q,started_ns=time.time_ns(),compiler_executed=False,linker_executed=False,native_executed=False)
try:
 root=Path(q["current_root"]);j=json.loads(read(root/"build.json",q["build"]));rows,obs=units(j,lambda n:read(root/n))
 lr=j["processes"][-1];link=read(root/"link.request.bin",dict(bytes=lr["input_bytes"],sha256=lr["input_sha256"]))
 need(link==b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in obs),"exact complete link request")
 R["current"]=total(rows);R["current"]["all64_exact_payload"]=True;R["link_process"]=lr
 with zipfile.ZipFile(io.BytesIO(read(Path(q["old_zip"]["path"]),q["old_zip"])))as z:
  names=z.namelist();need(len(names)==len(set(names)),"unique zip names");bn=[n for n in names if n.endswith("cold/cold/build.json")];need(len(bn)==1,"one old build")
  prefix=bn[0][:-10];ob=z.read(bn[0]);need(pin(ob)==ident(q["old_build"]),"old build");oj=json.loads(ob);olds,_=units(oj,lambda n:z.read(prefix+n));nb=z.read(prefix+"heptatorch");need(pin(nb)==ident(q["old_native"]),"old native")
  po=struct.unpack_from("<Q",nb,32)[0];pe,pn=struct.unpack_from("<HH",nb,54);need(pe==56,"phdr");ph=[struct.unpack_from("<IIQQQQQQ",nb,po+i*pe)for i in range(pn)]
 R["old"]=total(olds);R["old"]["commit"]=q["old_commit"];R["old"]["native"]=pin(nb);R["old"]["program_headers"]=[dict(type=p[0],flags=p[1],offset=p[2],vaddr=p[3],file_bytes=p[5],memory_bytes=p[6],alignment=p[7])for p in ph]
 om={r["name"]:r for r in olds};need(set(om)=={r["name"]for r in rows},"same units");of={n:f for r in olds for n,f in r["exports"].items()};diff=[];fd=[]
 for r in rows:
  a=om[r["name"]]
  if r["object"]!=a["object"]:diff.append(dict(name=r["name"],old_object=a["object"],object=r["object"],old_text=a["text_bytes"],text=r["text_bytes"],text_delta=r["text_bytes"]-a["text_bytes"],old_relocations=a["relocations"],relocations=r["relocations"]))
  for n,f in r["exports"].items():
   old=of.get(n)
   if old is None or old["bytes"]!=f["bytes"]:fd.append(dict(name=n,owner=r["name"],bytes=f["bytes"],old_bytes=old["bytes"]if old else None,delta=f["bytes"]-(old["bytes"]if old else 0),kind=f["kind"]))
 R["changed_units"]=sorted(diff,key=lambda x:-x["text_delta"]);R["function_size_changes"]=sorted(fd,key=lambda x:-x["delta"])
 R["current_units"]=[{k:v for k,v in r.items()if k not in("exports","undefined")}for r in rows];R["old_units"]=[{k:v for k,v in r.items()if k not in("exports","undefined")}for r in olds]
 R["text_delta"]=R["current"]["text_bytes"]-R["old"]["text_bytes"];R["old_image_plus_text_delta_estimate_only"]=len(nb)+R["text_delta"];R["image_limit"]=j["limits"]["image_bytes"];R["status"]="PASS_READONLY_ELF_LAYOUT_AND_SYMBOL_AUDIT"
except BaseException as e:R["status"]="FAIL";R["error"]=repr(e);R["traceback"]=traceback.format_exc()
R["finished_ns"]=time.time_ns();b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode()
with(O/"REPORT.json").open("xb")as f:f.write(b)
with(O/"CONTROLLER.py").open("x")as f:f.write(sys.orig_argv[sys.orig_argv.index("-c")+1])
print(json.dumps(dict(status=R["status"],report=dict(path=str(O/"REPORT.json"),**pin(b)),current=R.get("current"),text_delta=R.get("text_delta"),error=R.get("error")),sort_keys=True),flush=True)
sys.exit(0 if R["status"].startswith("PASS_")else 1)
