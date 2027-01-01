#!/usr/bin/env python3
"""Observe one invocation of the unchanged original648 exact-byte replay."""
import base64,hashlib,json,os,resource,runpy,signal,stat,sys,time,zlib
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original648-replay-observer-v1")
DONOR=Path("/tmp/heptatorch-source-original648-fixed-donors-v1")
STAGE=Path("/tmp/heptatorch-source-remote-current4483-v1/original-stage-v14-v3")
OUT=Path("/tmp/heptatorch-source-original648-replay-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return[getattr(s,k)for k in FIELDS]
resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
started=time.monotonic();cpu=time.process_time();need(not ROOT.exists()and not OUT.exists(),"one new exact replay identity");ROOT.mkdir(mode=0o700)
reads=[]
def read(p,want):
 need(p.is_file()and not p.is_symlink(),"ordinary exact complete input")
 with p.open("rb")as f:
  before=os.fstat(f.fileno());raw=f.read();after=os.fstat(f.fileno())
 need(pin(raw)==want and fields(before)==fields(after)==fields(p.stat())and stat.S_ISREG(before.st_mode),"whole stable original bytes")
 reads.append(dict(path=str(p),**pin(raw),nine_fields=fields(after),complete_EOF=True));return raw
def emit(name,b):
 p=ROOT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete created observer record");return dict(path=str(p),**pin(b))
fetch=read(DONOR/"REPORT.json",dict(bytes=2003,sha256="4d6d442ecf9acff079b1e43f8a56bd898f5f0a25ecac4127e8303cbff0531617"))
need(json.loads(fetch)["status"]=="PASS_ALL490_WHOLE_FIXED_GIT_DONORS_AND38_ORIGINAL_BOOTSTRAP_ROLES","actual complete new donor restoration")
script=DONOR/"bootstrap/REPLAY_SELECTED_ORIGINAL_BYTES.py"
read(script,dict(bytes=10133,sha256="280679b6c8cc251952ba865cc19fcd7b7d25bcf2c8dde238fb9d8fe6db9b94da"))
carrier=json.loads(read(DONOR/"bootstrap/previous-recovery/REPORT.zlib.json",dict(bytes=343439,sha256="a2589093ab76cf3aa7ad579951cad2934d064fbaa95188dc3cd6a93dbab64dd8")))
compressed=base64.b64decode(carrier["zlib_base64"],validate=True);need(pin(compressed)==carrier["compressed"],"complete previous report compressed bytes")
dec=zlib.decompressobj();prior=dec.decompress(compressed,2046622)
need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(prior)==dict(bytes=2046621,sha256="de925e2b3ca085d247fdb982edd07bd8592d0702de471b40352db72e244d8f75")==carrier["original"],"complete one-stream original prior report inverse")
emit("PREVIOUS_REPORT.original.json",prior);del carrier,compressed,prior
sys.argv=[str(script),"--root",str(STAGE),"--manifest",str(DONOR/"bootstrap/capsule/MANIFEST.json"),"--parts",str(DONOR/"bootstrap/capsule/parts"),"--previous-report",str(ROOT/"PREVIOUS_REPORT.original.json"),"--git-cache",str(DONOR/"Git-objects"),"--output",str(OUT)]
emit("REQUEST.json",enc(dict(argv=sys.argv,resource=dict(CPU_seconds=90,alarm_seconds=120,address_space_bytes=1073741824,outer_seconds=130),original_control_unchanged=True,whole_original_population=648,source_executed=False,models_executed=False)))
exit_code=0;error=None
try:runpy.run_path(str(script),run_name="__main__")
except SystemExit as e:
 exit_code=e.code if type(e.code)is int else(0 if e.code is None else 1)
except BaseException as e:
 exit_code=1;error=dict(type=type(e).__name__,message=str(e))
signal.alarm(0)
for r in reads:need(fields(Path(r["path"]).stat())==r["nine_fields"],"all observer inputs unchanged")
report=read(OUT/"REPORT.json",pin((OUT/"REPORT.json").read_bytes()))if(OUT/"REPORT.json").is_file()else None
j=json.loads(report)if report is not None else None
elapsed=time.monotonic()-started;CPU=time.process_time()-cpu
good=exit_code==0 and error is None and j is not None and j["status"]=="PASS_ALL648_COMPLETE_ORIGINAL_BYTE_REPLAYS"and j["recovered_bodies"]==648 and j["recovered_bytes"]==93614848 and elapsed<=120 and CPU<=90
obs=dict(status="PASS_ORIGINAL648_REAL_REPLAY"if good else"FAIL_ORIGINAL648_REAL_REPLAY",original_exit_code=exit_code,error=error,elapsed_seconds=elapsed,CPU_seconds=CPU,RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),reads=reads,original_report=dict(path=str(OUT/"REPORT.json"),**pin(report))if report is not None else None,models_executed=False,SOURCE_executed=False,native_executed=False,historical_entities_recreated=False,full_SOURCE_admission=None)
r=emit("REPORT.json",enc(obs));print(json.dumps(dict(observer=r,status=obs["status"],full_SOURCE_admission=None),sort_keys=True))
raise SystemExit(0 if good else 1)
