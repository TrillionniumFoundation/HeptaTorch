#!/usr/bin/env python3
"""One new public F32 rank-N sum/backward cohort against the frozen Torch12."""
import argparse,ast,hashlib,importlib.util,json,os,struct,sys,time,traceback
from pathlib import Path
SOURCE=(16395548,'3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b')
PROFILE=(25160,'c222ce2333cb0bd8e4632d6750aef298bd2165cb48b6540374abb5bc6e98eab9')
COUNTS={'functions':4715,'blocks':45700,'instructions':217090,'units_planned':64}
IMPORTED_CALLS=27806
REFERENCE=(228451,'74cfe0c86d55e562992d3c323a1ae7a2fc99f8ae7c9b3c048e0e7191ddecad46')
PLAN=(20931,'54b751392dd34dd5ef70ade1141e4a13d7865e33faa8b2db5496093049b42196')
CLIENT=(3088,'9e4847e35caab5d4b4851052ee6d2e6484226197179164b7b45d100a4475755d')

def load(q,name):
    rows=[x for x in q['control_inputs']if Path(x['path']).name==name]
    assert len(rows)==1
    row=rows[0];p=Path(row['path']);raw=p.read_bytes()
    assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256']
    sp=importlib.util.spec_from_file_location('rankn_backward_native_'+name.replace('.','_'),p)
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

def audit_wire(C,P,path,row,spec,image):
    result=P.audit_trace(path)
    qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01')
    rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01')
    C.need(len(qs)==len(rs),'complete same request/response frame population')
    audits=[];reductions=[];backs=[];fallbacks=[]
    for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
        C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete request envelope')
        count=struct.unpack_from('<Q',q,8)[0]
        if len(r)>=32 and struct.unpack_from('<Q',r,24)[0]==7:
            fallbacks.append(_audit_exact_rankn_fallback(C,qs,rs,i));continue
        C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header')
        at=32
        for j in range(count):
            w=struct.unpack_from('<8Q',q,32+64*j)
            C.need(at+32<=len(r),'whole reply record')
            op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32
            C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated successful reply')
            payload=r[at:at+size];at+=size
            if op==53:
                C.need(value==1 and payload==b'','successful original public53');audits.append(i+1)
            if op==63328:reductions.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
            if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
        C.need(at==len(r),'complete reply payload EOF')
    C.need(len(reductions)==1 and len(backs)==2 and len(audits)==4,'one tracked reduction, two backwards, four public53')
    C.need(reductions[0]['words']==[63328,2,row['input_handle'],0,0,0,0,0]and reductions[0]['value']==row['output_handle'],'exact new tracked sum request/output')
    C.need(reductions[0]['payload']==C.pin(b''),'sum reply has no unobserved payload')
    for k,b in enumerate(backs):
        expected=[57,row['output_handle'],row['seed_handles'][k],1 if k==0 else 0,0,0,0,0]
        C.need(b['words']==expected and b['value']==1 and b['payload']==C.pin(b''),'exact original full backward frame')
    C.need(reductions[0]['frame']<backs[0]['frame']<backs[1]['frame'],'public operation ordering')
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
    expected={'bytes':image['bytes'],'sha256':image['sha256']}
    C.need(transport['binary_before']==transport['binary_after']==expected and transport['automatic_request_retry']is False,'same exact native image and no retry')
    result.update(actual_public53=audits,actual_reduction=reductions[0],actual_backward=backs,actual_exact_rankn_fallbacks=fallbacks)
    return result

