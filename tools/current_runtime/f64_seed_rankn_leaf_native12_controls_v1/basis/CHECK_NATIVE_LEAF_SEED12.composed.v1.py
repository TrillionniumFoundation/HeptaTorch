#!/usr/bin/env python3
"""One new public F32 rank-N direct-leaf seed cohort against the frozen Torch12."""
import argparse,hashlib,importlib.util,json,os,struct,sys,time,traceback
from pathlib import Path
SOURCE=(16382745, 'df39348008989a582657798391deb646e43caa846d3a1afe6f9f091b9efd864f')
PROFILE=(23819, 'efeb69fb85245800945dbad721d739262b27fee26ab1f939fee193e098632120')
COUNTS={'blocks': 45665, 'functions': 4711, 'instructions': 216919, 'units_planned': 64}
IMPORTED_CALLS=27757
REFERENCE=(291101, '9d3f0f8af70bd8c1f03d695c2e432ff5756d5d7d9164cad44e65539a0e1d53cf')
PLAN=(30718, '439a97ad629aa107a442ef55fedfca743e19572f8eaaf621f48cfecaef8c273e')
CLIENT=(3088, 'e050b2a1fc03469c7185cd9ac6d3db2865d8c9b7e65efdcbe3b9cdc4b177330b')

def load(q,name):
    rows=[x for x in q['control_inputs']if Path(x['path']).name==name]
    assert len(rows)==1
    row=rows[0];p=Path(row['path']);raw=p.read_bytes()
    assert len(raw)==row['content']['bytes']and hashlib.sha256(raw).hexdigest()==row['content']['sha256']
    sp=importlib.util.spec_from_file_location('rankn_leaf_seed_native_'+name.replace('.','_'),p)
    m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m

def content_pair(row):return row['bytes'],row['sha256']

def audit_wire(C,P,path,row,spec,image):
    result=P.audit_trace(path)
    qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01')
    rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01')
    C.need(len(qs)==len(rs),'complete same request/response frame population')
    audits=[];backs=[];clears=[]
    for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
        C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete request envelope')
        count=struct.unpack_from('<Q',q,8)[0]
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
            if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
            if op==92:clears.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
            C.need(op!=63328,'no sum operation in independent direct-leaf contract')
        C.need(at==len(r),'complete reply payload EOF')
    C.need(len(backs)==2 and len(clears)==1 and len(audits)==4,'two backwards, one clear, four public53')
    for b in backs:
        C.need(b['words']==[57,row['input_handle'],row['seed_handle'],0,0,0,0,0]
            and b['value']==1 and b['payload']==C.pin(b''),'exact original full direct-leaf backward frame')
    clear=clears[0]
    C.need(clear['words']==[92,row['input_handle'],0,0,0,0,0,0]
        and clear['value']==1 and clear['payload']==C.pin(b''),'exact public gradient clear')
    C.need(backs[0]['frame']<backs[1]['frame']<clear['frame'],'public operation ordering')
    for interval,frame in zip(row['public53'],audits):
        C.need(interval['before']<frame<=interval['after'],'real53 in exact observed interval');interval['actual_frame']=frame
        for k in range(frame,interval['after']):
            q=qs[k][0]
            C.need(struct.unpack_from('<Q',q,8)[0]==1 and struct.unpack_from('<Q',q,32)[0]==96 and struct.unpack_from('<Q',q,48)[0]==2,'only original trailing read-only graph probe')
    transport=json.loads((path/'transport.json').read_bytes())
    expected={'bytes':image['bytes'],'sha256':image['sha256']}
    C.need(transport['binary_before']==transport['binary_after']==expected and transport['automatic_request_retry']is False,'same exact native image and no retry')
    result.update(actual_public53=audits,actual_backward=backs,actual_gradient_clear=clear)
    return result

