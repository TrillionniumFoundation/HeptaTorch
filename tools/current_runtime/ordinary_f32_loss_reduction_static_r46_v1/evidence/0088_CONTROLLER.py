import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);STAT_KEYS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct path")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file");ph={k:str(getattr(st,k))for k in STAT_KEYS};b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in STAT_KEYS},"open stable")
 need(ph=={k:str(getattr(p.lstat(),k))for k in STAT_KEYS}and len(b)==st.st_size,"path stable");return b,{**pin(b),"physical":ph}
def bind(p,expected=None):
 b,v=read(p)
 if isinstance(expected,str):need(pin(b)["sha256"]==expected,"bound digest "+str(p))
 elif expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound input "+str(p))
 if str(p)in watch:need(watch[str(p)]==v,"same physical input")
 watch[str(p)]=v;return b
def members(p):
 out=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  for name in ds:need(not(Path(d)/name).is_symlink(),"direct directory")
  out.extend(str((Path(d)/name).relative_to(p))for name in fs)
 return sorted(out)

def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)[0]==b,"whole durable root integrity result");return {"path":str(p),**pin(b)}


O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("external execution forbidden",event))
 if event=="open":
  p,m,flags=args;writing=isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:need(isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),"root evidence only")
sys.addaudithook(audit)
def j(e):return json.loads(bind(e["path"],e))

def authority(job,nonce,exit_code,s,pages,raw):
 need(s["job_id"]==job and s["launch_nonce"]==nonce and s["exit_code"]==exit_code and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"],"full original terminal")
 need(set(raw)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"all six runtime files")
 req=json.loads(raw["request.json"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"]);stdin=json.loads(raw["stdin.bin"])
 need(req["job_id"]==ex["job_id"]==wi["job_id"]==job and req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce,"runtime identity")
 need(ex["exit_code"]==exit_code and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]and req["request_digest"]==req["request_fingerprint"],"exit and request binding")
 need(req["args"][3]=="-c"and req["args"][4].encode()==stdin["program"].encode(),"whole executed code")
 pos={"stdout":0,"stderr":0};buf={"stdout":b"","stderr":b""}
 for page in pages:
  need(page["job_id"]==job,"page job")
  for sn in pos:
   v=page[sn];b=bytes.fromhex(v["bytes_hex"])
   need(v["offset"]==pos[sn]and v["next_offset"]==pos[sn]+len(b)and b.decode()==v["text"],"contiguous exact raw page")
   pos[sn]=v["next_offset"];buf[sn]+=b
 for sn in pos:
  need(pages[-1][sn]["eof"]and buf[sn]==raw[sn+".log"]and len(buf[sn])==s["log_bytes"][sn]["seen"]==s["log_bytes"][sn]["stored"],"whole stream extent")
  need(not s["log_truncated"][sn]and s["log_synced"][sn]and s["log_errors"][sn]is None,"durable stream")
 return dict(job_id=job,nonce=nonce,exit_code=exit_code,stdout=pin(buf["stdout"]),stderr=pin(buf["stderr"]),all6_runtime_files=True,all_full_original_streams=True),stdin


for e in q["pins"].values():bind(e["path"],e)
raw={n:bind(Path(q["job_root"])/q["job_id"]/n)for n in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")}
meta,stdin=authority(q["job_id"],q["nonce"],0,json.loads(q["status_raw"]),[json.loads(q["read_raw"])],raw)
need(stdin["program"].encode()==bind(q["pins"]["controller"]["path"],q["pins"]["controller"]),"exact actually executed root controller")
need({k:v for k,v in stdin.items()if k!="program"}==json.loads(bind(q["pins"]["request"]["path"],q["pins"]["request"])),"exact actually executed root request")
output=json.loads(raw["stdout.log"]);need(output["report"]==q["pins"]["report"]and output["inputs"]==q["pins"]["inputs"]and output["request"]==q["pins"]["request"],"all original valid output pins unchanged")
need(output["controller"].get("all_cutpoint_arguments_and_opaque_returns_arbitrary")is True and"sha256"not in output["controller"],"known output metadata variable collision retained")
R=json.loads(bind(q["pins"]["report"]["path"],q["pins"]["report"]));need(R["status"]=="ACCEPTED_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_SHARING"and R["no_actual_source_cold_native_or_behavior"],"unchanged static-only result")
for path,e in json.loads(bind(q["pins"]["inputs"]["path"],q["pins"]["inputs"])).items():bind(path,e);need(watch[path]==e,"whole original input stability")
st=put(O/"ORIGINAL_STATUS_RAW.json",q["status_raw"].encode());pg=put(O/"ORIGINAL_READ_RAW.json",q["read_raw"].encode())
result=dict(status="SEALED_ROOT_STATIC_ACCEPTANCE_WITH_CORRECT_CONTROLLER_FILE_IDENTITY",root_report=q["pins"]["report"],root_controller=q["pins"]["controller"],root_request=q["pins"]["request"],root_inputs=q["pins"]["inputs"],original_full0_authority=meta,original_status_raw=st,original_read_raw=pg,correction="The root intake reused its controller-pin variable as a cutpoint-loop variable only in the final stdout controller field. This record binds the actual complete controller file and original executed code; the original stdout remains exact and all proof checks and report bytes are unchanged.",original_stdout_unchanged=True,qualification_unchanged=True,no_actual_source_cold_native_or_behavior=True)
rp=put(O/"REPORT.json",enc(result));ip=put(O/"INPUTS.json",enc(watch))
print(json.dumps(dict(report=rp,inputs=ip,controller=cp,request=qp,root_report=q["pins"]["report"]),sort_keys=True),flush=True)
