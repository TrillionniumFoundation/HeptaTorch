#!/usr/bin/env python3
"""Prepare-only full raw controller inverses and all17 lawful literal cases. No Torch import."""
import argparse, ast, hashlib, json, math, os, pathlib, resource, signal, struct, time
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def body(t,name):
    p=ast.parse(t); n=next(x for x in p.body if isinstance(x,ast.FunctionDef) and x.name==name)
    return ''.join(t.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def main():
    a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--directory',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);q=a.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('15s static preflight')));signal.setitimer(signal.ITIMER_REAL,15)
    st=time.monotonic();cpu=time.process_time();b=q.directory
    request_raw=(b/'controls/REQUEST_F64_ADAGRAD17.v1.json').read_bytes();r=json.loads(request_raw)
    need(r['cohort']==dict(cases=17,stages=153) and r['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'complete original numerical population and limits')
    inputs=[]
    for row in r['control_inputs']:
        p=pathlib.Path(row['path']);need(p.is_file() and not p.is_symlink(),'regular exact reference control');raw=p.read_bytes();need(pin(raw)==row['content'],'complete original bytes '+str(p));inputs.append(dict(path=str(p),content=pin(raw)))
    rel=json.loads((b/'controls/FULL_CONTROL_RELATIONS.json').read_bytes());relations=[]
    names={'scenario':'ADAGRAD_F64_SCENARIO.py','worker':'CHECK_REFERENCE_ADAGRAD_F64_17.py','launcher':'RUN_REFERENCE_ONCE.py'}
    for part in rel['relations']:
        before,after=part['before'],part['after'];need(pin(before.encode())==part['before_pin'] and pin(after.encode())==part['after_pin'],'full raw input pins')
        x=before
        for e in part['edits']:need(x.count(e['before'])==1,'unique original edit');x=x.replace(e['before'],e['after'],1)
        need(x==after,'complete forward source relation')
        for e in part['edits'][::-1]:need(x.count(e['after'])==1,'unique reverse edit');x=x.replace(e['after'],e['before'],1)
        need(x==before,'complete inverse source relation')
        actual=(b/'controls'/names[part['role']]).read_bytes();need(actual==after.encode(),'actual executed new controller')
        ast.parse(before);ast.parse(after);compile(after,names[part['role']],'exec')
        relations.append(dict(role=part['role'],before=part['before_pin'],after=part['after_pin'],edits=len(part['edits'])))
    parts={x['role']:x for x in rel['relations']}
    need(body(parts['worker']['before'],'site_audit')==body(parts['worker']['after'],'site_audit'),'both full15400 site audits unchanged')
    oldrun=body(parts['scenario']['before'],'run_case')
    newrun=body(parts['scenario']['after'],'run_case')
    gate=next(x for x in parts['scenario']['edits'] if x['role']=='frozen_lowrank_f64_admission')
    need(oldrun.replace(gate['before'],gate['after'])==newrun,'complete original nine-stage algorithm except declared dtype/rank gate')
    for name in ('need','outcome','state_snapshot'):need(body(parts['scenario']['before'],name)==body(parts['scenario']['after'],name),'original observation/operation function '+name)
    for role in ('supervisor','common'):
        name='PROC_EXIT_PIPE_SUPERVISOR.v3.py' if role=='supervisor' else 'SUM_COMMON.py'
        want=rel['unchanged'][role];need(pin((b/'controls'/name).read_bytes())==dict(bytes=want['bytes'],sha256=want['sha256'],git_blob_sha=want['sha']),'complete unchanged resource helper')
    plan=json.loads((b/'controls/PLAN_F64_ADAGRAD17.json').read_bytes())
    need(plan['expected_cases']==17 and plan['expected_stages']==153 and len(plan['cases'])==17,'all frozen cases')
    cases=[]
    for i,c in enumerate(plan['cases']):
        need(c['case']==i and c['default_scalar_dtype'] in ('F32','F64'),'ordered scalar dtype population')
        for p in c['parameters']:
            shape=p['shape'];need(p['dtype_code']==4 and len(shape)<=4 and all(type(n)is int and n>=0 for n in shape),'ordinary shape/domain')
            for words,stepkey,offsetkey in ((p['parameter_storage_bits'],'pstrides','storage_offset'),(p['gradient1_storage_bits'],'gstrides','gradient_storage_offset'),(p['gradient2_storage_bits'],'gstrides','gradient_storage_offset')):
                need(len(p[stepkey])==len(shape) and all(type(n)is int and n>=0 for n in p[stepkey]),'ordinary nonnegative strides')
                off=p[offsetkey];need(type(off)is int and off>=0,'ordinary storage offset')
                need(all(type(n)is int and 0<=n<2**64 for n in words),'exact full64 literal words')
                raw=struct.pack('<'+'Q'*len(words),*words);need(all(math.isfinite(x) for x in struct.unpack('<'+'d'*len(words),raw)),'finite fixed lawful literals')
                count=math.prod(shape)
                if count:need(off+sum((n-1)*s for n,s in zip(shape,p[stepkey]))<len(words),'complete ordinary storage extent')
                else:need(off<=len(words),'empty extent')
        need(all(g['parameters'] and all(type(n)is int and 0<=n<len(c['parameters']) for n in g['parameters']) for g in c['groups']),'ordinary parameter group identities')
        need(c['constructor']['foreach'] is False and c['constructor']['fused'] is False and c['constructor']['differentiable'] is False,'declared scalar optimizer execution')
        cases.append(dict(case=i,name=c['name'],parameter_shapes=[x['shape'] for x in c['parameters']],default_scalar_dtype=c['default_scalar_dtype'],duplicate_occurrences=sum(len(g['parameters']) for g in c['groups'])-len(c['parameters'])))
    need(not pathlib.Path(r['output']).exists() and not pathlib.Path(r['persistent_report']).exists() and not (b/'process-v1').exists(),'reference identity unstarted')
    wall=time.monotonic()-st;actualcpu=time.process_time()-cpu;need(wall<=15 and actualcpu<=10,'static preflight actual budget')
    out=dict(status='PASS_COMPLETE_F64_ADAGRAD_REFERENCE_PREPARATION',relations=relations,inputs=inputs,cases=cases,request=pin(request_raw),common_and_supervisor_byte_identical=True,site_audit_body_byte_identical=True,all_original_nine_stages_preserved=True,compiler_executed=False,Torch_executed=False,HIA_VM_executed=False,native_executed=False,CPU_seconds=actualcpu,wall_seconds=wall)
    q.output.parent.mkdir(parents=True,exist_ok=True)
    with q.output.open('xb') as f:f.write(enc(out))
    print(json.dumps(dict(status=out['status'],report=pin(q.output.read_bytes()),CPU_seconds=actualcpu,wall_seconds=wall)),flush=True)
if __name__=='__main__': main()
