#!/usr/bin/env python3
"""Complete lawful MultiStepLR/SGD24 comparison: every arithmetic operation executes in HIA."""
import argparse,copy,hashlib,importlib.util,json,math,os,resource,signal,struct,sys,time,traceback,warnings
from pathlib import Path
from collections import Counter
PLAN=(36699, 'dfadecee743af193c918d241ba66378c0a100d90085fd4dfa7dd335f7c824c41')
REFERENCE=(3282263, '828f7b560db273952f43a8722adc7c400764a0a037ed32454539d8507218c787')
IMAGE=(16359424, 'f7c09dba7f30bfdb654ab9da2accd2fe8513bb1861d6a03f0e34d50337cf25e4')
RUNTIME=(16212284, 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2')
HELPER=(43508,'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13')
OPTIM=(78633, '5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8')
SCHEDULER=(17091, '947c9e0ed84abaadeef3e67768c86f3d4b49c1e7a8891ebd8e369bb96ff6af68')
LIMITS=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new output')
 need(p.read_bytes()==b,'whole output readback')
def differences(a,b,path='$'):
 if type(a)is not type(b):return[dict(path=path,actual=a,expected=b)]
 if isinstance(a,dict):
  if a.keys()!=b.keys():return[dict(path=path,actual_keys=sorted(a),expected_keys=sorted(b))]
  return[d for k in a for d in differences(a[k],b[k],path+'.'+str(k))]
 if isinstance(a,list):
  if len(a)!=len(b):return[dict(path=path,actual_length=len(a),expected_length=len(b))]
  return[d for i,(x,y)in enumerate(zip(a,b))for d in differences(x,y,path+'['+str(i)+']')]
 return[]if a==b else[dict(path=path,actual=a,expected=b)]
def scalar(v):
 if v['type']=='bool':return v['value']
 if v['type']=='int':return int(v['value'])
 need(v['type']=='float','fixed scalar tag');return struct.unpack('<d',bytes.fromhex(v['bits']))[0]

def make_milestones(spec):
    if spec['kind']=='mapping':
        return {scalar(k):scalar(v)for k,v in spec['items']}
    values=[scalar(v)for v in spec['items']]
    if spec['kind']=='list':return values
    if spec['kind']=='tuple':return tuple(values)
    if spec['kind']=='generator':return (v for v in values)
    raise ValueError('unrecognized fixed milestone container')

def audit_linear_frame(q,count,w,value,payload,frame):
 need(count==1 and q[:8]==b'HTORCH03'and w[1]==3 and w[2]in(0,1)and w[6]in(0,1),'one native typed LinearLR command')
 off=w[7];need(off>=96 and off%8==0 and off+48<=len(q),'whole LinearLR typed factor header')
 groups,sk,sw,ek,ew,tk=struct.unpack_from('<6Q',q,off)
 need(sk in(0,1,2)and ek in(0,1,2)and tk in(0,1,2)and off+48+32*groups==len(q),'all LinearLR scalar records consumed')
 need((sk!=2 or sw<2)and(ek!=2 or ew<2)and(tk!=2 or w[5]<2),'legal boolean scalar words')
 need((sk==0 or sw==1)and(ek==0 or ew<2),'bounded legal integer start/end factors')
 for k in range(groups):
  ck,cw,bk,bw=struct.unpack_from('<4Q',q,off+48+32*k)
  need(ck in(0,1,2)and bk in(0,1,2)and(ck!=2 or cw<2)and(bk!=2 or bw<2),'every complete typed LinearLR group')
 need(value==3 and len(payload)>=32,'new version3 native HIA result')
 epoch,counter,semantic,nout=struct.unpack_from('<4Q',payload)
 need(epoch==w[3]and counter==w[4],'numerical query retains native supplied epoch and step counter')
 need(semantic in range(9)and len(payload)==32+16*nout and(semantic==0 and nout==groups or semantic!=0 and nout==0),'whole atomic LinearLR result or complete semantic error')
 for k in range(nout):
  tag,word=struct.unpack_from('<2Q',payload,32+16*k)
  need(tag in(0,1,2)and(tag!=2 or word<2),'complete native LinearLR result types')
 return dict(frame=frame,version=3,mode=w[2],epoch_in=w[3],counter_in=w[4],total_iters_word=w[5],total_iters_kind=tk,is_initial=w[6],start_kind=sk,start_word=sw,end_kind=ek,end_word=ew,groups=groups,epoch_out=epoch,counter_out=counter,semantic_error=semantic,request_payload=pin(q[off:]),reply_payload=pin(payload))

def audit_trace(P,path,row):
 base=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');schedules=[];updates=[];audits=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'whole original request header')
  count=struct.unpack_from('<Q',q,8)[0];magic,version,n,status=struct.unpack_from('<8s3Q',r)
  need(magic==b'HTORSP03'and version==3 and status==0 and n==count,'every lawful dense F64 request successful');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);need(at+32<=len(r),'complete response record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;need(op==w[0]and error==0 and at+size<=len(r),'exact command/reply');payload=r[at:at+size];at+=size
   if op==61131 and w[1]==3:
    schedules.append(audit_linear_frame(q,count,w,value,payload,i+1))
   elif op==61131:
    need(count==1 and q[:8]==b'HTORCH03'and w[1]==2 and w[2]in range(5),'native typed StepLR command')
    off=w[7];need(off>=96 and off%8==0 and off+16<=len(q),'complete typed group payload');groups,gkind=struct.unpack_from('<2Q',q,off)
    need(gkind in(0,1,2)and off+16+32*groups==len(q),'all exact scalar groups consumed')
    for k in range(groups):
     ck,cw,bk,bw=struct.unpack_from('<4Q',q,off+16+32*k);need(ck in(0,1,2)and bk in(0,1,2)and(ck!=2 or cw<2)and(bk!=2 or bw<2),'all legal typed scalar records')
    need(value==2 and len(payload)>=32,'typed HIA result');epoch,counter,semantic,nout=struct.unpack_from('<4Q',payload)
    need(semantic in range(7)and len(payload)==32+16*nout and(semantic==0 and nout==groups or semantic!=0 and nout==0),'complete atomic native scalar result')
    for k in range(nout):
     tag,word=struct.unpack_from('<2Q',payload,32+16*k);need(tag in(0,1,2)and(tag!=2 or word<2),'complete HIA result types')
    schedules.append(dict(frame=i+1,mode=w[2],epoch_in=w[3],counter_in=w[4],period=w[5],gamma=w[6],groups=groups,epoch_out=epoch,counter_out=counter,semantic_error=semantic,request_payload=pin(q[off:]),reply_payload=pin(payload)))
   elif op==61130:
    if w[1]==1:need(w[4:]==(0,)*4 and value==1 and payload==b'','original plain F64 update');updates.append(dict(frame=i+1,command=j+1,parameter=w[2],mode=1,lr=w[3]))
    else:
     need(w[1]==4 and count==1 and w[5:]==(0,)*3 and w[4]>=96 and w[4]%8==0 and w[4]+48==len(q),'whole current F64 mode4 update')
     config=struct.unpack_from('<6Q',q,w[4]);need(payload==struct.pack('<2Q',4,0)and value==0 and w[3]==0,'successful no-momentum current update');updates.append(dict(frame=i+1,command=j+1,parameter=w[2],mode=4,lr=config[0],configuration=list(config)))
   elif op==53:need(value==1 and not payload,'complete native Owner audit');audits.append(i+1)
  need(at==len(r),'complete response EOF')
 matched=[]
 for action in row['optimizer_actions']:
  actual=[u for u in updates if action['before']<u['frame']<=action['after']];need(len(actual)==len(action['expected']),'every legal parameter occurrence updated once')
  for x,y in zip(actual,action['expected']):need(x['parameter']==y['parameter']and x['mode']==y['mode']and x['lr']==y['lr'],'native consumes exact current signed LR word');matched.append((x['frame'],x['command']))
 need(len(matched)==len(updates)and len(set(matched))==len(updates),'all numerical commands joined')
 need(audits==[x['frame']for x in row['public53']],'all legal Owner endpoints joined')
 transport=json.loads((path/'transport.json').read_bytes());need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed executable/no retry')
 for name in('requests.frames.bin','responses.frames.bin','frames.jsonl'):need(transport[name]=={k:pin((path/name).read_bytes())[k]for k in('bytes','sha256')},'exact complete stream')
 need((path/'stderr.bin').read_bytes()==(path/'stdout-after-responses.bin').read_bytes()==b'','empty trailing streams')
 base.update(scheduler_commands=schedules,SGD_updates=updates,public53_frames=audits);return base

def run_case(P,h,a,plan,spec,expected,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],stage_checks=[],public53=[],optimizer_actions=[],session_construction_entered=False,session_constructor_returned=False,native_process_started=None)
 report['cases'].append(row);trace=a.output/('case-%02d'%spec['case']);starting=P.children();session=None;finish=False;err=None;retained=[]
 try:
  P.guard(deadline);row['session_construction_entered']=True;session=h.TensorSession(a.image,expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['session_constructor_returned']=True;row['native_process_started']=True;report['native_executed']=True
  identity=P.process_identity(session.native.pid);need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned unique native child');row['native_process']=identity
  with(a.output/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
  def tensor(values,requires=False):
   P.guard(deadline);t=session.from_bytes(b''.join(struct.pack('<d',v)for v in values),(len(values),),dtype=h.float64,requires_grad=requires);retained.append(t);return t
  def encode(x):
   if isinstance(x,h.Tensor):
    P.guard(deadline);m=x.metadata();raw=x.to_bytes();need(m.dtype is h.float64 and m.shape==(2,)and m.strides==(1,)and m.numel==2 and m.storage_bytes==16 and m.storage_offset_bytes==0 and len(raw)==16,'complete lawful dense F64 storage fixture')
    return dict(type='Tensor',dtype='float64',shape=list(m.shape),stride=list(m.strides),version=m.version,requires_grad=m.requires_grad,is_leaf=m.is_leaf,storage_offset=0,storage_hex=raw.hex(),logical_hex=raw.hex())
   if type(x)is float:return dict(type='float',bits=struct.pack('<d',x).hex())
   if type(x)is int:return dict(type='int',value=str(x))
   if type(x)is bool:return dict(type='bool',value=x)
   if x is None:return dict(type='None')
   if isinstance(x,str):return dict(type='str',value=x)
   if isinstance(x,(list,tuple)):return dict(type=type(x).__name__,items=[encode(v)for v in x])
   if isinstance(x,Counter):return dict(type='Counter',items=[[encode(k),encode(v)]for k,v in x.items()])
   if isinstance(x,dict):return dict(type='dict',items=[[encode(k),encode(v)]for k,v in x.items()])
   raise TypeError('unrecorded value '+type(x).__name__)
  def error(e):return dict(type=type(e).__name__,message=str(e),args=encode(e.args))
  params=[];groups=[];scheduler=None;second=None;saved=None
  for i,lr in enumerate(spec['lrs']):
   p=tensor(plan['initial_parameter'],True);p.grad=tensor(plan['gradient']);params.append(p);g=dict(params=[p],lr=scalar(lr))
   if spec['initial_lrs']is not None:g['initial_lr']=scalar(spec['initial_lrs'][i])
   groups.append(g)
  need(spec['optimizer']=='SGD','fixed six use SGD');opt=h.optim.SGD(groups,foreach=False)
  def snapshot(label,exc=None,warns=(),result=None):
   grads=[p.grad for p in params];retained.extend(x for x in grads if x is not None)
   value=dict(label=label,parameters=[encode(p)for p in params],gradients=[encode(g)for g in grads],group_options=[encode({k:v for k,v in g.items()if k!='params'})for g in opt.param_groups],optimizer_state_dict=encode(opt.state_dict()),scheduler_state=None if scheduler is None else encode(scheduler.state_dict()),second_scheduler_state=None if second is None else encode(second.state_dict()),last_lr=None if scheduler is None else encode(scheduler.get_last_lr()),warnings=[dict(category=w.category.__name__,message=str(w.message))for w in warns],exception=exc,result=encode(result),step_wrapped=hasattr(opt.step,'_wrapped_by_lr_sched'),optimizer_called=getattr(opt,'_opt_called',False))
   row['stages'].append(value);index=len(row['stages'])-1;need(index<len(expected['stages']),'no extra original stage');diff=differences(value,expected['stages'][index]);row['stage_checks'].append(dict(label=label,differences=diff,frame=session.native._completed));need(not diff,'fixed Torch complete stage mismatch '+str(diff[:5]));P.owner_audit(session,row,label,deadline)
  def optimizer_step():
   P.guard(deadline);stateful=any(g['lr']<0 or not math.isfinite(g['lr'])for g in opt.param_groups);items=[]
   for g in opt.param_groups:
    need(not g['momentum']and not g['weight_decay']and not g['maximize'],'fixed no-momentum reference domain')
    for p in g['params']:items.append(dict(parameter=session._handle(p),mode=4 if stateful else 1,lr=struct.unpack('<Q',struct.pack('<d',g['lr']))[0]))
   event=dict(before=session.native._completed,expected=items);row['optimizer_actions'].append(event)
   try:return opt.step()
   finally:event['after']=session.native._completed
  with warnings.catch_warnings(record=True)as ws:
   warnings.simplefilter('always')
   try:scheduler=h.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(spec['milestones']),gamma=scalar(spec['gamma']),last_epoch=spec['last_epoch']);exc=None
   except P.CohortDeadline:raise
   except BaseException as e:exc=error(e)
  snapshot('initial',exc,ws)
  if scheduler is not None:
   for index,op in enumerate(spec['actions']):
    P.guard(deadline);result=None;exc=None
    with warnings.catch_warnings(record=True)as ws:
     warnings.simplefilter('error'if op.get('warnings_error')else'always')
     try:
      name=op['action']
      if name=='negative_default_constructor':result=h.optim.SGD([params[0]],lr=-.125,foreach=False)
      elif name=='clear_groups':opt.param_groups.clear()
      elif name=='optimizer_then_scheduler':optimizer_step();result=scheduler.step()
      elif name=='optimizer':result=optimizer_step()
      elif name=='scheduler':result=scheduler.step(op['epoch'])if'epoch'in op else scheduler.step()
      elif name=='set_lr':opt.param_groups[op['group']]['lr']=scalar(op['value'])
      elif name=='get_lr':result=scheduler.get_lr()
      elif name=='save':saved=copy.deepcopy(dict(optimizer=opt.state_dict(),scheduler=scheduler.state_dict()))
      elif name=='load':opt.load_state_dict(saved['optimizer']);scheduler.load_state_dict(saved['scheduler'])
      elif name=='update_milestones':scheduler.milestones.update(make_milestones(op['milestones']))
      elif name=='set_count':scheduler.milestones[scalar(op['key'])]=scalar(op['value'])
      elif name=='milestones_alias':result=dict(type=type(scheduler.milestones).__name__,state_counter_alias=scheduler.state_dict()['milestones']is scheduler.milestones,has_step_size='step_size'in scheduler.state_dict())
      elif name=='replace_step':
       previous=opt.step
       def replacement(*args,**kwargs):return previous(*args,**kwargs)
       opt.step=replacement
      elif name=='second_scheduler':second=h.optim.lr_scheduler.MultiStepLR(opt,milestones=make_milestones(op['milestones']),gamma=scalar(op['gamma']))
      elif name=='optimizer_then_both':optimizer_step();scheduler.step();result=second.step()
      elif name=='add_group':
       p=tensor(plan['initial_parameter'],True);p.grad=tensor(plan['gradient']);params.append(p);opt.add_param_group(dict(params=[p],lr=scalar(op['lr'])))
      else:raise AssertionError('unrecognized fixed action')
     except P.CohortDeadline:raise
     except BaseException as e:exc=error(e)
    snapshot('%02d:%s'%(index,op['action']),exc,ws,result)
  need(len(row['stages'])==len(expected['stages']),'all original stages');P.guard(deadline);session.close();row['wire']=audit_trace(P,trace,row);row['terminal']=P.ensure_session_gone(session,starting);P.guard(deadline);finish=True;row['status']='PASS_ACTUAL_NATIVE_MULTISTEP_AND_SGD_FIXED_CASE'
 except BaseException as e:err=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if not finish:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(err)if err else RuntimeError,err,None)
    except BaseException as e:row['cleanup_failure']=dict(type=type(e).__name__,message=str(e))
   row['remaining_direct_children']=P.children()
   if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
  row['finish_ok']=finish
  if trace.exists():row['complete_saved_files']={p.name:pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  put(a.output/('case-%02d.RESULT.json'%spec['case']),enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),frames=row.get('wire',{}).get('frames'),failure=row.get('failure'))),flush=True)
 if isinstance(err,P.CohortDeadline):raise err
 need(not row.get('remaining_direct_children'),'no native child leak')

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in('client','client-manifest','image','binding','plan','reference','machine-report','output'):ap.add_argument('--'+k,type=Path,required=True)
 ap.add_argument('--client-manifest-sha256',required=True);ap.add_argument('--binding-sha256',required=True);ap.add_argument('--machine-sha256',required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
 hp=Path(__file__).with_name('PROC_EXIT_NATIVE_HELPERS.v2.py');hb=hp.read_bytes();need((len(hb),pin(hb)['sha256'])==HELPER,'complete fixed process/stream helpers');sp=importlib.util.spec_from_file_location('steplr_original_native_helpers',hp);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 start,cpu=time.monotonic(),time.process_time();deadline=start+120;initial_cpu=resource.getrusage(resource.RUSAGE_CHILDREN)
 def expired(*unused):raise P.CohortDeadline('original complete native24 120-second wall bound')
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,120)
 report=dict(schema='heptatorch.multistep-lr.actual-native-twenty-four.v1',status='FAIL',native_executed=False,Torch_executed=False,source_VM_executed=False,ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,aggregate_cgroup_qualification=False,whole_Owner_qualification=False,cases=[],limits=LIMITS);initial=[]
 try:
  initial=[P.binding(Path(__file__).resolve()),P.binding(hp,HELPER),P.binding(a.plan,PLAN),P.binding(a.reference,REFERENCE),P.binding(a.binding),P.binding(a.client_manifest),P.binding(a.machine_report),P.binding(a.image,IMAGE)]
  need(pin(a.binding.read_bytes())['sha256']==a.binding_sha256 and pin(a.client_manifest.read_bytes())['sha256']==a.client_manifest_sha256 and pin(a.machine_report.read_bytes())['sha256']==a.machine_sha256,'whole explicit bindings')
  br=json.loads(a.binding.read_bytes());need(br['schema']=='heptatorch.integratede5b9115d.native65-image-binding.v1'and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','complete fixed source/build identity')
  need(P.strict_equal(br['original14_limits'],P.ORIGINAL14)and br['source_units']==64 and br['completed_native_processes']==65 and br['objects_reused']is False and br['native_application_execution_inherited']is False,'original complete build/caps')
  need((br['runtime']['content']['bytes'],br['runtime']['content']['sha256'])==RUNTIME and br['image']['path']==str(a.image)and(br['image']['content']['bytes'],br['image']['content']['sha256'])==IMAGE,'exact new signed-rate source/image')
  for x in br['checked_inputs']:
   got=P.binding(Path(x['path']),(x['content']['bytes'],x['content']['sha256']));need(got['content']==x['content']and list(got['physical'])==x['physical'],'same complete newly bound source/native bytes');initial.append(got)
  machine=json.loads(a.machine_report.read_bytes());need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['native']['sha256']==IMAGE[1]and machine['imported_call_occurrences']==27456 and machine['all64_machine_frames_decoded']is True,'independent complete same-image machine result')
  manifest=json.loads(a.client_manifest.read_bytes());need(len(manifest)==16 and set(manifest)=={p.relative_to(a.client/'heptatorch').as_posix()for p in(a.client/'heptatorch').rglob('*.py')},'exact genuine optim package16')
  for name,want in manifest.items():got=P.binding(a.client/'heptatorch'/name,(want['bytes'],want['sha256']));need(got['content']==want,'whole three-hash client');initial.append(got)
  need((manifest['optim/__init__.py']['bytes'],manifest['optim/__init__.py']['sha256'])==OPTIM and(manifest['optim/lr_scheduler.py']['bytes'],manifest['optim/lr_scheduler.py']['sha256'])==SCHEDULER,'exact new client logic')
  report['whole_inputs_before']=initial;report['image_binding']=br
  plan=json.loads(a.plan.read_bytes());reference=json.loads(a.reference.read_bytes());need(reference['status']=='PASS_ACTUAL_FIXED_TORCH_MULTISTEP_REFERENCE'and reference['Torch_executed']is True and reference['HIA_executed']is False and reference['completed_cases']==reference['passed_cases']==24 and reference['completed_stages']==204,'complete independent actual Torch reference');need(len(plan['cases'])==len(reference['cases'])==24 and P.children()==[],'fixed complete population/isolated worker')
  sys.path.insert(0,str(a.client));import heptatorch as h
  for spec,want in zip(plan['cases'],reference['cases']):
   need(P.strict_equal(spec,want['spec']),'exact original legal case');run_case(P,h,a,plan,spec,want,deadline,report);u=resource.getrusage(resource.RUSAGE_CHILDREN);need(time.process_time()-cpu+u.ru_utime+u.ru_stime-initial_cpu.ru_utime-initial_cpu.ru_stime<=90,'actual full worker/native90 CPU')
  final=[P.binding(Path(x['path']))for x in initial];need(final==initial,'whole inputs/physical identities unchanged');report['whole_inputs_after']=final;P.guard(deadline)
  report['completed_cases']=len(report['cases']);report['passed_cases']=sum(x['status']=='PASS_ACTUAL_NATIVE_MULTISTEP_AND_SGD_FIXED_CASE'for x in report['cases']);report['completed_stages']=sum(len(x['stages'])for x in report['cases']);report['completed_power_cases']=0
  report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases']);report['scheduler_commands']=sum(len(x.get('wire',{}).get('scheduler_commands',[]))for x in report['cases']);report['SGD_updates']=sum(len(x.get('wire',{}).get('SGD_updates',[]))for x in report['cases']);report['public53_successes']=sum(len(x.get('wire',{}).get('public53_frames',[]))for x in report['cases'])
  report['status']='PASS_ACTUAL_NATIVE_MULTISTEP24_ALL204_FIXED_TORCH_STAGES'if report['passed_cases']==report['completed_cases']==24 and report['completed_stages']==report['public53_successes']==204 else'FAIL_ACTUAL_NATIVE_MULTISTEP24'
 except BaseException as e:report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);u=resource.getrusage(resource.RUSAGE_CHILDREN);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,reaped_native_CPU_seconds=u.ru_utime+u.ru_stime-initial_cpu.ru_utime-initial_cpu.ru_stime,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0));report['observed_aggregate_CPU_seconds']=report['CPU_seconds']+report['reaped_native_CPU_seconds'];report['observed_original_resource_bounds']=report['observed_aggregate_CPU_seconds']<=90 and report['wall_seconds']<=120 and report['configured_CPU']==[90,90]and report['configured_AS']==[2147483648,2147483648]and report['nice']==19
  if not report['observed_original_resource_bounds']:report['semantic_status_before_resource_check']=report['status'];report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
  report['constructor_start_unknown']=any(x['session_construction_entered']and not x['session_constructor_returned']for x in report['cases'])
  if report['constructor_start_unknown']and not report['native_executed']:report['native_executed']=None
  report['final_direct_children']=P.children()
  if report['final_direct_children']:report['status']='FAIL_NATIVE_CHILDREN_REMAIN'
  put(a.output/'REPORT.json',enc(report));print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','scheduler_commands','SGD_updates','observed_aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
 return 0 if report['status']=='PASS_ACTUAL_NATIVE_MULTISTEP24_ALL204_FIXED_TORCH_STAGES'else 1
if __name__=='__main__':raise SystemExit(main())
