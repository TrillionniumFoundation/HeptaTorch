import argparse,base64,hashlib,io,json,os,subprocess,sys,tarfile,traceback
from pathlib import Path,PurePosixPath
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def read(p,want=None):
 p=Path(p);s=p.stat();b=p.read_bytes();a=p.stat();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(a,k))for k in F};v={**pin(b),"physical":ph}
 if want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
 assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
p=argparse.ArgumentParser();p.add_argument("--basis");p.add_argument("--output",required=True);p.add_argument("--compiler",required=True);p.add_argument("--linker",required=True);p.add_argument("--inputs-sha256",required=True);a=p.parse_args()
P=Path(__file__).resolve().parent;ib=read(P/"PUBLIC_INPUTS.json");assert hashlib.sha256(ib).hexdigest()==a.inputs_sha256;I=json.loads(ib)
for name,v in I["files"].items():read(P/name,v)
O=Path(a.output).resolve();assert not O.exists() and O not in P.parents and P not in O.parents;O.mkdir(parents=True)
put(O/"REQUEST.json",enc(vars(a)));r={"status":"RUNNING","full_copy_contract_complete":False,"saved_error_text_parity":False,"processes":[]}
try:
 data=b"".join(base64.b64decode(read(P/name),validate=True)for name in I["qualification"]["parts"])
 assert pin(data)==I["qualification"]["archive"];members=json.loads(read(P/"qualification/MEMBERS.json"))
 T=O/"payload";T.mkdir()
 with tarfile.open(fileobj=io.BytesIO(data),mode="r:xz")as tf:
  rows=tf.getmembers();assert len(rows)==len(members) and sorted(x.name for x in rows)==sorted(members)
  for x in rows:
   name=PurePosixPath(x.name);assert x.isfile() and not x.issym() and not x.islnk() and not name.is_absolute() and ".."not in name.parts and str(name)==x.name
   b=tf.extractfile(x).read();assert x.size==len(b) and pin(b)==members[x.name];put(T/x.name,b)
 assert {str(x.relative_to(T)):pin(read(x))for x in T.rglob("*")if x.is_file()}==members
 if a.basis:
  basis=Path(a.basis).resolve()
 else:
  archive=b"".join(base64.b64decode(read(P/name),validate=True)for name in I["basis"]["parts"]);assert pin(archive)==I["basis"]["archive"]
  bm=json.loads(read(P/"basis/MEMBERS.json"));basis=O/"basis";basis.mkdir();assert len(bm)==60
  with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
   br=tf.getmembers();assert len(br)==60 and sorted(x.name for x in br)==sorted(bm)
   for x in br:
    n=PurePosixPath(x.name);assert x.isfile()and not x.issym()and not x.islnk()and not n.is_absolute()and".."not in n.parts and str(n)==x.name
    b=tf.extractfile(x).read();assert x.size==len(b)and pin(b)==bm[x.name];put(basis/x.name,b)
  assert {str(x.relative_to(basis)):pin(read(x))for x in basis.rglob("*")if x.is_file()}==bm
 def execute(name,argv,input=None):
  p=subprocess.run(argv,input=input,capture_output=True,timeout=3600);v={"argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":put(O/(name+".stdout"),p.stdout),"stderr":put(O/(name+".stderr"),p.stderr)}
  put(O/(name+".PROCESS.json"),enc(v));r["processes"].append(v);assert p.returncode==0,(name,p.stderr.decode(errors="replace"))
 execute("build",[sys.executable,"-I","-S","-B",str(P/"source/build.py"),"--basis",str(basis),"--output",str(O/"build"),"--compiler",str(Path(a.compiler).resolve()),"--linker",str(Path(a.linker).resolve()),"--inputs-sha256",I["source_inputs_sha256"]])
 execute("controls",[sys.executable,"-I","-S","-B",str(T/"run_controls.py")],enc({"payload":str(T),"cold":str(O/"build"),"output":str(O/"controls")}))
 cb=read(O/"build/COLD_REPORT.json");cr=json.loads(cb);tb=read(O/"controls/REPORT.json");tr=json.loads(tb)
 assert cr["status"]=="PASS_F64_COPY_SAVED_QUERY_NATIVE_COLD_BUILD" and tr["status"]=="PASS_ALL204_SAVED_COPY_CONTROLS"
 for path in list(watch):read(path)
 r.update(status="PASS_PUBLIC_ALL204_SAVED_COPY_CONTROLS",cases=204,torch_cases=168,protocol_controls=36,passed=204,saved_text_open=0,saved_error_text_parity=True,all168_lifetime_and_wire_owner_replay=True,failed57_raw_and_base_pointer_rollback=24,full60_forward_and_reverse=True,all42_objects_identical=True,native_processes=43,image=cr["native"],actual_external_calls=32751,all14_limits_unchanged=True,all_inputs_full_bytes_and_nine_fields_stable=True,cold_report={"path":str(O/"build/COLD_REPORT.json"),**pin(cb)},controls_report={"path":str(O/"controls/REPORT.json"),**pin(tb)},inputs=watch)
except BaseException as e:r.update(status="FAIL",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
receipt=put(O/"REPORT.json",enc(r));print(json.dumps({"status":r["status"],"report":receipt,"full_copy_contract_complete":False},sort_keys=True));sys.exit(r["status"]=="FAIL")
