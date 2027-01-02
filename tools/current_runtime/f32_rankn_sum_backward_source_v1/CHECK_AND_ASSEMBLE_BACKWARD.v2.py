#!/usr/bin/env python3
"""Check exact full-body inverses, original typed SSA, and complete unit imports."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

PARENT={'bytes':16319537,'sha256':'a79df63b3cced8f984d7b64284a66887917775521b783c0f1b6b2e82b547358a'}
PATCH={'bytes':130094,'sha256':'449fd3dc71b4b7a93c7385e024f6ab61d9bf802a772802d84bb2304670476f09'}
OLD_CHECKER=Path(__file__).resolve().parents[1]/'CHECK_AND_ASSEMBLE.v2.py'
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
    runtime=(package/(ROOT+'runtime.hepta')).read_bytes();need(pin(runtime)==PARENT,'whole a79 source')
    fs=functions(runtime);need(len(fs)==4693,'parent4693')
    need({k:patch['parent_runtime'][k]for k in PARENT}==PARENT,'declared parent')
    changed=patch['changed'];added=patch['new_functions']
    need([c['name']for c in changed]==['normalization_cast_maybe_direct_r46_v1','command'],'two scoped original changes')
    need(len(added)==13 and len({a['name']for a in added})==13,'thirteen complete new functions')
    newtexts=[a['body']for a in added];newnames=[a['name']for a in added]
    need(not set(newnames)&set(fs),'strict additive names')
    for c in changed:
        need(fs[c['name']]==c['before'],'exact old body '+c['name'])
        need(replay(c['before'],c['edits'])==c['after'],'whole changed body inverse')
        need(c['before'].splitlines()[0]==c['after'].splitlines()[0],'old ABI preserved')
    original_call='"function":"sum32_rankn_command_v1"'
    replacement_call='"function":"sum32_rankn_command_v2"'
    need(changed[1]['before'].count(original_call)==1 and changed[1]['before'].replace(original_call,replacement_call)==changed[1]['after'],'one command callee only')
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
    need(headers(newruntime)==headers(runtime)+[x.splitlines()[0].encode()for x in newtexts],'all4693 original ABI/order preserved')
    heads={name(h):h for h in headers(newruntime)}
    units={p.stem:p.read_bytes()for p in (package/(ROOT+'units')).glob('*.hepta')}
    need(len(units)==64,'all64 original units')
    touched=sorted({c['unit']for c in changed}|{a['unit']for a in added})
    need(touched==['layernorm_interface_r46_v1','normalization_cast_high_r46_v1','scan3920v1_28'],'exact three units')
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
        if unit=='scan3920v1_28':
            olddecl=re.sub(rb'entry\(\w+\)$',b'external()',heads['sum32_rankn_command_v1'])+b'\n'
            need(after.count(olddecl)==1 and b'"function":"sum32_rankn_command_v1"'not in after,'replace unused exact original import')
            after=after.replace(olddecl,b'');removed.append(olddecl.decode())
        available={name(h)for h in headers(after)}
        calls={x.decode()for x in re.findall(rb'"function":"([^"]+)"',after)}
        missing=sorted(calls-available);need(set(missing)<=set(heads),'all callees defined in aggregate')
        declarations=b''.join(re.sub(rb'entry\(\w+\)$',b'external()',heads[n])+b'\n'for n in missing)
        after=after.replace(newexp,newexp+declarations)
        need(len(headers(after))<=256,'original declaration cap '+unit)
        need(len(after)<=1048576 and after.count(b' = ')<=8192 and len(re.findall(rb'^block ',after,re.M))<=2560,'original whole-unit limits '+unit)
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
    need(set(aggregate_definitions)==set(heads),'all4706 aggregate definitions exactly partitioned')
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
    start=time.monotonic();cpu=time.process_time();report={'schema':'heptatorch.rankn-sum-backward.static-source.v1','status':'FAIL','VM_executed':False,'native_executed':False,'Torch_executed':False,'full113_gate_executed':False}
    try:
        need(os.nice(0)==19,'nice19');resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15)
        pb=a.patch.read_bytes();need(pin(pb)==PATCH,'whole patch');patch=json.loads(pb)
        cb=OLD_CHECKER.read_bytes();need(pin(cb)==OLD_CHECKER_PIN,'whole original typed checker');C=module(cb,OLD_CHECKER,'_old_rankn_checker')
        vb=C.VM.read_bytes();need(pin(vb)==C.VM_PIN,'original7092 parser');V=module(vb,C.VM,'_original_parser')
        value=assemble(a.package,patch)
        checked=C.check_functions(value['new_texts']+[patch['changed'][0]['after']],headers(value['runtime']),V)
        put(a.output/'NEW_RUNTIME.hepta',value['runtime'])
        for path,raw in value['units'].items():put(a.output/Path(path).name,raw)
        relation={'schema':'heptatorch.rankn-sum-backward.whole-runtime-unit-inverses.v1','patch':patch,'runtime_before':PARENT,'runtime_after':pin(value['runtime']),'counts':value['counts'],
                  'unit_relation':value['unit_relation'],'unit_counts':value['unit_counts'],'complete_unit_dependencies':value['complete_unit_dependencies'],'old4693_ABI_exact':True,'old4691_complete_functions_unchanged':True,'old_forward_v1_all11_bodies_unchanged':True}
        rb=enc(relation);put(a.output/'COMPLETE_ASSEMBLY_RELATION.json',rb)
        need(a.patch.read_bytes()==pb and OLD_CHECKER.read_bytes()==cb and C.VM.read_bytes()==vb,'all original control final whole reads')
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original source resources')
        report.update(status='PASS_ORIGINAL_PARSER_TYPED_SSA_WHOLE_SOURCE_INVERSES_ONLY',runtime=pin(value['runtime']),source_counts=value['counts'],functions=checked,unit_counts={u:value['unit_counts'][u]for u in value['unit_relation']},complete_relation=pin(rb),CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report))}),flush=True)

if __name__=='__main__':main()
