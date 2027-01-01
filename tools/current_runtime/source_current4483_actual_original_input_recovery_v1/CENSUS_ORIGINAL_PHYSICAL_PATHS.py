#!/usr/bin/env python3
"""Read complete fixed alias records and census the original physical paths."""
import hashlib,json,os,resource,signal,stat,time
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original-physical-map-census-v1")
STAGE=Path("/tmp/heptatorch-source-remote-current4483-v1/original-stage-v14-v3/derived-values")
OLD=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return[getattr(s,k)for k in FIELDS]
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
start=time.monotonic();cpu=time.process_time();need(not ROOT.exists(),"new physical census root");ROOT.mkdir(mode=0o700);observations=[]
def emit(name,b):
 p=ROOT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole newly preserved original record");return dict(path=str(p),**pin(b))
def read(name,p,want):
 need(p.is_file()and not p.is_symlink(),"ordinary original metadata")
 with p.open("rb")as f:
  before=os.fstat(f.fileno());raw=f.read();after=os.fstat(f.fileno())
 need(pin(raw)==want and fields(before)==fields(after)==fields(p.stat())and stat.S_ISREG(before.st_mode),"exact complete original metadata bytes and current identity")
 observations.append(dict(path=str(p),**pin(raw),nine_fields=fields(after),complete_EOF=True,copy=emit(name,raw)))
 return json.loads(raw)
spec=read("INSTALL_SPEC.original.json",STAGE/"metadata/INSTALL_SPEC.json",dict(bytes=1175961,sha256="44308695b7ba6954c036043c22b1c82b60306f133d4f1a8f76f82c9dac86b356"))
aliases=read("READ_ALIASES.original.json",OLD/"ai-current-source-inputs-v2/READ_ALIASES.json",dict(bytes=871023,sha256="1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442"))
dirs=read("DIRECTORY_ALIASES.original.json",OLD/"ai-current-source-inputs-v2/DIRECTORY_ALIASES.json",dict(bytes=189465,sha256="3e807535114af9462dc6d5d943c6c4d8de29bdcfae8b4e2573084778376e3764"))
locations=read("CURRENT_LOCATION_ALIASES.original.json",STAGE/"inputs/CURRENT_LOCATION_ALIASES.json",dict(bytes=28196,sha256="1b26c2e7a2e69af9392a2aa491338cec1c897717c575f11837fa17f16120e73c"))
need(len(spec["fixed_inputs"])==2564,"all original fixed source roles")
rows=[];present=0;length_equal=0
for row in spec["fixed_inputs"]:
 p=Path(row["path"])
 try:
  s=p.lstat();r=dict(expected=row,present=True,ordinary=stat.S_ISREG(s.st_mode),nine_fields=fields(s),size_equal=s.st_size==row["bytes"])
  present+=1;length_equal+=int(r["ordinary"]and r["size_equal"])
 except OSError as e:r=dict(expected=row,present=False,error=dict(type=type(e).__name__,errno=e.errno,message=str(e)))
 rows.append(r)
def shape(v):
 if type(v)is dict:return dict(type="dict",length=len(v),keys=list(v)[:24],sample={k:x for k,x in list(v.items())[:2]})
 if type(v)is list:return dict(type="list",length=len(v),sample=v[:2])
 return v
def summary(v):return{k:shape(x)for k,x in v.items()}
census=emit("COMPLETE2564_PHYSICAL_PATH_CENSUS.json",enc(dict(schema="heptatorch.source147.original-physical-path-census.v1",reads=observations,rows=rows,all_original_bytes_hashed=False,historical_identity_inherited=False,full_SOURCE_admission=None)))
report=dict(status="PASS_COMPLETE_ORIGINAL_METADATA_READS_AND2564_PATH_OBSERVATIONS",original_roles=len(rows),present_roles=present,ordinary_length_equal_roles=length_equal,missing_roles=len(rows)-present,complete_census=census,aliases=summary(aliases),directory_aliases=summary(dirs),current_locations=summary(locations),elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,models_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
rp=emit("REPORT.json",enc(report));print(json.dumps(dict(report=rp,present_roles=present,ordinary_length_equal_roles=length_equal,missing_roles=len(rows)-present),sort_keys=True))
