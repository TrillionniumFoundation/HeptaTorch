import hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(x,m):
 if not x:raise ValueError(m)
def encoded(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"absolute nonlink path")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as h:
  s=os.fstat(h.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single link file")
  a={k:str(getattr(s,k))for k in F};b=h.read();need(a=={k:str(getattr(os.fstat(h.fileno()),k))for k in F},"open file changed")
 need(a=={k:str(getattr(p.lstat(),k))for k in F},"path changed")
 d={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"physical":a}
 if expected:
  for k,v in expected.items():need(d[k]==v,"pinned "+k+" differs")
 return b,d
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True,mode=0o700);fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 with os.fdopen(fd,"wb")as h:need(h.write(b)==len(b),"short write");h.flush();os.fsync(h.fileno())
 need(read(p)[0]==b,"whole output readback");return read(p)[1]
def module(p,pin,n):
 raw,state=read(p,pin);m=types.ModuleType(n);m.__file__=str(p);exec(compile(raw,str(p),"exec"),m.__dict__);return m
entry=Path(q["entry"]);index_path=entry.parent/"INPUTS.json";raw,_=read(index_path,q["inputs"]);index=json.loads(raw)
repo=Path(q["repository"]);basis=Path(q["basis"]);source=basis/"tools/current_runtime/source"
watch={}
def watch_file(p,pin=None):
 b,s=read(p,pin);watch[str(p)]=s;return b
for name,pin in index["files"].items():watch_file(entry.parent/name,pin)
watch_file(index_path,q["inputs"])
for name,pin in index["repository_files"].items():watch_file(repo/name,pin)
raw=watch_file(source/"manifest.json",index["base"]["manifest"]);manifest=json.loads(raw)
watch_file(source/"runtime.hepta",index["base"]["runtime"])
for row in manifest["units"]:watch_file(source/row["path"],{"sha256":row["sha256"]})
compiler=Path(q["compiler"]);linker=Path(q["linker"])
for key,p in(("compiler",compiler),("linker",linker)):watch_file(p,index["tools"][key])
check=module(repo/index["check"],index["repository_files"][index["check"]],"entry_guards_check")
supervisor=module(repo/index["supervisor"],index["repository_files"][index["supervisor"]],"entry_guards_supervisor")
out=Path(q["output"]);need(not out.exists(),"fresh guard root");os.umask(0o077);out.mkdir(mode=0o700)
write(out/"request.json",encoded(q));write(out/"inputs-before.json",encoded(watch))
bad_basis=out/"bad-basis";write(bad_basis/"tools/current_runtime/source/manifest.json",raw+b" ")
bad_compiler=out/"bad-compiler";write(bad_compiler,read(compiler)[0]+b"\x00",0o500)
existing=out/"existing-output";existing.mkdir(mode=0o700);sentinel=existing/"sentinel.txt";write(sentinel,b"must stay unchanged\n");sentinel_state=read(sentinel)[1]
base=["/usr/bin/python3","-I","-S","-B",str(entry),"--repository",str(repo),"--basis",str(basis),"--compiler",str(compiler),"--linker",str(linker),"--inputs-sha256",q["inputs"]["sha256"],"--output",""]
cases=[("wrong-inputs","--inputs-sha256",("0"if q["inputs"]["sha256"][0]!="0"else"1")+q["inputs"]["sha256"][1:],"input sha256 differs:"),
       ("wrong-basis","--basis",str(bad_basis),"input bytes differs:"),
       ("wrong-compiler","--compiler",str(bad_compiler),"input bytes differs:"),
       ("existing-output",None,None,"fresh output required")]
rows=[];accepted={}
for name,key,value,message in cases:
 argv=list(base);destination=existing if name=="existing-output"else out/(name+"-candidate");argv[-1]=str(destination)
 if key is not None:argv[argv.index(key)+1]=value
 caught=None
 try:check.run_phase(out,name,argv,45,supervisor.supervise)
 except ValueError as e:caught=str(e)
 need(caught=="phase failed; original request, logs and terminal retained: "+name,"expected completed failing phase")
 terminal=json.loads(read(out/(name+"-terminal.json"))[0]);r=terminal["supervision"]
 need(r["status"]=="FAIL"and r["error"]=="program exited nonzero"and r["errors"]==[] and r["parent_exceptions"]==[] and r["parent_signals"]==[] and r["signals_received"]==[] and r["all_child_stream_descriptors_closed"]is True and r["receipt_pipe_eof"]is True and r["receipt_framed_complete"]is True and r["receipt_payload_identity_validated"]is True and r["residual_descendants_at_program_exit"]is False and r["argv"]==argv and r["automatic_retry"]is False and r["started"]is True and r["timed_out"]is False and r["interrupted"]is False and type(r["exit_code"])is int and r["exit_code"]==1 and r["cleanup_complete"]is True and r["all_owned_children_reaped"]is True and r["supervisor_reaped"]is True and r["supervisor_exit_code"]==0 and r["remaining"]==[],"complete guard process termination")
 request=json.loads(read(out/(name+"-request.json"))[0]);need(request=={"argv":argv,"timeout_seconds":45,"environment":{"PATH":""},"automatic_retry":False},"exact rejected invocation")
 stdout=read(out/(name+".stdout"))[0];stderr=read(out/(name+".stderr"))[0]
 need(stdout==b""and message.encode()in stderr,"correct preflight failure")
 if name=="existing-output":need(read(sentinel)[1]==sentinel_state and list(existing.iterdir())==[sentinel],"existing output preserved")
 else:need(not destination.exists(),"preflight refusal created output")
 for suffix in("-request.json","-terminal.json",".stdout",".stderr"):
  p=out/(name+suffix);accepted[str(p)]=read(p)[1]
 for stream in("stdout","stderr"):need({k:accepted[str(out/(name+"."+stream))][k]for k in("bytes","sha256")}==terminal[stream],"complete rejected stream identity")
 rows.append({"name":name,"status":"PASS_EXPECTED_PREFLIGHT_REFUSAL","expected_message":message,"output_created":False,"terminal":terminal})
for p,s in watch.items():need(read(p)[1]==s,"guard changed input")
for p,s in accepted.items():need(read(p)[1]==s,"guard evidence changed")
write(out/"inputs-after.json",encoded(watch));write(out/"accepted-files.json",encoded(accepted))
report={"schema":"heptatorch.node12-end-to-end.preflight-guards.r40.v1","status":"PASS_FOUR_PREFLIGHT_GUARDS","total":4,"passed":4,"failed":0,"cases":rows,"watched_input_files":len(watch),"all_input_and_accepted_output_bytes_and_nine_fields_unchanged":True,"all_phase_invocations_receipts_and_streams_bound":True,"all_owned_descendants_reaped":True,"compiler_or_linker_started":False,"fresh_output_precondition_preserved":True,"production_defaults_changed":False,"full_pytorch_rewrite_complete":False}
rb=encoded(report);write(out/"report.json",rb)
print(json.dumps({"status":report["status"],"report":{"path":str(out/"report.json"),"bytes":len(rb),"sha256":hashlib.sha256(rb).hexdigest()},"guards":4,"input_files":len(watch)},sort_keys=True))