def run_case(C,P,h,spec,want,out,deadline,report):
    row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],native_process_started=False)
    report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children();retained=[]
    trace=out/('case-%02d'%spec['case']);image=report['image_content']
    try:
        C.guard(deadline);raw=bytes.fromhex(spec['storage_hex'])
        C.need(C.pin(raw)==spec['storage_pin'],'complete fixed storage bytes')
        session=h.TensorSession(report['image_path'],expected_sha256=image['sha256'],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
        row['native_process_started']=True;report['native_HIA_executed']=True
        identity=P.process_identity(session.native.pid)
        C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process')
        row['native_process']=identity
        with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
        base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=spec['construction']=='view_of_leaf')
        x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset'])
        if spec['construction']=='independent_leaf':x=x.detach().requires_grad_(True)
        else:C.need(spec['construction']=='view_of_leaf','declared ordinary public construction')
        if spec['retain_input_gradient']:x.retain_grad()
        y=None;retained.extend([base,x]);seeds=[]
        for word in spec['seed_words']:
            seeds.append(None if word is None else session.from_bytes(struct.pack('<I',word),[],dtype=h.float32,requires_grad=False))
        retained.extend(v for v in seeds if v is not None)
        row['input_handle']=session._handle(x)
        row['seed_handles']=[0 if v is None else session._handle(v)for v in seeds]
        def observe(label):
            C.guard(deadline)
            bg=base.grad if base.requires_grad else None
            ig=x.grad if x.is_leaf or spec['retain_input_gradient']else None
            yg=y.grad if y is not None and spec['retain_output_gradient']else None
            retained.extend(v for v in(bg,ig,yg)if v is not None)
            value=dict(label=label,base=C.snapshot(None,base,True,base),input=C.snapshot(None,x,True,base),output=C.snapshot(None,y,True),
                base_gradient=C.snapshot(None,bg,True),input_gradient=C.snapshot(None,ig,True),output_gradient=C.snapshot(None,yg,True),
                seeds=[C.snapshot(None,v,True)for v in seeds],input_is_base=x is base,input_is_leaf=x.is_leaf,
                input_and_base_share_storage=x.metadata().storage_id==base.metadata().storage_id,
                output_grad_fn=None if y is None or y.grad_fn is None else type(y.grad_fn).__name__)
            row['stages'].append(value);index=len(row['stages'])-1
            C.need(index<len(want['stages']),'no extra reference phase')
            row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
            before=session.native._completed;reply=session.native.command(53);after=session.native._completed
            C.need(reply.value==1 and reply.payload==b'','real successful public53')
            row['public53'].append(dict(label=label,before=before,after=after))
        observe('initial');y=x.sum();retained.append(y);row['output_handle']=session._handle(y)
        if spec['retain_output_gradient']:y.retain_grad()
        observe('forward')
        y.backward(seeds[0],retain_graph=True);observe('backward_first')
        y.backward(seeds[1],retain_graph=False);observe('backward_second')
        C.need(len(row['stages'])==len(want['stages'])==4,'all four complete observations')
        C.guard(deadline);session.close();row['wire']=audit_wire(C,P,trace,row,spec,image)
        row['terminal']=P.ensure_session_gone(session,starting);C.guard(deadline);finish=True
        row['status']='PASS_COMPLETE_NATIVE_CASE'if not any(v['differences']for v in row['comparisons'])else'FAIL_COMPLETE_NATIVE_BIT_OR_METADATA_DIFFERENCE'
    except BaseException as e:
        exc=e;row['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        if not finish:
            if session is not None and not session.native.closed:
                try:session.native.__exit__(type(exc)if exc else RuntimeError,exc,None)
                except BaseException as cleanup:row['cleanup_failure']=dict(type=type(cleanup).__name__,message=str(cleanup))
            row['remaining_children']=P.children()
            if session is not None:
                row['native_exit_after_cleanup']=session.native._process.poll();row['native_pid_after_cleanup']=P.process_identity(session.native.pid)
        row['finish_ok']=finish
        if trace.exists():row['complete_saved_files']={p.name:C.pin(p.read_bytes())for p in sorted(trace.iterdir())if p.is_file()}
        C.put(out/('case-%02d.RESULT.json'%spec['case']),C.enc(row))
        print(json.dumps(dict(case=spec['case'],status=row['status'],stages=len(row['stages']),differences=sum(len(x['differences'])for x in row['comparisons']),failure=row.get('failure'))),flush=True)
    C.need(not row.get('remaining_children'),'no native descendant leak')
    if isinstance(exc,TimeoutError):raise exc

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--request',type=Path,required=True);ap.add_argument('--request-sha256',required=True)
    a=ap.parse_args();raw=a.request.read_bytes();assert hashlib.sha256(raw).hexdigest()==a.request_sha256
    q=json.loads(raw);C=load(q,'SUM_COMMON.py');start=C.configure();deadline=start[0]+120
    out=Path(q['output']);out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.f32-rankn-sum-backward.actual-native.v1',status='FAIL',cases=[],
        Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,
        ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,
        aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS)
    bound=[];P=None
    try:
        C.need(q['schema']=='heptatorch.f32-rankn-sum-backward.native-request.v1'and q['kind']=='candidate-native'
            and q['limits']==C.LIMITS and q['cohort']==dict(cases=12,stages=48),'exact finite native role and original resources')
        bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]
        bound += [C.binding(Path(r['path']),r['content'])for r in q['control_inputs']]
        for key,identity in [('plan',PLAN),('reference',REFERENCE),('client_manifest',CLIENT)]:
            C.need(content_pair(q[key]['content'])==identity and q[key]in q['control_inputs'],'whole immutable observation input')
        for key in('machine','image_binding'):
            C.need(q[key]in q['control_inputs'],'complete native qualification report binding')
        plan=json.loads(Path(q['plan']['path']).read_bytes())
        C.need(plan['schema']=='heptatorch.f32-rankn-sum-backward.plan12.v1'
            and len(plan['cases'])==12 and[x['case']for x in plan['cases']]==list(range(12)),'all twelve fixed cases')
        C.need(all(x['dtype']==0 and 5<=len(x['shape'])<=64 and x['operation']=='sum'for x in plan['cases']),'declared F32 rank5..64 default whole sum')
        reference=json.loads(Path(q['reference']['path']).read_bytes())
        C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_BACKWARD12'
            and reference['completed_cases']==reference['passed_cases']==12 and reference['completed_stages']==48,'original complete Torch12 reference')
        C.need(len(reference['cases'])==12,'complete original reference population')
        for spec,want in zip(plan['cases'],reference['cases']):
            C.need(C.enc(spec)==C.enc(want['spec'])and len(want['stages'])==4,'exact case and all four original observations')
        P=load(q,'PROC_EXIT_NATIVE_HELPERS.v2.py');C.need(P.children()==[],'isolated new native process family')
        br=json.loads(Path(q['image_binding']['path']).read_bytes())
        C.need(br['schema']==q['image_binding_schema']and br['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING'
            and P.strict_equal(br['original14_limits'],P.ORIGINAL14),'complete bound source/native65 and unchanged original14')
        C.need(content_pair(br['runtime']['content'])==SOURCE and content_pair(br['profile']['content'])==PROFILE
            and br['source_counts']==COUNTS,'exact candidate source/profile/population')
        expected_image=q['expected_image'];C.need(set(expected_image)=={'bytes','sha256'},'explicit whole executable identity')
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
        C.need(len(manifest)==16 and set(manifest)=={p.relative_to(client/'heptatorch').as_posix()for p in(client/'heptatorch').rglob('*.py')},'complete fixed client16 population')
        for name,want in manifest.items():bound.append(C.binding(client/'heptatorch'/name,want))
        _check_fallback_client_sources(C,client)
        sys.path.insert(0,str(client));import heptatorch as h
        C.need('torch'not in sys.modules,'no new Torch execution')
        report.update(image_path=br['image']['path'],image_content=expected_image,image_binding=br,
            input_bindings_before=bound,build_and_machine_scope='Exact new source/native65/MACHINE inputs; application outcomes below are independently executed.')
        for spec,want in zip(plan['cases'],reference['cases']):
            run_case(C,P,h,spec,want,out,deadline,report);C.guard(deadline)
        report['input_bindings_after']=[C.binding(Path(x['path']))for x in bound]
        C.need(report['input_bindings_after']==bound,'all whole original inputs and physical identities unchanged');C.guard(deadline)
        report['completed_cases']=len(report['cases'])
        report['passed_cases']=sum(x['status']=='PASS_COMPLETE_NATIVE_CASE'for x in report['cases'])
        report['completed_stages']=sum(len(x['stages'])for x in report['cases'])
        report['frames']=sum(x.get('wire',{}).get('frames',0)for x in report['cases'])
        report['actual_public53']=sum(len(x.get('wire',{}).get('actual_public53',[]))for x in report['cases'])
        report['actual_backward']=sum(len(x.get('wire',{}).get('actual_backward',[]))for x in report['cases'])
        report['differences']=sum(len(x['differences'])for row in report['cases']for x in row['comparisons'])
        report['status']='PASS_COMPLETE_NATIVE_BACKWARD12'if report['completed_cases']==report['passed_cases']==12 and report['completed_stages']==48 else'FAIL_COMPLETE_NATIVE_BACKWARD12'
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        C.finish(report,start)
        if P is not None:
            report['final_children']=P.children()
            if report['final_children']:report['status']='FAIL_REMAINING_NATIVE_CHILDREN'
        rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb)
        print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','actual_public53','actual_backward','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_NATIVE_BACKWARD12'else 1
if __name__=='__main__':raise SystemExit(main())
