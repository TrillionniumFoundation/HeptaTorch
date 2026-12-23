import hashlib,io,json,os,re,stat,subprocess,sys,types
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in F};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in F}and len(b)==st.st_size,"path stable")
 return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if expected is not None:need(v["sha256"]==expected if isinstance(expected,str)else pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"bound identity stable")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for n in ds:need(not(Path(d)/n).is_symlink(),"direct directory")
  out.extend(str((Path(d)/n).relative_to(p))for n in fs)
 return sorted(out)
O=Path(q["root"]);O.mkdir(mode=0o700,exist_ok=False);B=Path(q["parent"]);rel="tools/current_runtime/source/"
need(members(B)==sorted(q["files"]),"frozen60")
before={n:bind(B/n,p)for n,p in q["files"].items()}
m=types.ModuleType("fixed_builder");m.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],m.__file__,"exec"),m.__dict__)
man=json.loads(before[rel+"manifest.json"]);runtime,units,summary=m.check_sources(man,B/rel,bind);old=m.parse_source(runtime);patches={}
markers={};sequence=91000
pattern=re.compile(rb'(?m)^  ([A-Za-z_][A-Za-z_0-9]*):u64 = const\(\) \{"value":9\}\n  ([A-Za-z_][A-Za-z_0-9]*):u64 = call\(([A-Za-z_][A-Za-z_0-9]*),\1\) \{"function":"terror"\}')
for name,a in old["definitions"].items():
 changes=[]
 def mark(hit):
  global sequence
  sequence+=1;before_hit=hit.group(0);after_hit=before_hit.replace(b'{"value":9}',('{"value":%d}'%sequence).encode(),1)
  blocks=re.findall(rb'(?m)^block ([A-Za-z_][A-Za-z_0-9]*)\(',a[:hit.start()])
  markers[str(sequence)]={"function":name,"block":blocks[-1].decode(),"original_status":9};changes.append((before_hit,after_hit));return after_hit
 b=pattern.sub(mark,a)
 if b!=a:
  inverse=b
  for aa,bb in reversed(changes):need(inverse.count(bb)==1,"unique marker");inverse=inverse.replace(bb,aa,1)
  need(inverse==a,"complete diagnostic inverse");patches[name]=(a,b)
need(len(markers)>0,"diagnostic error sites")
q["markers"]=markers
(O/"MARKERS.json").write_bytes(enc(markers))

changed=runtime
for a,b in patches.values():need(changed.count(a)==1,"one full body");changed=changed.replace(a,b,1)
overrides={rel+"runtime.hepta":changed};newman=json.loads(enc(man));newman["name"]="DIAGNOSTIC_ONLY_all_direct_status9_localization";newman["runtime"]["sha256"]=pin(changed)["sha256"]
for entry,raw,p in units:
 v=raw
 for name,(a,b)in patches.items():
  if name in p["definitions"]:need(v.count(a)==1,"one unit full body");v=v.replace(a,b,1)
 if v!=raw:overrides[rel+entry["path"]]=v
 for e in newman["units"]:
  if e["name"]==entry["name"]:e["sha256"]=pin(v)["sha256"]
overrides[rel+"manifest.json"]=enc(newman)
for n,b in before.items():
 p=O/"candidate"/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(overrides.get(n,b))
m.check_sources(newman,O/"candidate"/rel,bind)
for name,(a,b)in patches.items():
 for suffix,raw in(("before",a),("after",b)):(O/(name+"."+suffix+".hepta")).write_bytes(raw)
argv=[sys.executable,"-I","-B","-S",str(O/"candidate/tools/current_runtime/build.py"),"--manifest",str(O/"candidate"/rel/"manifest.json"),"--source-root",str(O/"candidate"/rel),"--compiler",q["compiler"],"--linker",q["linker"],"--output",str(O/"cold")]
p=subprocess.run(argv,capture_output=True,timeout=240);(O/"stdout").write_bytes(p.stdout);(O/"stderr").write_bytes(p.stderr);need(p.returncode==0 and not p.stderr,"diagnostic cold")
report=json.loads(bind(O/"cold/build.json"));need(report["status"]=="PASS_NATIVE_BUILD_ONLY"and len(report["processes"])==43,"native cold")
for path,v in watch.items():need(read(path)[1]==v,"all source bytes and9fields stable")
out={"status":"PASS_DIAGNOSTIC_ONLY_COLD","native":{"path":str(O/"cold/heptatorch"),"bytes":report["native_bytes"],"sha256":report["native_sha256"]},"markers":q["markers"],"normal_functional_qualification":False,"production_publication_permitted":False};(O/"REPORT.json").write_bytes(enc(out));print(json.dumps(out),flush=True)
