#!/usr/bin/env python3
"""Independent GitHub input recovery; original SOURCE is never launched here."""
import argparse,base64,collections,concurrent.futures,hashlib,json,os,re,resource,shutil,signal,stat,subprocess,sys,time,urllib.error,urllib.request,zlib
from pathlib import Path
REPOSITORY="TrillionniumFoundation/HeptaTorch"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
CHILD_RUNNER='import resource,runpy,signal,sys\nresource.setrlimit(resource.RLIMIT_CPU,(90,90))\nresource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))\nsignal.alarm(120)\np=sys.argv[1];sys.argv=sys.argv[1:];runpy.run_path(p,run_name="__main__")\n'
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gs(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return [getattr(s,k)for k in FIELDS]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete created-file readback")
 return dict(path=str(p),**pin(b))
def read(p,want=None,git=None):
 need(p.is_file()and not p.is_symlink(),"ordinary input path "+str(p))
 with p.open("rb")as f:
  before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
 need(stat.S_ISREG(before.st_mode)and fields(before)==fields(after)==fields(p.stat()),"stable full nine-field read")
 if want is not None:need(pin(b)==want,"whole input bytes and SHA256 "+str(p))
 if git is not None:need(gs(b)==git,"whole Git blob identity")
 return b,dict(path=str(p),**pin(b),before=fields(before),after=fields(after),complete_EOF=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise ValueError("immutable Git API request must not redirect")
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--bootstrap",required=True);ap.add_argument("--bootstrap-sha256",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 root=Path(a.output).resolve();root.mkdir(parents=True,exist_ok=False);started=time.monotonic();phase="bootstrap";failure=None;fetched=[];processes=[];census=None
 cache=root/"Git-objects";cache.mkdir();source=root/"original-v14";source.mkdir();api=root/"Git-api-responses";api.mkdir()
 token=os.environ.get("GITHUB_TOKEN","");need(token,"explicit read-only GitHub Actions token is required")
 need(os.environ.get("GITHUB_REPOSITORY",REPOSITORY)==REPOSITORY,"one authorized repository")
 def fetch(row):
  sha=row["git_blob_sha"];want={k:row[k]for k in("bytes","sha256")};need(re.fullmatch("[0-9a-f]{40}",sha)is not None and type(want["bytes"])is int and 0<=want["bytes"]<=67108864,"bounded pinned Git object")
  p=cache/sha
  if p.exists():b,observed=read(p,want,sha);return dict(git_blob_sha=sha,**want,current_read=observed,reused_complete_local_Git_object=True)
  url="https://api.github.com/repos/"+REPOSITORY+"/git/blobs/"+sha
  request=urllib.request.Request(url,headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28","User-Agent":"HeptaTorch-source147-fixed-input-recovery"})
  opener=urllib.request.build_opener(NoRedirect);limit=2*want["bytes"]+1048576
  with opener.open(request,timeout=45)as response:
   need(response.status==200 and response.geturl()==url,"exact immutable Git response")
   raw=response.read(limit+1);need(len(raw)<=limit and response.read(1)==b"","complete bounded Git API response")
  obj=json.loads(raw);need(obj.get("sha")==sha and obj.get("encoding")=="base64"and obj.get("size")==want["bytes"],"exact Git API object metadata")
  text="".join(obj["content"].split());b=base64.b64decode(text,validate=True);need(base64.b64encode(b).decode()==text and pin(b)==want and gs(b)==sha,"complete authenticated Git blob bytes")
  response_row=put(api/(sha+".json"),raw);put(p,b);_,observed=read(p,want,sha)
  return dict(git_blob_sha=sha,**want,current_read=observed,complete_API_response=response_row,reused_complete_local_Git_object=False)
 def fetch_all(rows,label):
  unique={}
  for row in rows:
   key=row["git_blob_sha"];value={k:row[k]for k in("git_blob_sha","bytes","sha256")}
   if key in unique:need(unique[key]==value,"same immutable object requires same complete bytes")
   else:unique[key]=value
  errors=[]
  with concurrent.futures.ThreadPoolExecutor(max_workers=8)as pool:
   futures={pool.submit(fetch,row):sha for sha,row in unique.items()}
   for future in concurrent.futures.as_completed(futures):
    try:fetched.append(future.result())
    except Exception as e:errors.append(dict(git_blob_sha=futures[future],type=type(e).__name__,message=str(e)))
  put(root/(label+"_FETCH_REPORT.json"),enc(dict(schema="heptatorch.source147.complete-immutable-Git-fetch.v1",requested=list(unique.values()),errors=errors,complete=not errors,complete_readbacks=[x for x in fetched if x["git_blob_sha"]in unique])))
  need(not errors,"every required immutable Git source must be available")
 def child(name,script,args):
  d=root/"processes"/name;d.mkdir(parents=True,exist_ok=False);command=[sys.executable,"-I","-S","-B","-c",CHILD_RUNNER,str(script),*map(str,args)]
  request=dict(schema="heptatorch.source147.byte-recovery-child-request.v1",name=name,command=command,cwd=str(source),resource=dict(cpu_seconds=90,alarm_seconds=120,address_space_bytes=1073741824,outer_seconds=130),source_script=pin(read(script)[0]),SOURCE_executed=False)
  put(d/"START.json",enc(request));begin=time.monotonic();timed_out=False
  with(d/"stdout.log").open("xb")as stdout,(d/"stderr.log").open("xb")as stderr:
   p=subprocess.Popen(command,cwd=source,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},start_new_session=True)
   try:exit_code=p.wait(timeout=130)
   except subprocess.TimeoutExpired:
    timed_out=True
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    exit_code=p.wait(timeout=15)
   stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  out_bytes,out_read=read(d/"stdout.log");err_bytes,err_read=read(d/"stderr.log")
  result=dict(schema="heptatorch.source147.byte-recovery-child-terminal.v1",name=name,pid=p.pid,exit_code=exit_code,timed_out=timed_out,waited=True,elapsed_seconds=time.monotonic()-begin,stdout=out_read,stderr=err_read,whole_stdout_bytes=len(out_bytes),whole_stderr_bytes=len(err_bytes),SOURCE_executed=False)
  put(d/"TERMINAL.json",enc(result));processes.append(result);need(exit_code==0 and not timed_out,"complete recovery stage failed: "+name)
 try:
  bootstrap_raw,bootstrap_read=read(Path(a.bootstrap));need(pin(bootstrap_raw)["sha256"]==a.bootstrap_sha256,"whole launch-bound bootstrap");bootstrap=json.loads(bootstrap_raw)
  need(bootstrap["schema"]=="heptatorch.source147.Actions-original-byte-recovery-bootstrap.v1"and bootstrap["repository"]==REPOSITORY and bootstrap["source_execution_enabled"]is False,"exact input recovery-only bootstrap")
  need(bootstrap["fixed_source_population"]==dict(paths=2564,path_bytes=632795795,unique_bodies=1215,unique_bytes=429365878),"complete original input population")
  put(root/"BOOTSTRAP.json",bootstrap_raw);phase="all immutable reconstruction and capsule inputs";fetch_all(bootstrap["inputs"],"BOOTSTRAP")
  names=set()
  for row in bootstrap["inputs"]:
   relative=Path(row["relative_path"]);need(not relative.is_absolute()and".."not in relative.parts and str(relative)not in names,"one ordinary explicit input destination");names.add(str(relative));b,_=read(cache/row["git_blob_sha"],{k:row[k]for k in("bytes","sha256")},row["git_blob_sha"]);put(source/relative,b)
  manifest=json.loads(read(source/"capsule/MANIFEST.json",dict(bytes=276306,sha256="e2659e32a3aa60522d731029283cfc5b4cba06addac54f61865efc4b8205ef10"))[0]);rows=[]
  for historical,row in manifest["selected_sources"].items():
   if row["route"]=="Git":rows.append(dict(git_blob_sha=row["git_blob_sha"],**row["pin"]))
  need(len(rows)==452,"all original Git source occurrences");phase="all452 original Git sources";fetch_all(rows,"SELECTED_ORIGINS")
  phase="original13 members, deterministic v14 derivation and original complete preflight";child("original-v14-preflight",source/"RESTORE_COMPLETE_STANDALONE_SOURCE.py",[])
  carrier=json.loads(read(source/"previous-recovery/REPORT.zlib.json")[0]);compressed=base64.b64decode(carrier["zlib_base64"],validate=True);need(pin(compressed)==carrier["compressed"],"whole previous recovery compressed bytes")
  decoder=zlib.decompressobj();prior=decoder.decompress(compressed,carrier["original"]["bytes"]+1);need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(prior)==carrier["original"],"whole original recovery report inverse");put(source/"previous-recovery/REPORT.json",prior)
  phase="all648 exact original byte recovery";child("all648-recorded-origins",source/"REPLAY_SELECTED_ORIGINAL_BYTES.py",["--root",source,"--manifest",source/"capsule/MANIFEST.json","--parts",source/"capsule/parts","--previous-report",source/"previous-recovery/REPORT.json","--git-cache",cache,"--output",root/"replayed648"])
  phase="whole original positioned source inverses";child("complete-positioned-source-inverses",source/"RECOVER_POSITIONED_SOURCE_INVERSES_V3.py",["--root",source,"--output",root/"positioned-sources"])
  phase="complete fixed input byte census";spec=json.loads(read(source/"derived-values/metadata/INSTALL_SPEC.json")[0]);fixed=collections.defaultdict(list)
  for row in spec["fixed_inputs"]:fixed[(row["bytes"],row["sha256"])].append(row["path"])
  need(len(spec["fixed_inputs"])==2564 and sum(x["bytes"]for x in spec["fixed_inputs"])==632795795 and len(fixed)==1215 and sum(x[0]for x in fixed)==429365878,"all original path and unique-byte totals")
  sizes={x[0]for x in fixed};available={};observed=[]
  candidates=[cache,source/"original-values",source/"derived-values",root/"replayed648/bodies",root/"replayed648/origins",root/"positioned-sources/bodies"]
  for candidate in candidates:
   for path in sorted(candidate.rglob("*")):
    if not path.is_file():continue
    need(not path.is_symlink(),"ordinary recovered input candidate")
    if path.stat().st_size not in sizes:continue
    b,observation=read(path);key=(len(b),hashlib.sha256(b).hexdigest())
    if key in fixed:
     observed.append(observation);available.setdefault(key,dict(bytes=key[0],sha256=key[1],fixed_paths=fixed[key],complete_current_source=observation))
  missing=[dict(bytes=k[0],sha256=k[1],fixed_paths=v)for k,v in sorted(fixed.items())if k not in available]
  census=dict(schema="heptatorch.source147.complete-original-fixed-input-byte-census.v1",fixed_paths=2564,fixed_path_bytes=632795795,unique_fixed_bodies=1215,unique_fixed_bytes=429365878,available_unique_bodies=len(available),available_unique_bytes=sum(k[0]for k in available),missing_unique_bodies=len(missing),missing_unique_bytes=sum(x["bytes"]for x in missing),complete_current_reads=observed,available=list(available.values()),missing=missing,all_fixed_inputs_available=not missing,historical_entities_recreated=False,full_SOURCE_admission=None)
  put(root/"COMPLETE_FIXED_INPUT_CENSUS.json",enc(census));put(root/"MISSING_FIXED_INPUTS.json",enc(missing))
 except BaseException as e:failure=dict(phase=phase,type=type(e).__name__,message=str(e))
 result=dict(schema="heptatorch.source147.Actions-fixed-input-recovery-result.v1",status="PASS_COMPLETE_ORIGINAL_BYTE_RECOVERY_ONLY"if failure is None else"FAILED_ORIGINAL_BYTE_RECOVERY",failure=failure,phase=phase,processes=processes,Git_objects_fully_read=len({x["git_blob_sha"]for x in fetched}),elapsed_seconds=time.monotonic()-started,all_fixed_inputs_available=bool(census and census["all_fixed_inputs_available"]),available_unique_bodies=census["available_unique_bodies"]if census else None,missing_unique_bodies=census["missing_unique_bodies"]if census else None,missing_unique_bytes=census["missing_unique_bytes"]if census else None,original_SOURCE_resource=dict(inner_seconds=180,outer_seconds=420,memory_bytes=2147483648),GitHub_execution=os.environ.get("GITHUB_ACTIONS")=="true",GitHub_run_id=os.environ.get("GITHUB_RUN_ID"),GitHub_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"),historical_H_release_retried=False,historical_entities_recreated=False,models_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None,original32_admission=None)
 put(root/"FINAL_REPORT.json",enc(result));print(json.dumps({k:result[k]for k in("schema","status","failure","elapsed_seconds","all_fixed_inputs_available","available_unique_bodies","missing_unique_bodies","missing_unique_bytes","SOURCE_executed","full_SOURCE_admission")},sort_keys=True));return 0 if failure is None else 1
if __name__=="__main__":sys.exit(main())
