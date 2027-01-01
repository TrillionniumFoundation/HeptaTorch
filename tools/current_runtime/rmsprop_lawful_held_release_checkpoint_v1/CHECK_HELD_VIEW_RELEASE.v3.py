#!/usr/bin/env python3
"""New source-only diagnostic: complete original VM and recorded valid Owners."""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback,zlib
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
RUNTIME=B/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1/package/source82/tools/current_runtime/source/runtime.hepta"
VM=B/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"
FIX=B/"owner/adam-rankn-state-v1/model-v1"
PINS={RUNTIME:(15889836,"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"),VM:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),FIX/"REPORT.json":(241313,"908c22995119b0b1c30e72bb8764d6267a0767ecd484191e8b66aa265c927a81"),FIX.parent/"CHECK_ORIGINAL_VM_STATE.v1.py":(15303,"d0d9ea9069a4f31ab61e97236b0146389b6d3cab126f7ccdfdec59d8ed8adba9")}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fields(p):
 s=p.lstat();return [getattr(s,k)for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 a=fields(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink");b=p.read_bytes();need(a==fields(p)and len(b)==a[6],"whole stable input")
 if w:need((len(b),pin(b)["sha256"])==tuple(w),"fixed entire input "+str(p))
 return b,dict(path=str(p),content=pin(b),physical_fields=a)
def put(out,name,b):
 p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output")
 need(p.read_bytes()==b,"complete output inverse");return dict(path=name,**pin(b))
def packet(words,payload=b""):
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words)+payload
def forbid(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):raise PermissionError("source diagnostic cannot execute native or network")
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);x=a.parse_args();x.output.mkdir(parents=True,exist_ok=False)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original90/120/2GiB source budget")
 signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.rmsprop.legal-held-view-release.original-VM-diagnostic.v3",status="FAIL",cases=[],files=[],input_bindings_before=[],native_executed=False,Torch_executed=False,original_VM_unchanged=True,host_callee_cuts=False,old_native20_reexecuted=False,full_Owner_qualification=False,aggregate_cgroup_qualification=False,full_SOURCE_admission=None,limits=dict(CPU_seconds=90,wall_seconds=120,AS_bytes=2147483648,nice=19,steps_per_VM=20000000))
 active=None
 try:
  loaded={}
  for p,w in PINS.items():loaded[p],row=read(p,w);r["input_bindings_before"].append(row)
  r["files"].append(put(x.output,"ORIGINAL_SOURCE_VM.py",loaded[VM]))
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",loaded[RUNTIME],re.M)}
  need(len(texts)==4543,"complete actual4543 bodies")
  spec=importlib.util.spec_from_file_location("original_source_vm",VM);V=importlib.util.module_from_spec(spec);exec(compile(loaded[VM],str(VM),"exec"),V.__dict__);sys.addaudithook(forbid)
  fixture_report=json.loads(loaded[FIX/"REPORT.json"]);fixture_files={q["path"]:q for q in fixture_report["files"]}
  parse_cache={}
  def save(label,b):
   packed=gzip.compress(b,compresslevel=1,mtime=0);d=zlib.decompressobj(31);z=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and z==b,"full output gzip CRC/EOF")
   row=put(x.output,label+".gz",packed);row["decoded"]=pin(b);r["files"].append(row);return row
  def invoke(state,label,words,payload=b""):
   request=packet(words,payload);response=bytearray(2048);scratch=bytearray(5056);bufs=[request,response,state,scratch];before=[bytes(b)for b in bufs]
   m=V.VM(texts,maximum_steps=20000000);m.parsed=dict(parse_cache);value=None;error=None
   try:value=m.run("entry",bufs)
   except Exception as ex:error=dict(type=type(ex).__name__,message=str(ex),hia_stack=getattr(ex,"hia_stack",None))
   for n,v in m.parsed.items():
    if n in parse_cache:need(v==parse_cache[n],"unchanged original parsed body")
    parse_cache[n]=v
   after=[bytes(b)for b in bufs]
   detail=dict(result=value,exception=error,steps=m.steps,calls=dict(m.calls),blocks=[[fn,bl,count]for(fn,bl),count in sorted(m.blocks.items())],returns=m.returns,stores=m.stores)
   binfo={}
   for role,old,new in zip(("request","response","owner","scratch"),before,after):
    binfo[role]=dict(before=save(label+"."+role+".before",old),after=save(label+"."+role+".after",new))
   need(before[0]==after[0]and before[3]==after[3],"complete input/scratch remain unchanged")
   row=dict(label=label,words=words,result=value,exception=error,response_words=list(struct.unpack_from("<8Q",response)),owner_status=struct.unpack_from("<Q",state)[0],steps=m.steps,all_buffers=binfo,trace=save(label+".complete-trace",enc(detail)))
   return row,detail
  for rank in(4,5):
   label="rank"+str(rank);prior=next(c for c in fixture_report["cases"]if c["rank"]==rank);w=fixture_files[label+".fixture-complete-owner.gz"]
   packed,row=read(FIX/w["path"],(w["content"]["bytes"],w["content"]["sha256"]));r["input_bindings_before"].append(row);d=zlib.decompressobj(31);decoded=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==w["decoded"]==prior["fixture"]["owner"],"full original valid fixture CRC/SHA/EOF")
   active=bytearray(decoded);handle=prior["fixture"]["handles"]["average"];case=dict(rank=rank,fixture=prior["fixture"],operations=[],status="OBSERVED");r["cases"].append(case)
   r["files"].append(put(x.output,label+".original-fixture.gz",packed))
   prefix=[]
   def observe_prefix(name,words,payload=b""):
    obs,detail=invoke(active,label+"."+name,words,payload);case["operations"].append(obs)
    need(obs["exception"]is None and obs["owner_status"]==0 and obs["response_words"][3]==0,"legal RMSprop prefix "+name)
    return obs["response_words"][6]
   parameter=prior["fixture"]["handles"]["parameter"];gradient=prior["fixture"]["handles"]["gradient"]
   observe_prefix("assign-gradient",[92,parameter,gradient,0,0,0,0,0])
   defaults=struct.pack("<5d3Q",0.125,0.5,0.25,0.0,0.5,1,0,0)
   group=struct.pack("<11Q",1,1,0,*([0]*8))+struct.pack("<Q",parameter)
   optimizer=observe_prefix("create-RMSprop",[71,4,96,160,0,0,0,0],defaults+group)
   need(optimizer!=0,"new genuine RMSprop handle")
   need(observe_prefix("initialize-RMSprop",[77,optimizer,0,0,6,0,0,0])==1,"actual original initialization")
   handle=observe_prefix("publish-square-average",[77,optimizer,0,0,2,0,0,0])
   need(handle!=0,"actual newly created high-rank moment")
   case["published_square_average"]=handle
   need(observe_prefix("drop-optimizer",[78,optimizer,0,0,0,0,0,0])==1,"actual optimizer drop")
   for name,words,payload in (
    ("query-before",[147,1,2,handle,0,0,0,0],b""),
    ("create-storage-view",[147,1,6,handle,96,48,0,0],struct.pack("<6Q",0,1,0,2,2,1)),
    ("query-with-view",[147,1,2,handle,0,0,0,0],b""),
    ("release-base-with-live-view",[147,1,5,handle,0,0,0,0],b"")):
    obs,detail=invoke(active,label+"."+name,words,payload);case["operations"].append(obs)
    if name!="release-base-with-live-view":need(obs["exception"]is None and obs["owner_status"]==0 and obs["response_words"][3]==0,"legal prefix "+label+" "+name)
    if name=="create-storage-view":case["view_handle"]=obs["response_words"][6]
   case["release"]=case["operations"][-1]["response_words"]
   print(json.dumps(dict(rank=rank,release=case["release"],state_status=case["operations"][-1]["owner_status"])),flush=True)
  need(len(r["cases"])==2,"both original fixed ranks fully observed")
  r["original_parser_cache_whole_regeneration"]=[dict(function=n,body=pin(texts[n].encode()),parsed=pin(enc(v)))for n,v in sorted(parse_cache.items())if v==V.parse(texts[n])]
  need(len(r["original_parser_cache_whole_regeneration"])==len(parse_cache),"all original parser records")
  final=[]
  for before in r["input_bindings_before"]:
   _,row=read(Path(before["path"]),(before["content"]["bytes"],before["content"]["sha256"]));need(row==before,"all original input entities unchanged");final.append(row)
  r["input_bindings_after"]=final;r["status"]="PASS_COMPLETE_LEGAL_PREFIX_AND_OBSERVED_RELEASE_DIAGNOSTIC"
 except BaseException as ex:
  r["failure"]=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
  if active is not None:put(x.output,"failure.last-owner.bin",bytes(active))
 finally:
  signal.alarm(0);r.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
  if r["CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ACTUAL_RESOURCE_BOUND"
  put(x.output,"REPORT.json",enc(r));print(json.dumps({k:r.get(k)for k in("status","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(not r["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
