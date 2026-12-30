"""Classify all closed actual traces without executing native code."""
import collections,hashlib,json,os,pathlib,resource,signal,stat,struct,sys,time
SCHEMA="r54.c8fd.original3043.closed-wire-diagnostic.request.v1"
NATIVE_ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-preparation-v1/native/matching"
OUTPUT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-closed-wire-diagnostic-v1"
LIMITS=dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,address_space_limit_bytes=268435456)
NATIVE_PIN=dict(bytes=16773120,sha256="a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef")
WORKER_PIN=dict(bytes=29175,sha256="f5cdbcf4ecde73794819f3201b6b8128cfa572976faac07c5553c8350f37bb7f")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite JSON")))
def identity(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns"))
class Whole:
 def __init__(self,row,reads):
  need(type(row)is dict and set(row)=={"path","bytes","sha256"},"closed complete file row")
  p=pathlib.Path(row["path"]);need(p.is_absolute()and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
  need(type(row["bytes"])is int and 0<=row["bytes"]<=134217728,"bounded complete input")
  self.p=p;self.row=row;self.reads=reads;self.f=p.open("rb");s=os.fstat(self.f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size==row["bytes"],"ordinary complete input")
  self.before=identity(s);self.h=hashlib.sha256();self.size=0
 def read(self,n):
  b=self.f.read(n);self.h.update(b);self.size+=len(b);return b
 def line(self):
  b=self.f.readline(65537);need(len(b)<=65536,"bounded complete event");self.h.update(b);self.size+=len(b);return b
 def finish(self):
  need(not self.read(1),"complete EOF");need(self.size==self.row["bytes"]and self.h.hexdigest()==self.row["sha256"],"whole original pin")
  need(self.before==identity(os.fstat(self.f.fileno()))==identity(self.p.stat()),"stable complete input")
  self.f.close();self.reads.append(self.row)
 def abort(self):
  if not self.f.closed:self.f.close()
def small(row,reads):
 need(row["bytes"]<=4194304,"small input bound");s=Whole(row,reads)
 try:b=s.read(row["bytes"]);s.finish();return b
 finally:s.abort()
def raw_check(row,reads):
 s=Whole(row,reads)
 try:
  while s.read(1048576):pass
  s.finish()
 finally:s.abort()
def request_info(body):
 need(len(body)>=32,"whole request header")
 magic=body[:8];result=dict(magic=magic.hex(),commands=[],query=None)
 if magic not in(b"HTORCH03",b"HTINSP01",b"HTSTOR01",b"HTOPT066"):return result
 count,total,version=struct.unpack_from("<3Q",body,8)
 need(total==len(body)and count<=(1048576-32)//64 and 32+64*count<=len(body),"whole command extent")
 rows=[struct.unpack_from("<8Q",body,32+64*i)for i in range(count)]
 result["commands"]=[str(r[0])for r in rows]
 if len(rows)==1 and rows[0][0]==96:result["query"]="query="+str(rows[0][2])+"/action="+str(rows[0][3])
 return result
def response_status(body):
 need(len(body)>=32,"whole response header");magic,version,count,status=struct.unpack_from("<8s3Q",body)
 need(magic==b"HTORSP03"and version==3,"original response profile")
 if status:need(count==0 and len(body)==32,"complete atomic refusal");return status
 at=32
 for _ in range(count):
  need(at+32<=len(body),"whole response record");opcode,error,value,n=struct.unpack_from("<4Q",body,at);at+=32
  need(error==0 and n<=len(body)-at,"whole response payload");at+=n
 need(at==len(body),"no extra response bytes");return 0
def frame(stream,magic,allow_eof=False):
 h=stream.read(16)
 if not h and allow_eof:return None
 need(len(h)==16 and h[:8]==magic,"whole original frame envelope")
 n=struct.unpack_from("<Q",h,8)[0];need(32<=n<=1048576,"original bounded frame")
 b=stream.read(n);need(len(b)==n,"whole frame body");return h+b
def transport(row,reads):
 t=parse(small(row,reads));need(t["binary_before"]==t["binary_after"]==NATIVE_PIN,"same current native")
 need(t["attempted_frames"]==t["completed_frames"]and type(t["completed_frames"])is int and 0<t["completed_frames"]<=1000000,"complete actual frame count")
 need(t["automatic_request_retry"]is False and t["clean_eof"]is True and t["process_stopped"]is True and t["exit_code"]==0 and t["error"]is None and t["cleanup_errors"]==[],"actual clean closed session")
 need(t["stderr"]==t["stdout_after_responses"]==pin(b""),"empty residual streams");return t
def analyse(batch,reads):
 index=batch["index"];need(type(index)is int and 0<=index<24,"original batch index")
 base=NATIVE_ROOT+"/batches/"+str(index).zfill(4);nrow=batch["native_transport"];rrow=batch["replay_transport"]
 need(nrow["path"]==base+"/native/transport.json","exact actual native transport")
 nt=transport(nrow,reads);rt=None
 if rrow is not None:
  need(rrow["path"]==base+"/replay/transport.json","exact actual replay transport");rt=transport(rrow,reads)
  need(nt["completed_frames"]==rt["completed_frames"],"same complete replay population")
 names=("requests.frames.bin","responses.frames.bin","frames.jsonl")
 originals={};mirrors={};opened=[]
 try:
  for name in names:
   originals[name]=Whole(dict(path=base+"/native/"+name,**nt[name]),reads);opened.append(originals[name])
   if rt is not None:
    need(nt[name]==rt[name],"same complete native/replay pins")
    mirrors[name]=Whole(dict(path=base+"/replay/"+name,**rt[name]),reads);opened.append(mirrors[name])
  counts=collections.Counter();opcodes=collections.Counter();queries=collections.Counter();profiles=collections.Counter();statuses=collections.Counter();frames=0
  while True:
   request=frame(originals[names[0]],b"HTOWNR01",True)
   if request is None:break
   response=frame(originals[names[1]],b"HTOWNS01");event_raw=originals[names[2]].line()
   need(event_raw.endswith(b"\n"),"complete event line");event=parse(event_raw);frames+=1
   need(set(event)=={"frame","request","response","status"}and event["frame"]==frames,"whole ordered event")
   need(event["request"]==pin(request)and event["response"]==pin(response),"every complete frame event pin")
   status=response_status(response[16:]);need(status==event["status"],"whole response status")
   if rt is not None:
    for name,b in zip(names,(request,response,event_raw)):need(mirrors[name].read(len(b))==b,"all complete replay wire bytes equal")
   info=request_info(request[16:]);profiles[info["magic"]]+=1;opcodes.update(info["commands"]);statuses[str(status)]+=1
   if info["query"]is not None:queries[info["query"]]+=1
   if info["query"]=="query=7/action=2":counts["graph_liveness_probe_action2"]+=1
   elif info["query"]=="query=7/action=3":counts["graph_holder_probe_action3"]+=1
   elif info["query"]is not None:counts["other_opcode96_inspection"]+=1
   else:counts["other_request"]+=1
  need(frames==nt["completed_frames"],"entire closed trace population")
  for stream in opened:stream.finish()
  need(sum(counts.values())==frames,"complete classification")
  return dict(index=index,closed_native_frames=frames,closed_replay_frames=frames if rt is not None else None,native_transport=nrow,replay_transport=rrow,all_available_complete_wire_bytes_verified=True,paired_wire_bytes_equal=True if rt is not None else None,classification=dict(sorted(counts.items())),opcode_counts=dict(sorted(opcodes.items())),inspection_queries=dict(sorted(queries.items())),request_profiles=dict(sorted(profiles.items())),response_statuses=dict(sorted(statuses.items())),per_frame_timing_recorded=False,numerical_qualification=None)
 finally:
  for stream in opened:stream.abort()
def publish(output,name,b):
 p=output/name;temp=output/(name+".pending")
 with temp.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(temp.read_bytes()==b,"whole new output readback");os.link(temp,p);os.unlink(temp)
 fd=os.open(output,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 need(p.read_bytes()==b and p.stat().st_nlink==1,"complete atomic output");return dict(path=str(p),**pin(b))
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 started=time.monotonic();cpu=time.process_time();raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded whole request");q=parse(raw)
 need(set(q)=={"schema","ready","output","resource","source","job_id","native","worker","native_request","operator_receipt","unit_after","batches"}and q["schema"]==SCHEMA,"closed request")
 need(q["ready"]is True and q["resource"]==LIMITS and q["output"]==OUTPUT and q["job_id"]=="1a2c54ccad1-49c7-1d421","bound actual diagnostic only")
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated reader")
 source=sys.orig_argv[-1].encode();need(pin(source)==q["source"]and sys.orig_argv[-2]=="-c","whole exact source")
 out=pathlib.Path(OUTPUT);need(not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"fresh output no replacement")
 reads=[];need(pin(small(q["worker"],reads))==WORKER_PIN,"unchanged original worker")
 request=parse(small(q["native_request"],reads))
 need(request["client_kind"]=="matching"and request["worker"]==q["worker"]and request["native"]==q["native"]and request["output"]==NATIVE_ROOT,"complete actual request")
 need({k:q["native"][k]for k in("bytes","sha256")}==NATIVE_PIN,"current native");raw_check(q["native"],reads)
 receipt=parse(small(q["operator_receipt"],reads));unit=parse(small(q["unit_after"],reads))
 need(receipt["timeout_seconds"]==1200 and receipt["memory_max_bytes"]==4294967296 and receipt["exit_code"]==1 and receipt["output_complete"]is True and receipt["unit_after"]==q["unit_after"],"preserved actual timeout")
 props=dict(line.split("=",1)for line in unit["stdout"].splitlines()if "="in line)
 need(props["MainPID"]=="0"and props["Result"]=="timeout"and props["ExecMainCode"]=="2"and props["ExecMainStatus"]=="15","actual stopped timeout")
 need(type(q["batches"])is list and q["batches"]and [r["index"]for r in q["batches"]]==list(range(len(q["batches"])))and len(q["batches"])<=24,"complete contiguous recorded batch list")
 for b in q["batches"]:need(set(b)=={"index","native_transport","replay_transport"},"closed batch row")
 results=[analyse(b,reads)for b in q["batches"]];unique_inputs={}
 for row in reads:
  need(row["path"]not in unique_inputs or unique_inputs[row["path"]]==row,"one exact input identity");unique_inputs[row["path"]]=row
 for row in unique_inputs.values():raw_check(row,reads)
 counts=collections.Counter()
 for r in results:counts.update(r["classification"])
 report=dict(schema="r54.c8fd.original3043.closed-wire-diagnostic.report.v1",status="PASS_WHOLE_CLOSED_TRACE_CLASSIFICATION_ONLY",request=pin(raw),source=q["source"],original_job_id=q["job_id"],original_request=q["native_request"],original_worker=q["worker"],native=q["native"],preserved_timeout_receipt=q["operator_receipt"],batches=results,classification=dict(sorted(counts.items())),complete_input_rows=list(unique_inputs.values()),ordered_reads=reads,every_input_whole_reread=True,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,diagnostic_resource=LIMITS,original3043_population=3043,original_batches=24,original_native_children=48,original_native_seconds=1200,original_memory_bytes=4294967296,original_worker_executed=False,native_processes_started=0,compiler_executed=False,Torch_executed=False,original_artifacts_modified=False,per_frame_timing_recorded=False,full3043_numerical_qualification=None)
 report_raw=enc(report);out.mkdir(parents=False,exist_ok=False);rp=publish(out,"REPORT.json",report_raw);hp=publish(out,"HANDOFF.json",enc(dict(status=report["status"],report=rp,native_processes_started=0,full3043_numerical_qualification=None)));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=rp,handoff=hp,classification=report["classification"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
