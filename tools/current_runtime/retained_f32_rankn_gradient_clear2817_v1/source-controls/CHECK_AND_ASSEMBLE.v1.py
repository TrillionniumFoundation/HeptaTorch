#!/usr/bin/env python3
"""Check exact full-body inverses, original typed SSA, and complete unit imports."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

PARENT={"bytes":16436242,"sha256":"5ef112b32379cd9759ae1600349c73cae79a4a74c411e75e2d8bfec1a54a8ee6"}
PATCH={"bytes":73900,"sha256":"e129d95a543e70f3ed15bf85d548d66536c2c21eb0786b0396728d0b2b210407"}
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
    runtime=(package/(ROOT+'runtime.hepta')).read_bytes();need(pin(runtime)==PARENT,'whole fixed5ef source with original940 and clone public graph repair')
    fs=functions(runtime);need(len(fs)==4727,'parent4727')
    need({k:patch['parent_runtime'][k]for k in PARENT}==PARENT,'declared parent')
    changed=patch['changed'];added=patch['new_functions']
    need([c['name']for c in changed]==['gradient_object_command','gradient_assign'],'two exact original clear dispatch bodies')
    need(added==[],'no new function or public ABI')
    newtexts=[a['body']for a in added];newnames=[a['name']for a in added]
    need(not set(newnames)&set(fs),'strict additive names')
    for c in changed:
        need(fs[c['name']]==c['before'],'exact old body '+c['name'])
        need(replay(c['before'],c['edits'])==c['after'],'whole changed body inverse')
        need(c['before'].splitlines()[0]==c['after'].splitlines()[0],'old ABI preserved')
    need(patch['complete_body_derivations']==[],'no new clone or alternate implementation')
    need(all(len(c['edits'])==2 and c['edits'][1]['before']=='end\n' for c in changed),'one exact old edge and appended blocks per changed body')
    expected_edges=[{"before":"  branch v184 b14(v172,v173,v175,v176,v177,v178,v179,v180) b15(v172,v173,v175,v176,v177,v179,v180)\n","after":"  branch v184 r70_retained_clear_select(v172,v173,v175,v176,v177,v178,v179,v180) b15(v172,v173,v175,v176,v177,v179,v180)\n"},{"before":"  branch r41_selected r41_gradient_none_target(r41_s,r41_node,r41_gradient) start(r41_s,r41_node,r41_gradient)\n","after":"  branch r41_selected r41_gradient_none_target(r41_s,r41_node,r41_gradient) r70_f32_clear_select(r41_s,r41_node,r41_gradient,r41_pointer,r41_rank,r41_dtype)\n"}]
    expected_calls=[["rankn_previous_public_node","dptr","getw","tensor_dtype","getw","stridedretain60025_target_valid","retained_enabled","getw","gradient_assign"],["r43_local_getw_scan3920v1_17"]]
    expected_block_counts=[6,2]
    for i,c in enumerate(changed):
        need(c['edits'][0]==expected_edges[i],'exact original dispatch edge')
        added_tail=c['edits'][1]['after']
        need(added_tail.endswith('end\n') and added_tail.count('\nend\n')==1,'one appended tail terminator')
        need(len(re.findall(r'^block ',added_tail,re.M))==expected_block_counts[i],'exact appended block population')
        old_blocks=set(re.findall(r'^block (\w+)\(',c['before'],re.M))
        added_blocks=set(re.findall(r'^block (\w+)\(',added_tail,re.M))
        need(not old_blocks&added_blocks,'new local blocks distinct')
        need(re.findall(r'"function":"([^"]+)"',c['after'])==re.findall(r'"function":"([^"]+)"',c['before'])+expected_calls[i],'original ordered calls retained plus exact appended calls')
    need(patch['scope']['public_opcode']==92 and patch['scope']['public_gradient_handle']==0 and patch['scope']['dtype']==0 and patch['scope']['raw_kind']==44 and patch['scope']['rank_minimum']==5 and patch['scope']['rank_maximum']==64,'fixed public F32 retained view None scope')
    newruntime=runtime
    for c in changed:
        before=c['before'].encode();after=c['after'].encode();need(newruntime.count(before)==1,'whole unique old body');newruntime=newruntime.replace(before,after)
    tail=''.join(newtexts).encode();newruntime+=tail
    reverse=newruntime[:-len(tail)] if tail else newruntime
    for c in reversed(changed):reverse=reverse.replace(c['after'].encode(),c['before'].encode())
    need(reverse==runtime,'entire runtime inverse')
    need(headers(newruntime)==headers(runtime)+[x.splitlines()[0].encode()for x in newtexts],'all4727 original ABI/order preserved')
    newfs=functions(newruntime)
    need(set(newfs)==set(fs),'no new or removed aggregate function')
    need(all(newfs[n]==body for n,body in fs.items()if n not in {c['name']for c in changed}),'all4725 unmodified complete functions')
    heads={name(h):h for h in headers(newruntime)}
    units={p.stem:p.read_bytes()for p in (package/(ROOT+'units')).glob('*.hepta')}
    need(len(units)==64,'all64 original units')
    for n,row in patch['exact_unchanged_providers'].items():
        need(fs[n]==row['body'] and pin(row['body'].encode())==row['content'],'complete exact provider '+n)
    need(patch['relocated_original_functions']==patch['relocated_unchanged_functions']==[],'no original function relocation')
    placed=list(changed)
    need(all(c['original_unit']==c['unit']for c in placed),'all original functions remain in original units')
    touched=sorted({c['original_unit']for c in placed}|{c['unit']for c in placed}|{a['unit']for a in added})
    need(touched==['scan3920v1_17','scan3920v1_28'],'exact two original source units')
    result={};relations={}
    for unit in touched:
        before=units[unit];after=before;unit_edits=[]
        def splice(offset,old,new):
            nonlocal after
            need(after[offset:offset+len(old)]==old,'exact complete unit slice')
            unit_edits.append({'offset':offset,'before':old.decode(),'after':new.decode()})
            after=after[:offset]+new+after[offset+len(old):]
        def exact(old,new):
            need(after.count(old)==1,'unique complete unit edit')
            splice(after.index(old),old,new)
        oldexport=re.findall(rb'^exports\([^\n]*\)\n',before,re.M)
        need(len(oldexport)==1,'one old export list')
        oldexp=oldexport[0];oldnames=oldexp[len(b'exports('):-2].decode().split(',')
        removed_definitions=[];moved_in=[]
        for c in placed:
            if c['original_unit']==unit:
                if c['unit']==unit:exact(c['before'].encode(),c['after'].encode())
                else:
                    exact(c['before'].encode(),b'');need(oldnames.count(c['name'])==1,'unique moved export')
                    oldnames.remove(c['name']);removed_definitions.append(c['name'])
            elif c['unit']==unit:moved_in.append(c)
        local_added=[x for x in added if x['unit']==unit]
        appended_names=[x['name']for x in moved_in]+[x['name']for x in local_added]
        need(not set(appended_names)&set(oldnames),'new local export collision')
        newexp=b'exports('+','.join(oldnames+appended_names).encode()+b')\n'
        exact(oldexp,newexp)
        removed=[]
        for n in appended_names:
            declarations=[h+b'\n'for h in headers(after)if name(h)==n and b'external()'in h]
            need(len(declarations)<=1,'at most one moved original import')
            for declaration in declarations:exact(declaration,b'');removed.append(declaration.decode())
        local_tail=''.join(x['after']for x in moved_in).encode()+''.join(x['body']for x in local_added).encode()
        if local_tail:splice(len(after),b'',local_tail)
        available={name(h)for h in headers(after)}
        calls={x.decode()for x in re.findall(rb'"function":"([^"]+)"',after)}
        missing=sorted(calls-available);need(set(missing)<=set(heads),'all callees defined in aggregate')
        declarations=b''.join(re.sub(rb'entry\(\w+\)$',b'external()',heads[n])+b'\n'for n in missing)
        need(declarations==b'' and removed==[] and newexp==oldexp,'all original import/export declarations unchanged')
        if declarations:exact(newexp,newexp+declarations)
        need(len(headers(after))<=256,'original declaration cap '+unit)
        need(len(after)<=1048576 and after.count(b' = ')<=8192 and len(re.findall(rb'^block ',after,re.M))<=2560,'original whole-unit limits '+unit)
        reverse_unit=after
        for e in reversed(unit_edits):
            offset=e['offset'];old=e['before'].encode();new=e['after'].encode()
            need(reverse_unit[offset:offset+len(new)]==new,'exact inverse complete unit slice')
            reverse_unit=reverse_unit[:offset]+old+reverse_unit[offset+len(new):]
        need(reverse_unit==before,'complete source-unit inverse')
        result[ROOT+'units/'+unit+'.hepta']=after;units[unit]=after
        relations[unit]={'before':before.decode(),'after':after.decode(),'old_exports':oldexp.decode(),'new_exports':newexp.decode(),'added_externals':declarations.decode(),'removed_externals':removed,'added_functions':[x['name']for x in local_added],
                         'moved_in':[x['name']for x in moved_in],'moved_out':removed_definitions,'complete_edits':unit_edits,'before_content':pin(before),'after_content':pin(after)}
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
    need(set(aggregate_definitions)==set(heads),'all4727 aggregate definitions exactly partitioned')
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
    start=time.monotonic();cpu=time.process_time();report={'schema':'heptatorch.retained-f32-rankn-view-clear.static-source.v1','status':'FAIL','VM_executed':False,'native_executed':False,'Torch_executed':False,'full113_gate_executed':False}
    try:
        need(os.nice(0)==19,'nice19');resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('original15wall')));signal.alarm(15)
        pb=a.patch.read_bytes();need(pin(pb)==PATCH,'whole patch');patch=json.loads(pb)
        cb=OLD_CHECKER.read_bytes();need(pin(cb)==OLD_CHECKER_PIN,'whole original typed checker');C=module(cb,OLD_CHECKER,'_old_rankn_checker')
        vb=ORIGINAL_VM.read_bytes();need(pin(vb)==C.VM_PIN,'original7092 parser');V=module(vb,ORIGINAL_VM,'_original_parser')
        value=assemble(a.package,patch)
        checked=C.check_functions(value['new_texts']+[c['after']for c in patch['changed']],headers(value['runtime']),V)
        put(a.output/'NEW_RUNTIME.hepta',value['runtime'])
        for path,raw in value['units'].items():put(a.output/Path(path).name,raw)
        relation={'schema':'heptatorch.retained-f32-rankn-view-clear.whole-runtime-unit-inverses.v1','patch':patch,'runtime_before':PARENT,'runtime_after':pin(value['runtime']),'counts':value['counts'],
                  'unit_relation':value['unit_relation'],'unit_counts':value['unit_counts'],'complete_unit_dependencies':value['complete_unit_dependencies'],'old4727_ABI_exact':True,'old4725_complete_functions_unchanged':True,'old_shared_validator_unbind_and_numeric_functions_unchanged':True}
        rb=enc(relation);put(a.output/'COMPLETE_ASSEMBLY_RELATION.json',rb)
        need(a.patch.read_bytes()==pb and OLD_CHECKER.read_bytes()==cb and ORIGINAL_VM.read_bytes()==vb,'all original control final whole reads')
        used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original source resources')
        report.update(status='PASS_ORIGINAL_PARSER_TYPED_SSA_WHOLE_SOURCE_INVERSES_ONLY',runtime=pin(value['runtime']),source_counts=value['counts'],functions=checked,unit_counts={u:value['unit_counts'][u]for u in value['unit_relation']},complete_relation=pin(rb),CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report))}),flush=True)

if __name__=='__main__':main()
