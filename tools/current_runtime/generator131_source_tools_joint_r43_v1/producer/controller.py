import base64,gzip,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
q=json.load(sys.stdin);ROOT=Path(q["root"]);P=ROOT/"package";FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watch={}
def read(item):
 p=Path(item["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input path")
 with p.open("rb")as f:
  s=os.fstat(f.fileno());ph={k:str(getattr(s,k))for k in FIELDS};need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single-link original");b=f.read();need(ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS},"stable read")
 need(ph=={k:str(getattr(p.lstat(),k))for k in FIELDS},"stable file");need(pin(b)=={k:item[k]for k in("bytes","sha256")},"exact original pin "+str(p))
 current={"path":str(p),**pin(b),"physical":ph};need(str(p)not in watch or watch[str(p)]==current,"repeat input identity");watch[str(p)]=current;return b
need(ROOT.is_absolute()and not ROOT.exists()and ROOT.parent.is_dir()and not any(x.is_symlink()for x in ROOT.parents),"fresh publication root");P.mkdir(parents=True,mode=0o700)
files={}
def put(name,b,source=None):
 rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and "\\"not in name,"safe public member");p=P/rel;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole publication write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole publication readback");b.decode("utf-8")
 files[name]={"host_path":str(p),**pin(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"ascii_only":b.isascii()}
 if source:files[name]["source_path"]=source
for name,item in q["plain"].items():put(name,read(item),item["path"])
index={"schema":"heptatorch.generator131.complete-report-index.r43.v1","files":{},"reports":{}}
decoded={}
for name,item in q["reports"].items():
 raw=read(item);decoded[name]=json.loads(raw);packed=gzip.compress(raw,compresslevel=9,mtime=0);parts=[]
 for i,off in enumerate(range(0,len(packed),98304)):
  path="data/"+name.replace("/","__")+f".{i:04d}.b64";body=base64.b64encode(packed[off:off+98304])+b"\n";put("reports/"+path,body);index["files"][path]=pin(body);parts.append(path)
 index["reports"][name]={"raw":pin(raw),"compressed":pin(packed),"parts":parts,"original_path":item["path"]}
o=decoded["original131/report.json"];n=decoded["native131/REPORT.json"];s=decoded["source-admission/REPORT.json"]
need(o["status"]=="PASS_CURRENT3950_GENERATOR131"and o["cases"]==131 and o["original_cases"]==94 and o["new_dispatch_cases"]==37,"whole original131")
need(o["native_sha256"]=="f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31"and o["all_inputs_unchanged"]and not o["source_or_expected_numerical_values_modified"],"same-image original comparisons")
need(n["status"]=="PASS_ORIGINAL_GENERATOR131_AND_COMPLETE_RAW_REPLAY_SAME_F846"and n["native131_qualified"]and n["native_executed"]and n["all_original_input_rechecks_passed"],"complete original independent replay")
rr=n["strict_original_readback"];need(rr["cases"]==131 and rr["persistent_children"]==37 and rr["persistent_frames"]==4035 and rr["entry_tool_and_probe_processes"]==71 and rr["dispatcher_probe_processes"]==31,"full raw process populations")
need(s["status"]=="PASS_COMPLETE_GENERATOR131_SOURCE_TOOL_ADMISSION_ONLY"and s["all_bound_inputs_unchanged"],"whole source admission")
put("reports/INDEX.json",enc(index));put("reports/restore_reports.py",q["restore"].encode())
put("producer/controller.py",q["controller"].encode());put("producer/request.json",enc({k:v for k,v in q.items()if k!="controller"}))
args=[sys.executable,"-I","-S","-B",str(P/"reports/restore_reports.py"),"--package",str(P/"reports"),"--inputs-sha256",files["reports/INDEX.json"]["sha256"],"--output",str(ROOT/"restored-reports"),"--report",str(ROOT/"RESTORE_REPORT.json")]
p=subprocess.run(args,capture_output=True,timeout=120);(ROOT/"restore.stdout").write_bytes(p.stdout);(ROOT/"restore.stderr").write_bytes(p.stderr)
need(p.returncode==0 and not p.stderr,"actual public report restore");restored=json.loads((ROOT/"RESTORE_REPORT.json").read_bytes());need(restored["report_count"]==len(index["reports"]),"complete restore population")
for name,item in q["reports"].items():need((ROOT/"restored-reports"/name).read_bytes()==read(item),"original-vs-restored complete report")
put("reports-restore/REPORT.json",(ROOT/"RESTORE_REPORT.json").read_bytes());put("reports-restore/process.json",enc({"argv":args,"exit_code":p.returncode,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"stdout_EOF":True,"stderr_EOF":True}));put("reports-restore/stdout",p.stdout);put("reports-restore/stderr",p.stderr)
for record in list(watch.values()):read(record)
put("producer/INPUTS.json",enc(watch))
value={"schema":"heptatorch.generator131.public-source-payload.r43.v1","status":"PASS_ORIGINAL22_SOURCE_FILES_AND_COMPLETE_REPORT_RESTORATION","source_files":22,"files":files,"file_count":len(files),"bytes":sum(x["bytes"]for x in files.values()),"original_reports":len(index["reports"]),"all_original_inputs_bytes_and_nine_fields_unchanged":True,"all_git_ids_precomputed_only":True,"git_objects_created":False,"full35_qualified":False,"full_pytorch_rewrite_complete":False}
payload=enc(value);(ROOT/"PAYLOAD.json").write_bytes(payload)
print(json.dumps({"status":value["status"],"payload":{"path":str(ROOT/"PAYLOAD.json"),**pin(payload)},"files":len(files),"bytes":value["bytes"],"original_reports":len(index["reports"]),"non_ascii_files":[n for n,f in files.items()if not f["ascii_only"]],"public_restore":{"path":str(ROOT/"RESTORE_REPORT.json"),**pin((ROOT/"RESTORE_REPORT.json").read_bytes())}}),flush=True)
