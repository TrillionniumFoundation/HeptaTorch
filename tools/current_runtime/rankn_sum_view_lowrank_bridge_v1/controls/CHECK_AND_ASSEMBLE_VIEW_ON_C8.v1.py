#!/usr/bin/env python3
"""Check exact full-body inverses, original typed SSA, and complete unit imports."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

PARENT={'bytes':16383943,'sha256':'c8e33ae470b9c0848c16416653b07fe820eb89e93fdd1cb34fdff1d8bfb24dd1'}
PATCH={'bytes':46333,'sha256':'ef4a8caceffef6bf202d23254db5f574e940f3356b087cce8804fb847d04d73e'}
OLD_CHECKER=Path(__file__).resolve().parent/'ORIGINAL_TYPED_CHECKER.py'
ORIGINAL_VM=Path(__file__).resolve().parent/'ORIGINAL_SOURCE_VM.py'
OLD_CHECKER_PIN={'bytes':12285,'sha256':'ebc5018a0b393d1999969973de9b2cfdccc1e0380ca79420a39726be9458a22c'}
ROOT='source82/tools/current_runtime/source/'

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:need(f.write(raw)==len(raw),'exclusive whole write');f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,'whole output readback')
def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m
def functions(raw):
    s=raw.decode();ms=list(re.finditer(r'^fn (\w+)\(',s,re.M))
    return {m[1]:s[m.start():ms[i+1].start() if i+1<len(ms) else len(s)].strip()+'\n' for i,m in enumerate(ms)}
def headers(raw):return re.findall(rb'^fn [^\n]+',raw,re.M)
def name(header):return re.match(rb'fn (\w+)\(',header)[1].decode()
def replay(before,edits):
    after=before
    for e in edits:
        need(after.count(e['before'])==e.get('count',1),'declared exact edit count')
        after=after.replace(e['before'],e['after'])
    reverse=after
    for e in reversed(edits):
        need(reverse.count(e['after'])==e.get('count',1),'reverse exact edit count')
        reverse=reverse.replace(e['after'],e['before'])
    need(reverse==before,'whole inverse')
    return after

def assemble(package,patch):
    runtime=(package/(ROOT+'runtime.hepta')).read_bytes();need(pin(runtime)==PARENT,'whole C8 source with cast-layout repair')
    fs=functions(runtime);need(len(fs)==4711,'parent4711')
    need({k:patch['parent_runtime'][k]for k in PARENT}==PARENT,'declared parent')
    changed=patch['changed'];added=patch['new_functions']
    need([c['name']for c in changed]==['sum32_rankn_backward_v2'],'one new-sum scoped original callee')
    need(len(added)==4 and len({a['name']for a in added})==4,'four complete private functions')
    newtexts=[a['body']for a in added];newnames=[a['name']for a in added]
    need(not set(newnames)&set(fs),'strict additive names')
    for c in changed:
        need(fs[c['name']]==c['before'],'exact old body '+c['name'])
        need(replay(c['before'],c['edits'])==c['after'],'whole changed body inverse')
        need(c['before'].splitlines()[0]==c['after'].splitlines()[0],'old ABI preserved')
    original_call='"function":"stridedretain60025_backward"'
    replacement_call='"function":"sum32_rankn_view_backward_v3"'
    need(changed[0]['before'].count(original_call)==1 and changed[0]['before'].replace(original_call,replacement_call)==changed[0]['after'],'one sum view callee only')
    byname={a['name']:a for a in added}
    for a in added:
        need(re.match(r'fn (\w+)\(',a['body'])[1]==a['name'],'matching new name')
        need({k:a['content'][k]for k in ('bytes','sha256')}==pin(a['body'].encode()),'new complete content pin')
    for d in patch['complete_body_derivations']:
        need(fs[d['source']]==d['before'],'full frozen source of derivation')
        if d['kind']=='complete-direct-wrapper':
            out=d['before'].replace('fn normalization_cast_direct_r46_v1(','fn sum32_rankn_direct_v2(').replace('"function":"normalization_cast_backward_r46_v1"','"function":"sum32_rankn_backward_v2"')
            need(out==d['after'],'only function/callee changes to original cleanup wrapper')
        else:need(replay(d['before'],d['edits'])==d['after'],'complete clone/forward body inverse')
        target=re.match(r'fn (\w+)\(',d['after'])[1]
        need(byname[target]['body']==d['after'],'derived complete new body is used')
    newruntime=runtime
    for c in changed:
        before=c['before'].encode();after=c['after'].encode();need(newruntime.count(before)==1,'whole unique old body');newruntime=newruntime.replace(before,after)
    tail=''.join(newtexts).encode();newruntime+=tail
    reverse=newruntime[:-len(tail)]
    for c in reversed(changed):reverse=reverse.replace(c['after'].encode(),c['before'].encode())
    need(reverse==runtime,'entire runtime inverse')
    need(headers(newruntime)==headers(runtime)+[x.splitlines()[0].encode()for x in newtexts],'all4711 original ABI/order preserved')
    heads={name(h):h for h in headers(newruntime)}
    units={p.stem:p.read_bytes()for p in (package/(ROOT+'units')).glob('*.hepta')}
    need(len(units)==64,'all64 original units')
    touched=sorted({c['unit']for c in changed}|{a['unit']for a in added})
    need(touched==['normalization_cast_high_r46_v1'],'exact one unit')
    result={};relations={}
    for unit in touched:
        before=units[unit];after=before
        local_added=[a for a in added if a['unit']==unit]
        for c in changed:
            if c['unit']==unit:
                ob=c['before'].encode();nb=c['after'].encode();need(after.count(ob)==1,'old whole unit function');after=after.replace(ob,nb)
        exports=re.findall(rb'^exports\([^\n]*\)\n',after,re.M);need(len(exports)==1,'one exports')
        oldexp=exports[0];newexp=oldexp
        if local_added:
            newexp=oldexp[:-2]+b','+','.join(a['name']for a in local_added).encode()+b')\n'
            after=after.replace(oldexp,newexp)+''.join(a['body']for a in local_added).encode()
        removed=[]
        available={name(h)for h in headers(after)}
        calls={x.decode()for x in re.findall(rb'"function":"([^"]+)"',after)}
        missing=sorted(calls-available);need(set(missing)<=set(heads),'all callees defined in aggregate')
        declarations=b''.join(re.sub(rb'entry\(\w+\)$',b'external()',heads[n])+b'\n'for n in missing)
        after=after.replace(newexp,newexp+declarations)
        need(len(headers(after))<=256,'original declaration cap '+unit)
        need(len(after)<=1048576 and after.count(b' = ')<=8192 and len(re.findall(rb'^block ',after,re.M))<=2560,'original whole-unit limits '+unit)
        local_tail=''.join(a['body']for a in local_added).encode()
        reverse_unit=after[:-len(local_tail)] if local_tail else after
        need(reverse_unit.count(newexp+declarations)==1,'exact new declaration/export prefix')
        reverse_unit=reverse_unit.replace(newexp+declarations,oldexp)
        for c in reversed(changed):
            if c['unit']==unit:reverse_unit=reverse_unit.replace(c['after'].encode(),c['before'].encode())
        need(reverse_unit==before,'complete source-unit inverse')
        result[ROOT+'units/'+unit+'.hepta']=after;units[unit]=after
        relations[unit]={'before':before.decode(),'after':after.decode(),'old_exports':oldexp.decode(),'new_exports':newexp.decode(),'added_externals':declarations.decode(),'removed_externals':removed,'added_functions':[a['name']for a in local_added],
                         'before_content':pin(before),'after_content':pin(after)}
    # Check every real unit dependency and full signature, including all units
    # that remain byte-for-byte unchanged.
    definitions={};exports={};aggregate_definitions={}
    for u,raw in units.items():
        definitions[u]={name(h):h for h in headers(raw) if re.search(rb' entry\(\w+\)$',h)}
        if u not in ('rng03','owners'):
            for n,h in definitions[u].items():
                need(n not in aggregate_definitions,'unique aggregate definition')
                need(n in heads and h==heads[n],'exact aggregate definition header')
                aggregate_definitions[n]=u
        else:need(raw==(package/(ROOT+'units/'+u+'.hepta')).read_bytes(),'whole primitive/Owner unit unchanged')
        listed=re.findall(rb'^exports\(([^\n]*)\)\n',raw,re.M)
        need(len(listed)==1,'one real unit export list')
        for n in listed[0].decode().split(','):
            need(n in definitions[u] and n not in exports,'unique exported provider')
            exports[n]=(u,definitions[u][n])
    need(set(aggregate_definitions)==set(heads),'all4715 aggregate definitions exactly partitioned')
    def abi(h):
        m=re.fullmatch(rb'fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) (?:entry\(\w+\)|external\(\))',h)
        need(m is not None,'complete ABI grammar')
        return (m[1],tuple(x.split(b':')[1]for x in m[2].split(b',')if x),m[3],m[4])
    deps={};unit_counts={}
    for u,raw in units.items():
        deps[u]=set()
        for h in headers(raw):
            n=name(h)
            if b'external()'in h:
                need(n in exports,'resolved whole exported provider '+u+'/'+n)
                provider,expected=exports[n]
                need(abi(h)==abi(expected),'exact type/order/return/effect import ABI '+u+'/'+n)
                need(provider!=u,'no self import');deps[u].add(provider)
            else:need(h==definitions[u][n],'complete local definition '+u+'/'+n)
        unit_counts[u]={'declarations':len(headers(raw)),'functions':len(re.findall(rb'^fn [^\n]+ entry\(',raw,re.M)),'blocks':len(re.findall(rb'^block ',raw,re.M)),'instructions':raw.count(b' = ')}
    visiting=set();done=set()
    def visit(u):
        need(u not in visiting,'no module dependency cycle at '+u)
        if u in done:return
        visiting.add(u)
        for v in sorted(deps[u]):visit(v)
        visiting.remove(u);done.add(u)
    for u in sorted(units):visit(u)
    counts={'functions':len(heads),'blocks':len(re.findall(rb'^block ',newruntime,re.M)),'instructions':newruntime.count(b' = '),'units_planned':64}
    return {'runtime':newruntime,'units':result,'counts':counts,'new_texts':newtexts,
            'unit_relation':relations,'unit_counts':unit_counts,'complete_unit_dependencies':{u:sorted(v)for u,v in deps.items()}}

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for n in ('package','patch','output'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True)
    start=time.monotonic();cpu=time.process_time();report={'schema':'heptatorch.sum-rankn-view-to-lowrank-leaf.static-source.v1','status':'FAIL','VM_executed':False,'native_executed':False,'Torch_executed':False,'full113_gate_executed':False}
    try:
        need(os.nice(0)==19,'nice19');resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15)
        pb=a.patch.read_bytes();need(pin(pb)==PATCH,'whole patch');patch=json.loads(pb)
        cb=OLD_CHECKER.read_bytes();need(pin(cb)==OLD_CHECKER_PIN,'whole original typed checker');C=module(cb,OLD_CHECKER,'_old_rankn_checker')
        vb=ORIGINAL_VM.read_bytes();need(pin(vb)==C.VM_PIN,'original7092 parser');V=module(vb,ORIGINAL_VM,'_original_parser')
        value=assemble(a.package,patch)
        checked=C.check_functions(value['new_texts']+[patch['changed'][0]['after']],headers(value['runtime']),V)
        put(a.output/'NEW_RUNTIME.hepta',value['runtime'])
        for path,raw in value['units'].items():put(a.output/Path(path).name,raw)
        relation={'schema':'heptatorch.sum-rankn-view-to-lowrank-leaf.whole-runtime-unit-inverses.v1','patch':patch,'runtime_before':PARENT,'runtime_after':pin(value['runtime']),'counts':value['counts'],
                  'unit_relation':value['unit_relation'],'unit_counts':value['unit_counts'],'complete_unit_dependencies':value['complete_unit_dependencies'],'old4711_ABI_exact':True,'old4710_complete_functions_unchanged':True,'old_forward_and_shared_view_functions_unchanged':True}
        rb=enc(relation);put(a.output/'COMPLETE_ASSEMBLY_RELATION.json',rb)
        need(a.patch.read_bytes()==pb and OLD_CHECKER.read_bytes()==cb and ORIGINAL_VM.read_bytes()==vb,'all original control final whole reads')
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original source resources')
        report.update(status='PASS_ORIGINAL_PARSER_TYPED_SSA_WHOLE_SOURCE_INVERSES_ONLY',runtime=pin(value['runtime']),source_counts=value['counts'],functions=checked,unit_counts={u:value['unit_counts'][u]for u in value['unit_relation']},complete_relation=pin(rb),CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report))}),flush=True)

if __name__=='__main__':main()
