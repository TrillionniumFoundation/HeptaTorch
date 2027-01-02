#!/usr/bin/env python3
"""Exact original mean backward12/96 against one new fully bound native image."""
import argparse,ast,hashlib,importlib.util,json,os,struct,sys,time,traceback
from pathlib import Path
SOURCE=(16569114,'6fa66d74d0e09ebe8a4850a1380e6a987b39c465424d5cd24a752ceaafe3c5a1')
PROFILE=(94220,'cd1304b5cae02a2532be773facacafa3768f7543c57f25f5200c3e242aeaa48b')
COUNTS={'blocks':46110,'functions':4757,'instructions':219567,'units_planned':64}
IMPORTED_CALLS=28349
IMAGE=(16560128,'41fc260240ec4672765eede15b945d58f4425c7f067dc804517428b02e414b2f')
REFERENCE=(575103,'f498faf679468f3a0c5ac16c916e7b35f310cd7bf0f6b1576c21059064c1c18b')
PLAN=(26485,'88872091d74d87c943b5960e6084f7a636ccf7c2b09e9529bb4384f240ee20ba')
CLIENT=(3506,'afd6534266063279cdb45745123f1f17734905f59e13078278a361e7c34f8f0b')

def load(q,name):
    rows=[x for x in q['control_inputs']if Path(x['path']).name==name]
    assert len(rows)==1
    row=rows[0];p=Path(row['path']);raw=p.read_bytes()
    assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256']
    sp=importlib.util.spec_from_file_location('rankn_leaf_seed_native_'+name.replace('.','_'),p)
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def content_pair(row):return row['bytes'],row['sha256']

def _check_fallback_client_sources(C,client):
    source=(client/'heptatorch'/'_tensor.py').read_text()
    tree=ast.parse(source);lines=source.splitlines(keepends=True)
    for cls,name,want in (
        ('TensorSession','_release_owned_public_reference',(560,'074c908b435451459e625c44262ceba2bc2c046a9b696ef0940725c0cb5ac4fd')),
        ('Tensor','_metadata_native',(2805,'9630da86b06c68ca98656cb37203da720bbc285666a9f5431637b7aa5cb9c842')),
        ('_OwnedGraphNativeSession','_observed',(2153,'d764055f0d6e017fac859b90dd11ccfcd7ffc5cda837f949e1a59faac1d22842')),
        ('_OwnedGraphNativeSession','_graph_probe',(1736,'a3c55b81591a09030c4e1727e82fcebb5cc7dc37ba59e010225c2758a83d5307')),
        ('TensorSession','_sync_native_graph_owners',(1405,'a4f990f8789f39a56ad7361190ad23122d1202559f9ae295f981cb5f215e04f7'))):
        classes=[x for x in tree.body if isinstance(x,ast.ClassDef)and x.name==cls]
        C.need(len(classes)==1,'one exact fallback class')
        methods=[x for x in classes[0].body if isinstance(x,ast.FunctionDef)and x.name==name]
        C.need(len(methods)==1,'one exact fallback method')
        f=methods[0];body=''.join(lines[f.lineno-1:f.end_lineno]).encode()
        C.need((len(body),hashlib.sha256(body).hexdigest())==want,'complete original fallback implementation '+name)
    raw=(client/'heptatorch'/'_rankn.py').read_bytes()
    C.need((len(raw),hashlib.sha256(raw).hexdigest())==(6812,'8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919'),'complete original rank-N metadata decoder')


