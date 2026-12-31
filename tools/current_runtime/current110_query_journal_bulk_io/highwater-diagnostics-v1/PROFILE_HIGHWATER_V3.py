"""Measure actual HIA requests at fixed descriptor watermarks under original limits.

Only setup and constructor bytes come from the original failure archive. Repeated
constructor/drop requests are an explicit independent diagnostic workload, never
the original3043 population or a claim about its timing.
"""
import argparse,collections,hashlib,importlib.util,json,lzma,os,resource,signal,struct,sys,time,traceback,zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent
ZIP=Path('/tmp/heptatorch-owner-bulk-formal-52915476365/complete.zip')
ZIP_PIN={'bytes':291150750,'sha256':'fcb02d96196f2d2b2b6e05df452186e6b90b09be50c6b9f0aa797d3e9e5e7537'}
NATIVES={
 'v10':('/workspace/heptatorch-root-owner-journal-bulk-io-recovered-v1/restored/native-build/heptatorch',16773120,'7c60440b5b1fb8fba57a57e2da13eba49ed725a7c178dc9f0a7b0693213246fc'),
 'souget':('/tmp/heptatorch-souget-fixed8-native-build-v1/heptatorch',16773120,'468042756c234a541476062fc3240a458b546f17b412099fd20e9cf200b3d7d2')}
TARGETS=(128,1024,2048,3886)
REPEATS=32
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def filepin(p):
 with p.open('rb')as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 return dict(bytes=p.stat().st_size,sha256=h)
def load(name,path,expected):
 b=path.read_bytes();need(pin(b)==expected,'whole original profiler dependency')
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(b,str(path),'exec'),m.__dict__);return m
def cpu(pid):
 raw=Path('/proc/'+str(pid)+'/stat').read_bytes();fields=raw[raw.rindex(b')')+2:].split()
 return dict(user_ticks=int(fields[11]),system_ticks=int(fields[12]),start_ticks=int(fields[19]))