def run_case(C,P,h,spec,want,out,deadline,report):
    row=dict(case=spec['case'],spec=spec,status='FAIL',stages=[],comparisons=[],public53=[],native_process_started=False)
    report['cases'].append(row);session=None;finish=False;exc=None;starting=P.children();retained=[]
    trace=out/('case-%02d'%spec['case']);image=report['image_content']
    try:
        C.guard(deadline);raw=bytes.fromhex(spec['storage_hex']);seed_raw=bytes.fromhex(spec['seed_storage_hex'])
        C.need(C.pin(raw)==spec['storage_pin']and C.pin(seed_raw)==spec['seed_storage_pin'],'complete fixed storage bytes')
        session=h.TensorSession(report['image_path'],expected_sha256=image['sha256'],trace_directory=trace,timeout=min(15,deadline-time.monotonic()))
        row['native_process_started']=True;report['native_HIA_executed']=True
        identity=P.process_identity(session.native.pid)
        C.need(identity and identity['ppid']==os.getpid()and identity['pgrp']==identity['session']==identity['pid'],'owned new native process')
        row['native_process']=identity
        with(out/'NATIVE_CHILDREN.jsonl').open('a')as f:f.write(json.dumps(identity,sort_keys=True)+'\n');f.flush()
        base=session.from_bytes(raw,spec['base_shape'],dtype=h.float32,requires_grad=False)
        x=base.as_strided(spec['shape'],spec['strides'],spec['storage_offset']).detach().requires_grad_(True)
        dtype=h.float32 if spec['seed_dtype']==0 else h.float64
        seed_base=session.from_bytes(seed_raw,spec['seed_base_shape'],dtype=dtype,requires_grad=False)
        seed=seed_base.as_strided(spec['shape'],spec['seed_strides'],spec['seed_storage_offset'])
        C.need(x.is_leaf and x.requires_grad and not seed.requires_grad,'ordinary differentiable leaf and untracked real seed')
        retained.extend([base,x,seed_base,seed])
        row['input_handle']=session._handle(x);row['seed_handle']=session._handle(seed)
        def observe(label):
            C.guard(deadline);gradient=x.grad
            if gradient is not None:retained.append(gradient)
            value=dict(label=label,base=C.snapshot(None,base,True,base),input=C.snapshot(None,x,True,base),
                gradient=C.snapshot(None,gradient,True),seed_base=C.snapshot(None,seed_base,True,seed_base),
                seed=C.snapshot(None,seed,True,seed_base),input_is_leaf=x.is_leaf,
                input_and_base_share_storage=x.metadata().storage_id==base.metadata().storage_id,
                seed_is_leaf=seed.is_leaf,seed_and_base_share_storage=seed.metadata().storage_id==seed_base.metadata().storage_id,
                input_grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__)
            row['stages'].append(value);index=len(row['stages'])-1
            C.need(index<len(want['stages']),'no extra reference phase')
            row['comparisons'].append(dict(label=label,differences=C.differences(value,want['stages'][index])))
            before=session.native._completed;reply=session.native.command(53);after=session.native._completed
            C.need(reply.value==1 and reply.payload==b'','real successful public53')
            row['public53'].append(dict(label=label,before=before,after=after))
        observe('initial')
        x.backward(seed);observe('backward_first')
        x.backward(seed);observe('backward_second')
        x.grad=None;observe('gradient_cleared')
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
    report=dict(schema='heptatorch.f32-rankn-leaf-seed-cast.actual-native.v1',status='FAIL',cases=[],
        Torch_executed=False,native_HIA_executed=False,source_VM_executed=False,
        ordinary_public_API_only=True,damaged_Owner_or_malformed_wire_tests=False,
        aggregate_cgroup_qualification=False,whole_Owner_qualification=False,limits=C.LIMITS)
    bound=[];P=None
    try:
        C.need(q['schema']=='heptatorch.f32-rankn-leaf-seed-cast.native-request.v1'and q['kind']=='candidate-native'
            and q['limits']==C.LIMITS and q['cohort']==dict(cases=12,stages=48),'exact finite native role and original resources')
        bound=[C.binding(a.request),C.binding(Path(q['worker']['path']),q['worker']['content'])]
        bound += [C.binding(Path(r['path']),r['content'])for r in q['control_inputs']]
        for key,identity in [('plan',PLAN),('reference',REFERENCE),('client_manifest',CLIENT)]:
            C.need(content_pair(q[key]['content'])==identity and q[key]in q['control_inputs'],'whole immutable observation input')
        for key in('machine','image_binding'):
            C.need(q[key]in q['control_inputs'],'complete native qualification report binding')
        plan=json.loads(Path(q['plan']['path']).read_bytes())
        C.need(plan['schema']=='heptatorch.f32-rankn-leaf-seed-cast.plan12.v1'
            and len(plan['cases'])==12 and[x['case']for x in plan['cases']]==list(range(12)),'all twelve fixed cases')
        C.need(all(x['dtype']==0 and x['seed_dtype']in(0,4)and 5<=len(x['shape'])<=64 and x['operation']=='leaf_backward'for x in plan['cases']),'declared F32 rank5..64 leaf and same-shape real seed')
        reference=json.loads(Path(q['reference']['path']).read_bytes())
        C.need(reference['status']=='PASS_COMPLETE_FIXED_TORCH_LEAF_SEED12'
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
        report['status']='PASS_COMPLETE_NATIVE_LEAF_SEED12'if report['completed_cases']==report['passed_cases']==12 and report['completed_stages']==48 else'FAIL_COMPLETE_NATIVE_LEAF_SEED12'
    except BaseException as e:
        report['failure']=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
    finally:
        C.finish(report,start)
        if P is not None:
            report['final_children']=P.children()
            if report['final_children']:report['status']='FAIL_REMAINING_NATIVE_CHILDREN'
        rb=C.enc(report);C.put(out/'REPORT.json',rb);C.put(Path(q['persistent_report']),rb)
        print(json.dumps({k:report.get(k)for k in('status','completed_cases','passed_cases','completed_stages','frames','actual_public53','actual_backward','differences','aggregate_CPU_seconds','wall_seconds','failure')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE_NATIVE_LEAF_SEED12'else 1
if __name__=='__main__':raise SystemExit(main())
