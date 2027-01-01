#!/usr/bin/env python3
"""Original HIA VM on an exact newly sampled lawful native Owner; no native execution."""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,struct,sys,time,traceback,zlib
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
RUNTIME=B/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1/package/source82/tools/current_runtime/source/runtime.hepta"
VM=B/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py"
PREFIX=B/"source/rmsprop-release-v1/actual-native-prefix-v2"
PINS={RUNTIME:(15889836,"1ccddf5458bc5e40f2f454dbb6a42a40eccfcb3ab13ccaea7e90f43853a26873"),VM:(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),PREFIX/"REPORT.json":(524404,"08e128381c314cfd1438610e526a7def888f8ac92cc6c59df7f916e63e4ee988")}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def fields(p):
 s=p.lstat();return [getattr(s,k)for k in("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w=None):
 a=fields(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink");b=p.read_bytes();need(a==fields(p)and len(b)==a[6],"whole stable input")
 if w:need((len(b),pin(b)["sha256"])==tuple(w),"fixed entire input "+str(p))
 return b,dict(path=str(p),content=pin(b),physical_fields=a)
def put(out,n,b):
 p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only")
 need(p.read_bytes()==b,"whole output inverse");return dict(path=n,**pin(b))
def save(out,n,b):
 z=gzip.compress(b,compresslevel=1,mtime=0);d=zlib.decompressobj(31);q=d.decompress(z)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and q==b,"complete gzip inverse")
 r=put(out,n+".gz",z);r["decoded"]=pin(b);return r
def forbid(event,args):
 if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):raise PermissionError("VM observer cannot execute native or network")
def split_frames(raw,magic):
 out=[];at=0
 while at<len(raw):
  need(at+16<=len(raw)and raw[at:at+8]==magic,"exact frame boundary");n=struct.unpack_from("<Q",raw,at+8)[0];need(32<=n<=16777216 and at+16+n<=len(raw),"whole frame size");out.append(raw[at:at+16+n]);at+=16+n
 need(at==len(raw),"complete frame EOF");return out
def main():
 p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 need(resource.getrlimit(resource.RLIMIT_CPU)==(90,90)and resource.getrlimit(resource.RLIMIT_AS)==(2147483648,2147483648)and os.getpriority(os.PRIO_PROCESS,0)==19,"original90/120/2GiB nice19")
 signal.alarm(120);start,cpu=time.monotonic(),time.process_time()
 r=dict(schema="heptatorch.rmsprop.actual-native-owner-single-held-release-fix.v11",status="FAIL",native_executed=False,Torch_executed=False,original_VM_unchanged=True,opcode_observer_only=True,host_callee_cuts=False,actual_owner_modified=False,whole_Owner_qualification=False,full_SOURCE_admission=None,aggregate_cgroup_qualification=False,input_bindings_before=[],operations=[],files=[],limits=dict(CPU_seconds=90,wall_seconds=120,AS_bytes=2147483648,nice=19,steps=20000000))
 active=None
 try:
  loaded={}
  for path,w in PINS.items():loaded[path],rec=read(path,w);r["input_bindings_before"].append(rec)
  prefix=json.loads(loaded[PREFIX/"REPORT.json"]);need(prefix["status"]=="PASS_EXACT_RECORDED724_PREFIX_AND_SIX_STOPPED_OWNER_READS"and len(prefix["frames"])==724 and all(x["whole_response_equal"]is True for x in prefix["frames"]),"entire exact lawful native prefix")
  need(prefix["native_terminal"]["exit_code"]==0 and prefix["native_terminal"]["wait_returned"]is True and prefix["native_terminal"]["stdout_EOF"]is True and prefix["native_terminal"]["stderr_EOF"]is True,"new native actual terminal")
  snap=next(s for s in prefix["snapshots"]if s["after_frame"]==723);need(len(snap["candidates"])==1,"unique actual candidate")
  w=snap["candidates"][0]["owner"];packed,rec=read(PREFIX/w["path"],(w["bytes"],w["sha256"]));r["input_bindings_before"].append(rec)
  d=zlib.decompressobj(31);body=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(body)==w["decoded"],"complete actual captured Owner CRC/EOF")
  r["recorded_native_owner"]=w;r["files"].append(put(a.output,"ORIGINAL_CAPTURED_OWNER.gz",packed));active=bytearray(body)
  streams={}
  for name,magic in(("requests.frames.bin",b"HTOWNR01"),("responses.frames.bin",b"HTOWNS01")):
   iw=next(x for x in prefix["input_bindings_before"]if x["path"].endswith("/"+name));raw,rec=read(PREFIX/"original"/name,(iw["content"]["bytes"],iw["content"]["sha256"]));r["input_bindings_before"].append(rec);streams[name]=split_frames(raw,magic)
  need(len(streams["requests.frames.bin"])==len(streams["responses.frames.bin"])==730,"whole original730 inputs")
  request=streams["requests.frames.bin"][723][16:];expected=streams["responses.frames.bin"][723][16:]
  need(struct.unpack_from("<8Q",request,32)==(147,1,5,8606711816,0,0,0,0),"same exact original public release")
  texts={m[1].decode():m[0].decode()for m in re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",loaded[RUNTIME],re.M)};need(len(texts)==4543,"entire original4543")
  fixed_patch={}
  for path,pin_value in {"BEFORE.hepta":[3006,"95198b13d48b4eaaff2842bc42f54d5c1b8eb221011ec3edcc6c13251a3a23a4"],"AFTER.hepta":[4537,"0bcbcfd0241f67e30685232bfd9326468bbfdb4c835ea6b3024edad31af1f407"],"COMPLETE_BODY_RELATION.json":[60628,"c303a9dd1018b5bfb70cb1dcfe5ebd592d57789e09a9c647ab44ac173aecb312"]}.items():
   raw_patch,patch_binding=read(B/"source/rmsprop-release-v1/release-body-v1"/path,pin_value);r["input_bindings_before"].append(patch_binding);fixed_patch[path]=raw_patch
  patch_name="scanad3845_previous_tensor_row_release";need(texts[patch_name].encode()==fixed_patch["BEFORE.hepta"],"exact sole old function body")
  patch_relation=json.loads(fixed_patch["COMPLETE_BODY_RELATION.json"])
  need(patch_relation["whole_before_utf8"].encode()==fixed_patch["BEFORE.hepta"]and patch_relation["whole_after_utf8"].encode()==fixed_patch["AFTER.hepta"]and patch_relation["full_forward_and_inverse_equal"]is True,"complete fixed single-body inverse")
  texts[patch_name]=fixed_patch["AFTER.hepta"].decode();need(len(texts)==4543,"all4543 original ABI names retained")
  r["single_fixed_HIA_patch"]={"before":pin(fixed_patch["BEFORE.hepta"]),"after":pin(fixed_patch["AFTER.hepta"]),"relation":pin(fixed_patch["COMPLETE_BODY_RELATION.json"]),"all_other4542_bodies_unchanged":True}
  spec=importlib.util.spec_from_file_location("original_VM",VM);V=importlib.util.module_from_spec(spec);exec(compile(loaded[VM],str(VM),"exec"),V.__dict__);sys.addaudithook(forbid)
  r["files"].append(put(a.output,"ORIGINAL_SOURCE_VM.py",loaded[VM]))
  m=V.VM(texts,maximum_steps=20000000);seen=[];last_release=[None];release_visits=[];original_op=m.op
  def observe_op(op,args,attr,outputs):
   if op=="call"and attr.get("function")=="scanad3845_previous_tensor_row_release":
    last_release[0]=args[1];release_visits.append(dict(node=args[1],steps=m.steps,caller_stack=list(m.stack)))
   if op=="call"and attr.get("function")=="terror":
    original_internal=save(a.output,"terror-"+str(len(seen))+".internal-owner-before-error",bytes(args[0]));r["files"].append(original_internal)
    seen.append(dict(hia_call_stack=list(m.stack),error=args[1],state_error_before=struct.unpack_from("<Q",args[0])[0],steps=m.steps,active_tensor_row_release_node=last_release[0],actual_internal_owner_before_error=original_internal))
   return original_op(op,args,attr,outputs)
  m.op=observe_op
  need(m.run("state_header",[active])==0 and bytes(active)==body,"original full state header validates exact sampled bytes without mutation")
  need(m.run("object_size",[snap["candidates"][0]["slots"],snap["candidates"][0]["pool"]])==len(active),"original source computes full physical extent")
  response=bytearray(2048);scratch=bytearray(5056);bufs=[request,response,active,scratch];before=[bytes(b)for b in bufs]
  result=m.run("entry",bufs);after=[bytes(b)for b in bufs]
  trace=dict(steps=m.steps,calls=dict(m.calls),blocks=[[f,b,n]for(f,b),n in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,terror_events=seen)
  r["files"].append(save(a.output,"COMPLETE_ORIGINAL_VM_TRACE",enc(trace)));r["terror_events"]=seen;r["returned_size"]=result;r["response_words"]=list(struct.unpack_from("<8Q",response));r["owner_status"]=struct.unpack_from("<Q",active)[0]
  r["direct_entry_equals_native_wrapped_response"]=bytes(response[:result])==expected
  r["original_failure_response"]=pin(expected)
  r["new_success_response"]=pin(bytes(response[:result]))
  r["actual_tensor_row_release_visits"]=release_visits
  r["recorded_error_repaired"]=r["response_words"][3]==0 and r["owner_status"]==0 and not seen
  r["files"].append(put(a.output,"ORIGINAL_NATIVE_ERROR_RESPONSE.bin",expected))
  for name,old,new in zip(("request","response","owner","scratch"),before,after):
   r["files"].append(save(a.output,name+".before",old));r["files"].append(save(a.output,name+".after",new))
  need(before[0]==after[0]and before[3]==after[3],"request/scratch unchanged")
  ancestry=list(dict.fromkeys(n for e in seen for n in e["hia_call_stack"]))
  ancestry.append("terror");r["files"].append(put(a.output,"COMPLETE_ERROR_ANCESTRY_BODIES.hepta","".join(texts[n]for n in dict.fromkeys(ancestry)).encode()))
  r["all_parsed_original_bodies"]=[]
  for n,v in sorted(m.parsed.items()):
   need(v==V.parse(texts[n]),"whole original parse regenerated");r["all_parsed_original_bodies"].append(dict(function=n,body=pin(texts[n].encode()),parsed=pin(enc(v))))
  need(r["recorded_error_repaired"]is True and result==64,"new public147 release succeeds on exact actual lawful pre-request Owner")
  r["status"]="PASS_EXACT_LAWFUL_NATIVE_OWNER_RELEASE_WITH_SINGLE_HIA_PATCH"
 except BaseException as e:
  r["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
  if active is not None:r["files"].append(save(a.output,"failure.last-owner",bytes(active)))
 finally:
  final=[]
  for x in r["input_bindings_before"]:
   _,rec=read(Path(x["path"]),(x["content"]["bytes"],x["content"]["sha256"]));need(rec==x,"whole unchanged original input");final.append(rec)
  r["input_bindings_after"]=final;r["CPU_seconds"]=time.process_time()-cpu;r["wall_seconds"]=time.monotonic()-start;signal.alarm(0)
  if r["CPU_seconds"]>90 or r["wall_seconds"]>120:r["status"]="FAIL_ACTUAL_RESOURCE_BOUND"
  rr=put(a.output,"REPORT.json",enc(r));print(json.dumps(dict(status=r["status"],report=rr,CPU_seconds=r["CPU_seconds"],wall_seconds=r["wall_seconds"],first_terror=r.get("terror_events",[None])[0]if r.get("terror_events")else None,failure=r.get("failure")),sort_keys=True),flush=True)
 return int(not r["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())