def alarm(a,b):raise TimeoutError('unchanged diagnostic90-second wall alarm')
def main():
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--target',choices=tuple(NATIVES),required=True);q=a.parse_args()
 out=Path('/tmp/heptatorch-numeric-highwater-'+q.target+'-v3');need(not out.exists(),'fresh highwater diagnostic');out.mkdir()
 need(filepin(ZIP)==ZIP_PIN,'entire original v10 archive')
 path,size,sha=NATIVES[q.target];native_path=Path(path);need(filepin(native_path)==dict(bytes=size,sha256=sha),'exact actual diagnostic native')
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19)
 signal.signal(signal.SIGALRM,alarm);signal.alarm(90);start=time.monotonic();usage0=resource.getrusage(resource.RUSAGE_CHILDREN)
 report=dict(schema='heptatorch.numeric.highwater-diagnostic.v1',target=q.target,native=dict(path=path,bytes=size,sha256=sha),
             original_archive=ZIP_PIN,watermarks=list(TARGETS),repeats=REPEATS,
             resources=dict(cpu_seconds=60,wall_alarm_seconds=90,address_space_bytes=4<<30,nice=os.getpriority(os.PRIO_PROCESS,0),native_session_timeout=10,maximum_native_children=1),
             child_clock_ticks_per_second=os.sysconf('SC_CLK_TCK'),original3043_run=False,original3043_qualification=None,fresh65_qualification=None,full_pytorch_rewrite_complete=False)
 native=None;events=[];owners=[];groups=[];children=[];error=None
 try:
  deps=Path('/workspace/heptatorch-getw-fixed8-v1/profile-inputs')
  L=load('highwater_original_native',deps/'_native.py',dict(bytes=18709,sha256='4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026'))
  O=load('highwater_original_owner',deps/'owner_observer.py',dict(bytes=14175,sha256='663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'))
  def audit(event,args):
   if event=='subprocess.Popen':
    exe,argv,cwd,env=args;need(len(children)==0 and exe==path and argv==[path]and cwd is None and env=={'PATH':''},'one exact own diagnostic child');children.append(dict(executable=exe,argv=argv,cwd=cwd,env=env))
  sys.addaudithook(audit)
  native=L.NativeSession(native_path,timeout=10,expected_sha256=sha,trace_directory=out/'native');owner=O.proxy(native)
  report['actual_child_cpu_limit']=list(resource.prlimit(native.pid,resource.RLIMIT_CPU));report['actual_child_memory_limit']=list(resource.prlimit(native.pid,resource.RLIMIT_AS));report['actual_child_proc_limits']=Path('/proc/'+str(native.pid)+'/limits').read_text()
  need(report['actual_child_cpu_limit']==[60,60]and report['actual_child_memory_limit']==[4<<30,4<<30],'actual direct-child original resource settings')
  def exchange(body,key,phase,watermark):
   c0=cpu(native.pid);need(c0['user_ticks']+c0['system_ticks']<59*os.sysconf('SC_CLK_TCK'),'independent observed-child CPU guard before next request');before=time.perf_counter_ns();result=native.exchange(body);elapsed=time.perf_counter_ns()-before;c1=cpu(native.pid)
   need(c0['start_ticks']==c1['start_ticks'],'same observed child incarnation')
   events.append(dict(frame=native._completed,key=key,phase=phase,descriptor_target=watermark,wall_nanoseconds=elapsed,cpu_before=c0,cpu_after=c1,
                      user_ticks=c1['user_ticks']-c0['user_ticks'],system_ticks=c1['system_ticks']-c0['system_ticks'],request=pin(body),
                      results=[dict(opcode=r.opcode,value=r.value,payload=pin(r.payload))for r in result]))
   return result
  def capture(label,target):
   observed=owner.owner();raw=observed['bytes'];m=O.Memory(raw);h=pin(raw);p=out/(label+'.owner.xz');packed=lzma.compress(raw,preset=1)
   with p.open('xb')as f:f.write(packed)
   d=lzma.LZMADecompressor();back=d.decompress(p.read_bytes());need(d.eof and not d.unused_data and back==raw,'entire own-child Owner image')
   row=dict(label=label,frame=native._completed,next_node=m.q(8),live_counts=m.live_counts(),descriptor_target=target,whole_owner=h,
            compressed=dict(path=str(p),**pin(packed)),pointer=observed['pointer'],length=observed['length'],live=observed['live']);owners.append(row);return raw,m
  with zipfile.ZipFile(ZIP)as z:
   with z.open('original3043-matching/result/actual/batches/0000/native/requests.frames.bin')as f:
    setup=[]
    for _ in range(48):
     h=f.read(16);need(h[:8]==b'HTOWNR01','original first-three envelope');n=struct.unpack_from('<Q',h,8)[0];b=f.read(n);need(len(b)==n,'complete first-three body');setup.append(b)
  for i,body in enumerate(setup):
   rows=exchange(body,'setup'+str(i),'setup',None)
   if i==2:root=rows[0].value
  need(root==4311744513,'exact original initial root handle');initial,m=capture('initial',None)
  live=O.live_rows(m,1);initial_handles=sorted(live)
  selected={}
  for body in setup:
   if len(body)==96 and struct.unpack_from('<Q',body,8)[0]==1:
    words=struct.unpack_from('<8Q',body,32)
    if words[0]==96 and words[1]in live:selected[(words[2],words[3])]=words
  need(all(key in selected for key in ((7,2),(7,3),(6,0))),'all measured actions have an original successful live handle')
  with zipfile.ZipFile(ZIP)as z:
   with z.open('original3043-matching/result/actual/batches/0000/native/frames.jsonl')as f:original_events=b''.join(f.readline()for _ in range(48))
  need((out/'native/frames.jsonl').read_bytes()==original_events,'all48 original setup request response and event bytes')
  report['original_setup_event_bytes']=pin(original_events)
  report['original_successful_live_action_commands']={str(k):list(v)for k,v in selected.items()}
  root_row=m.row(1,root);root_node=O.indexed_node(m,root_row[6]);root_index=root_row[6];root_storage,root_version=root_node[27],root_node[28]
  created=m.q(8)-1
  def warm_body(count):
   # Original opcode97 geometry/data, with every absolute payload offset rebuilt
   # for the original encoder's ordinary atomic multi-command format.
   template=setup[2][96:];words=list(struct.unpack('<8Q',template[:64]));dtype=struct.unpack_from('<Q',setup[2],40)[0]
   end=32+64*(2*count);cursor=end;commands=[];expected=[]
   for i in range(count):
    cursor=(cursor+7)//8*8;config=list(words);config[6]=cursor+64
    payload=struct.pack('<8Q',*config)+template[64:]
    commands.extend([(97,dtype,L.Payload(payload)),(41,L.reference(2*i+1))]);expected.append((cursor,payload));cursor+=len(payload)
   body=L.encode_packet(commands)
   need(struct.unpack_from('<Q',body,8)[0]==2*count and len(body)<=1<<20,'original whole atomic command population and size')
   for i,(at,payload)in enumerate(expected):need(struct.unpack_from('<Q',body,32+128*i+16)[0]==at and body[at:at+len(payload)]==payload,'every exact relocated constructor payload')
   return body
  report['warm_method']='original constructor/drop commands in atomic batches of at most32 pairs; action measurements remain individual original frames'
  report['warm_batch_owner_inverse_checks']=[]
  for target in TARGETS:
   while created<target:
    count=min(32,target-created);r=exchange(warm_body(count),'97/41-atomic-pairs-'+str(count),'warm',target)
    need(len(r)==2*count and [x.opcode for x in r]==[97,41]*count,'every actual constructor and release response');created+=count
   before,m=capture('watermark-'+str(target)+'-before',target);need(m.q(8)==target+1,'exact actual descriptor watermark')
   previous=Path('/tmp/heptatorch-numeric-highwater-v10-v2')/('watermark-'+str(target)+'-before.owner.xz')
   if previous.exists():
    d=lzma.LZMADecompressor();prior=d.decompress(previous.read_bytes());need(d.eof and not d.unused_data and prior==before,'all original unbatched and current batched warm Owner bytes agree')
    report['warm_batch_owner_inverse_checks'].append(dict(descriptors=target,whole_owner=pin(before),complete_unbatched_owner_equal=True))
   for key,command in [('96-query7-action2',selected[(7,2)]),('96-query7-action3',selected[(7,3)]),('96-query6',selected[(6,0)]),('13-metadata',(13,root)),('98-read',(98,root,0,1))]:
    first=len(events);cpu_before=cpu(native.pid);t=time.perf_counter_ns();body=L.encode_packet([command]);expected=None
    for _ in range(REPEATS):
     result=exchange(body,key,'query',target)
     shape=[(r.opcode,r.value,r.payload)for r in result]
     if expected is None:expected=shape
     else:need(shape==expected,'every repeated whole response remains equal')
    wall=time.perf_counter_ns()-t;cpu_after=cpu(native.pid);after,_=capture('watermark-'+str(target)+'-'+key,target);timings=[x['wall_nanoseconds']for x in events[first:]]
    groups.append(dict(key=key,descriptor_count=target,repeats=REPEATS,first_frame=events[first]['frame'],last_frame=events[-1]['frame'],group_wall_nanoseconds=wall,
                       individual_nanoseconds=timings,sum_frame_nanoseconds=sum(timings),median_frame_nanoseconds=sorted(timings)[len(timings)//2],
                       child_user_ticks=cpu_after['user_ticks']-cpu_before['user_ticks'],child_system_ticks=cpu_after['system_ticks']-cpu_before['system_ticks'],
                       whole_owner_before=pin(before),whole_owner_after=pin(after),whole_owner_before_after_equal=before==after))
    before=after
  for handle in reversed(initial_handles):exchange(L.encode_packet([(41,handle)]),'41-release-initial','close',TARGETS[-1])
  final,m=capture('all-public-handles-released',TARGETS[-1]);need(O.descriptor_only_contract(final,root_index,root_storage,root_version),'actual final pages-only Owner state')
  native.close();terminal=json.loads((out/'native/transport.json').read_bytes())
  need(terminal['exit_code']==0 and terminal['clean_eof']and terminal['stderr']['bytes']==0 and terminal['stdout_after_responses']['bytes']==0 and not terminal['cleanup_errors'],'complete clean original native terminal')
  need(cpu_after['user_ticks']+cpu_after['system_ticks']<=60*os.sysconf('SC_CLK_TCK'),'actual observed-child CPU within original limit')
  report['status']='PASS_FIXED_WATERMARK_DIAGNOSTIC_ONLY';report['terminal']=terminal
 except BaseException as e:
  error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());report['status']='FAIL_FIXED_WATERMARK_DIAGNOSTIC'
 finally:
  signal.alarm(0)
  if native is not None:
   try:native.close()
   except BaseException as e:report['cleanup_error']=dict(type=type(e).__name__,message=str(e))
  usage1=resource.getrusage(resource.RUSAGE_CHILDREN);report.update(error=error,groups=groups,owners=owners,children=children,elapsed_seconds=time.monotonic()-start,
      actual_frame_events=len(events),child_user_seconds=usage1.ru_utime-usage0.ru_utime,child_system_seconds=usage1.ru_stime-usage0.ru_stime,
      timing_granularity_note='Per-frame wall samples retain scheduling variation; child CPU uses native process clock ticks and group totals, not a full-suite extrapolation.')
  raw=b''.join((json.dumps(e,sort_keys=True,allow_nan=False)+'\n').encode()for e in events)
  with (out/'COMPLETE_TIMING_EVENTS.jsonl').open('xb')as f:f.write(raw)
  report['complete_timing_events']=pin(raw)
  with (out/'REPORT.json').open('xb')as f:f.write(enc(report))
  need(filepin(native_path)==dict(bytes=size,sha256=sha),'native unchanged after actual profiling')
  print(json.dumps(dict(status=report['status'],target=q.target,groups=len(groups),frames=len(events),elapsed=report['elapsed_seconds'],child_cpu=report['child_user_seconds']+report['child_system_seconds'],report=pin(enc(report))),sort_keys=True))
  if error:raise SystemExit(1)
if __name__=='__main__':main()