def _audit_exact_rankn_fallback(C,qs,rs,i):
    q=qs[i][0];r=rs[i][0]
    C.need(len(q)==96 and q[:8]==b'HTORCH03'and struct.unpack_from('<3Q',q,8)==(1,96,0),'only exact one-command original fallback probe')
    w=struct.unpack_from('<8Q',q,32);op,handle=w[:2]
    C.need(op in(13,41)and handle>0 and w[2:]==(0,)*6,'only original metadata/release probe with reserved fields zero')
    C.need(r==struct.pack('<8s3Q',b'HTORSP03',3,0,7),'exact original status7 probe reply without records/payload')
    C.need(i+1<len(qs),'immediate corresponding rank-N fallback exists')
    nq=qs[i+1][0];nr=rs[i+1][0];action=2 if op==13 else 5
    expected=struct.pack('<8s11Q',b'HTORCH03',1,96,0,147,1,action,handle,0,0,0,0)
    C.need(nq==expected,'exact adjacent same-handle source-defined fallback')
    C.need(len(nr)>=64 and struct.unpack_from('<8s3Q',nr)==(b'HTORSP03',3,1,0),'fallback complete successful header')
    rop,error,value,size=struct.unpack_from('<4Q',nr,32);payload=nr[64:]
    C.need(rop==147 and error==0 and len(payload)==size,'fallback complete associated payload')
    row=dict(probe_frame=i+1,fallback_frame=i+2,probe_opcode=op,handle=handle,status=7,action=action,
             request=C.pin(q),response=C.pin(r),fallback_request=C.pin(nq),fallback_response=C.pin(nr))
    if op==41:
        C.need(value==1 and size==0,'original release fallback succeeds without payload')
        return row
    C.need(value==handle and len(payload)>=112 and len(payload)%8==0,'whole rank-N metadata fallback result')
    words=struct.unpack('<'+str(len(payload)//8)+'Q',payload)
    version,code,rank,count,offset,elements,storage,version_id,current_version,requires,view,base,geometry_hold,geometry_bytes=words[:14]
    C.need(version==1 and code==0 and 5<=rank<=64 and len(words)==14+2*rank
        and requires in(0,1)and view in(0,1)and storage>0 and version_id>0,'exact F32 high-rank fallback metadata')
    shape=words[14:14+rank];strides=words[14+rank:];product=1
    for n in shape:product*=n
    C.need(product==count and count<=16777216 and all(x<=262144 for x in shape)
        and all(x<1<<63 for x in strides)and offset<=elements,'original complete geometry bounds')
    C.need(count==0 or offset+sum((n-1)*s for n,s in zip(shape,strides))<elements,'original initialized storage extent')
    C.need(i+2<len(qs),'original adjacent typed physical metadata exists')
    tq=qs[i+2][0];tr=rs[i+2][0]
    C.need(tq==struct.pack('<8s11Q',b'HTINSP01',1,96,1,96,handle,6,0,0,0,0,0),'exact same-handle typed physical metadata query')
    C.need(len(tr)==104 and struct.unpack_from('<8s7Q',tr)==(b'HTORSP03',3,1,0,96,0,code,40),'whole original typed metadata reply')
    type_code,width,incarnation,leaf,typed_view=struct.unpack_from('<5Q',tr,64)
    C.need(type_code==code and width==4 and incarnation>0 and leaf in(0,1,2)and typed_view==view
        and(leaf!=2 or(requires==1 and view==1)),'complete original typed metadata predicates')
    row.update(typed_frame=i+3,typed_request=C.pin(tq),typed_response=C.pin(tr),complete_geometry_words=list(words),complete_typed_words=[type_code,width,incarnation,leaf,typed_view])
    return row


def audit_wire(C,P,path,row,spec):
    result=P.audit_trace(path)
    qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01')
    rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01')
    C.need(len(qs)==len(rs),'complete same request/response frame population')
    audits=[];backs=[];clears=[];zeros=[];retains=[];means=[];saved=[];fallbacks=[]
    for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
        C.need(len(q)>=32 and q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete request envelope')
        count=struct.unpack_from('<Q',q,8)[0]
        C.need(len(q)>=32+64*count and len(r)>=32,'complete ordinary request/reply')
        if struct.unpack_from('<Q',r,24)[0]==7:
            fallbacks.append(_audit_exact_rankn_fallback(C,qs,rs,i));continue
        C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header')
        at=32
        for j in range(count):
            w=struct.unpack_from('<8Q',q,32+64*j)
            C.need(at+32<=len(r),'whole reply record')
            op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
            C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated successful reply')
            payload=r[at:at+size];at+=size
            rec=dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload))
            if op==53:
                C.need(w==tuple([53]+[0]*7)and value==1 and payload==b'','successful exact original public53');audits.append(i+1)
            if op in(57,58):backs.append(rec)
            if op==92:clears.append(rec)
            if op==8:zeros.append(rec)
            if op==93:retains.append(rec)
            if op==63328:means.append(rec)
            C.need(op not in(61130,61131),'no optimizer update or scheduler operation in zero-only contract')
            if op==96 and w[2:4]==(7,7):
                C.need(q[:8]==b'HTINSP01'and count==1 and w[1]>0 and w[4:]==(0,0,0,0),'exact owned saved-mean metadata request')
                C.need(value==1 and len(payload)==8*(3+len(spec['shape'])),'complete native saved shape payload')
                words=struct.unpack('<'+str(len(payload)//8)+'Q',payload)
                C.need(words==tuple([1,len(spec['shape']),spec['logical_count']]+spec['shape']),'complete native version/rank/count/shape agrees with declared case')
                rec['complete_saved_geometry']=list(words);saved.append(rec)
        C.need(at==len(r),'complete reply payload EOF')
    empty=C.pin(b'')
    C.need(len(means)==1 and len(backs)==4 and len(audits)==8 and len(zeros)==1,'one tracked mean, four backwards, eight public53, one zero mutation')
    C.need(len(row['public53'])==8 and len(row['backward_intervals'])==4 and len(row['clear_intervals'])==2,'all original operation intervals')
    mean=means[0];interval=row['mean_call_interval']
    C.need(mean['words']==[63328,4,row['input_handle'],0,0,0,0,0]and mean['value']==row['output_handle']>0 and mean['payload']==empty
        and interval['before']<mean['frame']<=interval['after'],'exact version4 mean and original interval')
    for index,(b,interval,retain)in enumerate(zip(backs,row['backward_intervals'],spec['backward_retain_graph'])):
        C.need(interval['index']==index and interval['retain_graph']is retain
            and interval['before']<b['frame']<=interval['after']
            and b['words']==[57,row['output_handle'],row['seed_handle'],int(retain),0,0,0,0]
            and b['value']==1 and b['payload']==empty,'exact scalar-seed backward and retained-graph interval')
    zint,nint=row['clear_intervals']
    C.need(zint['set_to_none']is False and nint['set_to_none']is True,'original false then true clear order')
    zero=zeros[0]
    C.need(zero['words']==[8,row['parameter_handle'],0,0,0,0,0,0]and zero['value']==1 and zero['payload']==empty
        and zint['before']<zero['frame']<=zint['after'],'exact original SGD.zero_grad(False) mutation')
    expected_clears=[row['parameter_handle']]+([row['input_handle']]if spec['construction']=='view_of_leaf'else[])
    C.need(len(clears)==len(expected_clears),'exact original parameter and optional retained-view clear population')
    for clear,handle in zip(clears,expected_clears):
        C.need(clear['words']==[92,handle,0,0,0,0,0,0]and clear['value']==1 and clear['payload']==empty
            and nint['before']<clear['frame']<=nint['after'],'exact original None clear and its interval')
    C.need(mean['frame']<backs[0]['frame']<backs[1]['frame']<zero['frame']<backs[2]['frame']<clears[0]['frame']<backs[3]['frame']
        and all(a['frame']<b['frame']for a,b in zip(clears,clears[1:])),'complete original training/zero/clear operation order')
    C.need(len(retains)==int(spec['construction']=='view_of_leaf'),'only declared optional view retention')
    for retain in retains:
        C.need(retain['words']==[93,row['input_handle'],0,0,0,0,0,0]and retain['value']==1 and retain['payload']==empty
            and retain['frame']<audits[0],'exact retained-view acknowledgement before initial audit')
    C.need(bool(saved)and all(x['frame']>mean['frame']for x in saved),'actual native saved-geometry queries after the mean')
    for interval,frame in zip(row['public53'],audits):
        C.need(interval['before']<frame<=interval['after'],'real53 in exact observed interval');interval['actual_frame']=frame
        for k in range(frame,interval['after']):
            q=qs[k][0];r=rs[k][0]
            C.need(len(q)==96 and q[:8]==b'HTINSP01'and struct.unpack_from('<3Q',q,8)==(1,96,1),'whole original graph ownership probe frame')
            w=struct.unpack_from('<8Q',q,32)
            C.need(w[0]==96 and w[1]>0 and w[2:]==(7,2,0,0,0,0),'only original graph ownership mode7 action2 probe')
            C.need(len(r)==64 and struct.unpack_from('<8s6Q',r)==(b'HTORSP03',3,1,0,96,0,struct.unpack_from('<Q',r,48)[0])
                and struct.unpack_from('<Q',r,48)[0]in(0,1)and struct.unpack_from('<Q',r,56)[0]==0,'complete successful original graph ownership response')
    transport=json.loads((path/'transport.json').read_bytes())
    expected={'bytes':IMAGE[0],'sha256':IMAGE[1]}
    C.need(transport['binary_before']==transport['binary_after']==expected and transport['automatic_request_retry']is False,'same exact native image and no retry')
    result.update(actual_public53=audits,actual_backward=backs,actual_gradient_clear=clears,actual_gradient_zero=zeros,actual_view_retain=retains,
                  actual_tracked_mean=means,actual_saved_geometry=saved,actual_exact_rankn_fallbacks=fallbacks)
    return result

def graph_snapshot(C,y,parameter,spec,retained):
 if y is None:return None
 fn=y.grad_fn;C.need(fn is not None and type(fn).__name__=='MeanBackward0','actual MeanBackward0')
 retained.append(fn);edges=fn.next_functions
 C.need(type(edges)is tuple and len(edges)==1 and edges[0][0]is not None and edges[0][1]==0,'one actual mean parent edge')
 parent=edges[0][0];retained.append(parent)
 result=dict(type=type(fn).__name__,name=fn.name(),next_functions=[dict(type=type(parent).__name__,name=parent.name(),output_nr=edges[0][1])])
 if spec['construction']=='view_of_leaf':
  links=parent.next_functions;C.need(type(links)is tuple and len(links)==1 and links[0][0]is not None and links[0][1]==0,'one actual view-to-base edge')
  leaf=links[0][0];retained.append(leaf);result['parent_next_functions']=[dict(type=type(leaf).__name__,name=leaf.name(),output_nr=links[0][1])]
 else:leaf=parent;result['parent_next_functions']=None
 C.need(type(leaf).__name__=='AccumulateGrad','actual final leaf accumulator')
 variable=leaf.variable;retained.append(variable);result['leaf_variable_is_parameter']=variable is parameter
 sizes=fn._saved_self_sym_sizes;numel=fn._saved_self_sym_numel
 C.need(type(sizes)is tuple and all(type(x)is int for x in sizes)and type(numel)is int,'exact saved metadata Python types')
 C.need(sizes==tuple(spec['shape'])and numel==spec['logical_count'],'complete mean saved shape/count')
 result['saved_self_sym_sizes']=list(sizes);result['saved_self_sym_numel']=numel
 return result
def run_case(C,P,h,torch,native,spec,want,out,deadline,report):
 row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],backward_intervals=[],clear_intervals=[],native_process_started=False);report['cases'].append(row)
 session=None;finish=False;exc=None;starting=P.children()if native else[];retained=[];trace=out/('case-%02d'%spec['case'])
 first=dict(base=None,input=None);y=seed=None
 try:
  C.guard(deadline);C.need(spec['operation']=='mean_omitted'and spec['dtype']==0 and spec['requires_grad']is True and 5<=len(spec['shape'])<=64 and spec['logical_count']<=262144,'frozen legal tracked F32 mean domain')
  raw=bytes.fromhex(spec['storage_hex']);C.need(C.pin(raw)==spec['storage_pin'],'complete predetermined storage bytes');view=spec['construction']=='view_of_leaf'
  if native:
   session=h.TensorSession(report['image_path'],expected_sha256=IMAGE[1],trace_directory=trace,timeout=min(15,deadline-time.monotonic()));row['native_process_started']=True;report['native_HIA_executed']=True
   identity=P.process_identity(session.native.pid);C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process');row['native_process']=identity
   with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
   base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=view)
  else:
   base=(torch.frombuffer(bytearray(raw),dtype=torch.float32).clone()if raw else torch.empty(spec['base_shape'],dtype=torch.float32)).reshape(spec['base_shape']).requires_grad_(view)
  x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])
  if not view:x=x.detach().requires_grad_(True)
  else:x.retain_grad()
  parameter=base if view else x;retained.extend([base,x,parameter]);optimizer=(h.optim.SGD if native else torch.optim.SGD)([parameter],lr=spec['optimizer']['lr'])
  ss=spec['seed']
  if ss['kind']=='explicit':
   sb=bytes.fromhex(ss['hex']);C.need(C.pin(sb)==ss['pin']and ss['dtype']in(0,4),'exact finite scalar seed bytes')
   if native:seed=session.from_bytes(sb,(),dtype=h.float32 if ss['dtype']==0 else h.float64,requires_grad=False)
   else:seed=torch.frombuffer(bytearray(sb),dtype=torch.float32 if ss['dtype']==0 else torch.float64).clone().reshape(())
   retained.append(seed)
  else:C.need(ss==dict(kind='implicit',dtype=None,hex=None,pin=None),'one declared implicit scalar seed')
  if native:
   row['base_handle']=session._handle(base);row['input_handle']=session._handle(x);row['parameter_handle']=session._handle(parameter);row['seed_handle']=0 if seed is None else session._handle(seed)
  def observe(label):
   C.guard(deadline);bg=base.grad;ig=x.grad;retained.extend([bg,ig])
   if first['base']is None and bg is not None:first['base']=bg
   if first['input']is None and ig is not None:first['input']=ig
   value=dict(label=label,base=C.snapshot(torch,base,native,base,retained),input=C.snapshot(torch,x,native,base,retained),output=C.snapshot(torch,y,native,retained=retained),seed=C.snapshot(torch,seed,native,retained=retained),base_gradient=C.snapshot(torch,bg,native,retained=retained),input_gradient=C.snapshot(torch,ig,native,retained=retained),first_base_gradient=C.snapshot(torch,first['base'],native,retained=retained),first_input_gradient=C.snapshot(torch,first['input'],native,retained=retained),parameter_is_base=parameter is base,input_is_base=x is base,graph=graph_snapshot(C,y,parameter,spec,retained))
   row['stages'].append(value)
   if native:
    index=len(row['stages'])-1;C.need(index<len(want['stages']),'no additional reference phase')
    row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
    before=session.native._completed;reply=session.native.command(53);after=session.native._completed
    C.need(reply.value==1 and reply.payload==b'','actual successful public53');row['public53'].append(dict(label=label,before=before,after=after))
  def backward(index):
   C.guard(deadline);retain=spec['backward_retain_graph'][index];before=session.native._completed if native else None
   if seed is None:y.backward(retain_graph=retain)
   else:y.backward(seed,retain_graph=retain)
   report['high_rank_backward_executed']=True
   if native:row['backward_intervals'].append(dict(index=index,retain_graph=retain,before=before,after=session.native._completed))
  observe('initial')
  before=session.native._completed if native else None;y=x.mean();retained.append(y)
  if native:row['output_handle']=session._handle(y);row['mean_call_interval']=dict(before=before,after=session.native._completed)
  observe('mean_forward');backward(0);observe('backward_seed');backward(1);observe('backward_accumulated')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=False)
  if native:row['clear_intervals'].append(dict(set_to_none=False,before=before,after=session.native._completed))
  observe('zero_grad_false');backward(2);observe('backward_after_zero')
  before=session.native._completed if native else None;optimizer.zero_grad(set_to_none=True)
  if view:x.grad=None
  if native:row['clear_intervals'].append(dict(set_to_none=True,before=before,after=session.native._completed))
  observe('zero_grad_none');backward(3);observe('backward_after_none')
  C.need([x['label']for x in row['stages']]==['initial','mean_forward','backward_seed','backward_accumulated','zero_grad_false','backward_after_zero','zero_grad_none','backward_after_none'],'all eight frozen observations')
  if native:
   C.need(len(want['stages'])==8,'all eight reference phases');C.guard(deadline);session.close()
   row['wire']=audit_wire(C,P,trace,row,spec);row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline)
   finish=True;row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
  else:row['status']='PASS_COMPLETE_REFERENCE_CASE';finish=True
 except BaseException as e:exc=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  if native and not finish:
   if session is not None and not session.native.closed:
    try:session.native.__exit__(type(exc)if exc else RuntimeError,exc,None)
    except BaseException as cleanup:row['cleanup_failure']=dict(type=type(cleanup).__name__,message=str(cleanup))
   row['remaining_children']=P.children()
   if session is not None:row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
  row['finish_ok']=finish
  if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
  C.put(out/('case-%02d.RESULT.json'%spec['case']),C.enc(row));print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),differences=sum(len(x['differences'])for x in row['comparisons']),failure=row.get('failure'))),flush=True)
 if native:C.need(not row.get('remaining_children'),'no native descendant leak')
 if isinstance(exc,TimeoutError):raise exc

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True)
    a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256
    q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120
    out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.f32-rankn-tracked-mean.actual-native12.v1',status='FAIL',cases=[],
        Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,high_rank_backward_executed=False,
        ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,
        aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS)
    bound=[];P=None
    try:
        C.need(q['schema']=='heptatorch.f32-rankn-tracked-mean.once-request.v1'and q['kind']=='candidate-native'
            and q['limits']==C.LIMITS and q['cohort']==dict(cases=12,stages=96)and q['cohort_name']=='mean_backward12','exact finite native role and original resources')
        bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]
        bound += [C.binding(Path(r['path']),r['content'])for r in q['control_inputs']]
        for key,identity in [('plan',PLAN),('reference',REFERENCE),('client_manifest',CLIENT)]:
            C.need(content_pair(q[key]['content'])==identity and q[key]in q['control_inputs'],'whole immutable observation input')
        for key in('machine','image_binding'):
            C.need(q[key]in q['control_inputs'],'complete native qualification report binding')
        plan=json.loads(Path(q['plan']['path']).read_bytes())
        C.need(plan['schema']=='heptatorch.f32-rankn-tracked-mean.predeclared12.v1'
            and len(plan['cases'])==12 and[x['case']for x in plan['cases']]==list(range(12))
            and plan['cohorts']['mean_backward12']==list(range(12))and plan['total_stages']==96,'all twelve frozen mean cases')
        C.need(all(x['dtype']==0 and 5<=len(x['shape'])<=64 and x['logical_count']<=262144
            and x['operation']=='mean_omitted'and x['construction']in('leaf','view_of_leaf')and x['requires_grad']is True
            and x['backward_retain_graph']==[True,True,True,False]and x['optimizer']=={'class':'SGD','lr':0.125,'steps':0}
            and x['cohort']=='mean_backward12'for x in plan['cases']),'declared original tracked mean, four backwards and zero-only optimizer')
        reference=json.loads(Path(q['reference']['path']).read_bytes())
        C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_MEAN_BACKWARD_COHORT'
            and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==96 and reference['cohort']=='mean_backward12','original complete Torch12 reference')
        C.need(len(reference['cases'])==12,'complete original reference population')
        for spec,want in zip(plan['cases'],reference['cases']):
            C.need(C.enc(spec)==C.enc(want['spec'])and len(want['stages'])==8,'exact case and all eight original observations')
        P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated new native process family')
        br=json.loads(Path(q['image_binding']['path']).read_bytes())
        C.need(br['schema']==q['image_binding_schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
            and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete bound source/native65 and unchanged original14')
        C.need(content_pair(br['runtime']['content'])==SOURCE and content_pair(br['profile']['content'])==PROFILE
            and br['source_counts']==COUNTS,'exact candidate source/profile/population')
        expected_image=q['expected_image'];C.need(set(expected_image)=={'bytes','sha256'}and content_pair(expected_image)==IMAGE,'explicit actual whole executable identity')
        C.need(content_pair(br['image']['content'])==content_pair(expected_image)and br['source_units']==64
            and br['completed_native_processes']==65 and br['objects_reused']is False
            and br['native_application_execution_inherited']is False,'one actual new image without inherited application')
        C.need(len(br['checked_inputs'])==q['checked_inputs_count']
            and len({r['path']for r in br['checked_inputs']})==q['checked_inputs_count'],'complete bound physical population')
        for r in br['checked_inputs']:
            got=P.binding(Path(r['path']))
            C.need(got['content']==r['content']and list(got['physical'])==r['physical'],'every complete source/native input and physical identity')
            bound.append(C.binding(Path(r['path']),r['content']))
        pp=Path(br['profile']['path']);profile=json.loads(pp.read_bytes())
        paths={str(pp.parent/n)for n in profile['files']}|{str(pp),str(pp.parent/profile['builder']['path']),str(pp.parent/profile['stack_inspector']['path'])}
        C.need(len(paths)==113 and paths<={r['path']for r in br['checked_inputs']},'all113 original package inputs explicitly bound')
        machine=json.loads(Path(q['machine']['path']).read_bytes())
        C.need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'
            and machine['native']['sha256']==expected_image['sha256']
            and machine['imported_call_occurrences']==IMPORTED_CALLS and machine['all64_machine_frames_decoded']is True,'same-image full64 machine readback')
        client=Path(q['client']);manifest=json.loads(Path(q['client_manifest']['path']).read_bytes())
        C.need(manifest['schema']=='heptatorch.client16.rankn-mean-scalar-f64-seed.v1'and len(manifest['files'])==16
            and set(manifest['files'])=={p.relative_to(client).as_posix()for p in(client/'heptatorch').rglob('*.py')},'whole tracked-mean client16 manifest and file population')
        for name,want in manifest['files'].items():bound.append(C.binding(client/name,want))
        _check_fallback_client_sources(C,client)
        sys.path.insert(0,str(client));import heptatorch as h
        C.need('torch'not in sys.modules,'no new Torch execution')
        report.update(image_path=br['image']['path'],image_content=expected_image,image_binding=br,
            input_bindings_before=bound,build_and_machine_scope='Exact new source/native65/MACHINE inputs; application outcomes below are independently executed.')
        for spec,want in zip(plan['cases'],reference['cases']):
            run_case(C,P,h,None,True,spec,want,out,deadline,report);C.guard(deadline)
        report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound]
        C.need(report['input_bindings_after']==bound,'all whole original inputs and physical identities unchanged');C.guard(deadline)
        report['completed_cases']=len(report['cases'])
        report['passed_cases']=sum(x['status']=='PASS_COMPLETE_NATIVE_CASE'for x in report['cases'])
        report['completed_stages']=sum(len(x['stages'])for x in report['cases'])
        report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases'])
        report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases'])
        report['actual_backward']=sum(len(x.get('wire',{}).get('actual_backward',[]))for x in report['cases'])
        report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
        report['actual_tracked_mean']=sum(len(x.get('wire',{}).get('actual_tracked_mean',[]))for x in report['cases'])
        report['status']='PASS_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT'if report['completed_cases']==report['passed_cases']==12 and report['completed_stages']==96 else'FAIL_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT'
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        C.finish(report,start)
        if P is not None:
            report['final_children']=P.children()
            if report['final_children']:report['status']='FAIL_REMAINING_NATIVE_CHILDREN'
        rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb)
        print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','actual_public53','actual_backward','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_NATIVE_MEAN_BACKWARD_COHORT'else 1
if __name__=='__main__':raise SystemExit(main())
