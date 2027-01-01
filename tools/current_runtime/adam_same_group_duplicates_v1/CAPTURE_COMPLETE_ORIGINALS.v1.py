#!/usr/bin/env python3
"""Archive complete original duplicate8 executions without rerunning any workload."""
import argparse,base64,hashlib,json,os,resource,signal,stat,time,zipfile
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=BASE/"root-adam-duplicate8-v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def read(p):
 need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input")
 with p.open("rb")as f:
  before=physical(os.fstat(f.fileno()));need(stat.S_ISREG(before["st_mode"]),"regular file");b=f.read();after=physical(os.fstat(f.fileno()))
 need(before==after==physical(p.stat())and len(b)==before["st_size"],"stable complete input")
 return b,before
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only write")
 need(p.read_bytes()==b,"whole write inverse");return pin(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),"new capture identity")
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 def expired(*unused):raise TimeoutError("original90-second capture bound")
 signal.signal(signal.SIGALRM,expired);signal.alarm(90)
 started,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True)
 report=dict(schema="heptatorch.adam-duplicate8.complete-original-custody.v1",status="FAIL",native_executed=False,Torch_executed=False,original_execution_retried=False,original_JSON_reencoded=False,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19))
 try:
  inputs={}
  for directory in("actual-reference8-v1","actual-native8-v2","native-controls-v1","fixed-inputs-v1"):
   for p in sorted((ROOT/directory).rglob("*")):
    if p.is_file():inputs["duplicate8/"+str(p.relative_to(ROOT))]=p
  for p in sorted(ROOT.iterdir()):
   if p.is_file()and p.suffix in(".py",".json"):inputs["duplicate8/"+p.name]=p
  client=BASE/"precision/adam-f64-rank64-native20-v1/client-source-v1"
  for p in sorted(client.rglob("*")):
   if p.is_file():inputs["fixed-client/"+str(p.relative_to(client))]=p
  binding=BASE/"precision/adam-f64-rank64-native20-v1/image-binding-v1"
  for name in("NATIVE_IMAGE_BINDING.json","REPORT.json"):inputs["original-image-binding/"+name]=binding/name
  inputs["fixed-reference-site/INSTALLED_SITE_MANIFEST.json"]=BASE/"precision/lowprecision-rankn-sgd-v5/actual-reference-audit-v3/result/INSTALLED_SITE_MANIFEST.json"
  need(len(inputs)<300,"fixed file bound")
  expected={"duplicate8/actual-reference8-v1/result/REPORT.json":(1237672,"5ff5c908f3cf40a5915ea01b8733bf0d7b287fd8c8b009091021ba0b4f51a11e"),"duplicate8/actual-reference8-v1/TERMINAL.json":(3312,"b6c31effd766af20ebffb6283f0224c7af94393c645330a11d1f90bc5580e61a"),"duplicate8/actual-native8-v2/result/REPORT.json":(2410382,"f78be37cef37ec0be3af675ee6e83fb884d8e99e9b3c44bf37093da2eeeaf404"),"duplicate8/actual-native8-v2/TERMINAL.json":(7342,"36aa9334136b671b0d7ebe6107adc3db94ea51b4a942728dd4e3cc2e2008be5c")}
  archive=a.output/"COMPLETE_ORIGINALS.zip";members=[];watched={};total=0
  with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True)as z:
   for name,p in sorted(inputs.items()):
    b,observation=read(p);q=pin(b)
    if name in expected:need((len(b),q["sha256"])==expected[name],"fixed original result")
    total+=len(b);need(total<=67108864,"bounded full extent")
    info=zipfile.ZipInfo(name,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=observation["st_mode"]<<16;info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
    members.append(dict(path=name,source_path=str(p),content=q,physical=observation));watched[name]=(p,q,observation)
   manifest=enc(dict(schema="heptatorch.adam-duplicate8.original-member-inventory.v1",files=members,payload_bytes=total,source_native65_shared_custody="reports/checkpoint216-root-review/ROOT_REVIEW.json"))
   z.writestr("ORIGINAL_INVENTORY.json",manifest)
  with zipfile.ZipFile(archive)as z:
   need(z.testzip()is None and len(z.infolist())==len(members)+1,"complete ZIP CRC and member count")
   for name,(p,w,observation)in watched.items():
    b,after=read(p);need(after==observation and pin(b)==w,"all original entities unchanged")
    restored=z.read(name);need(restored==b and pin(restored)==w,"whole member inverse")
   need(z.read("ORIGINAL_INVENTORY.json")==manifest,"whole inventory inverse")
  raw=archive.read_bytes();archive_pin=pin(raw);parts=[]
  for i,offset in enumerate(range(0,len(raw),393216)):
   block=raw[offset:offset+393216];body=enc(dict(schema="heptatorch.adam-duplicate8.original-zip-part.v1",archive=archive_pin,index=i,offset=offset,decoded=pin(block),encoding="base64",data=base64.b64encode(block).decode()))
   name="parts/part-%04d.json"%i;parts.append(dict(path=name,index=i,offset=offset,decoded_bytes=len(block),**put(a.output/name,body)))
  index=enc(dict(schema="heptatorch.adam-duplicate8.complete-original-index.v1",archive=archive_pin,members=members,member_count=len(members)+1,payload_bytes=total,inventory=pin(manifest),parts=parts,all_original_inputs_unchanged=True,all_member_inverse_equal=True,source_native_or_Torch_reexecution=False))
  index_pin=put(a.output/"COMPLETE_INDEX.json",index)
  need(time.process_time()-cpu<=60 and time.monotonic()-started<=90,"original capture actual bounds")
  report.update(status="PASS_COMPLETE_ORIGINAL_REFERENCE8_NATIVE8_AND_WHOLE_INVERSE",archive=archive_pin,index=index_pin,parts=parts,members=len(members)+1,original_payload_bytes=total,all_original_files_unchanged=True,all_member_inverse_equal=True)
 except BaseException as e:report.update(error_type=type(e).__name__,error=str(e));raise
 finally:
  signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
  put(a.output/"REPORT.json",enc(report))
 print(json.dumps({k:report[k]for k in("status","archive","index","members","original_payload_bytes","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
