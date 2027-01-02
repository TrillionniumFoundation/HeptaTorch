#!/usr/bin/env python3
"""Independent full-body/typed-SSA and exact whole-unit construction check. No VM execution."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

PATCH = {'bytes': 193852, 'sha256': 'b81f1c0be30bff82695985f7fe766b3733ee9ff5b84d2fc4d93bd307f8850b19'}
RUNTIME = {'bytes':16275736,'sha256':'ccbe2dd13899c0881c685f809d6d52bdae078450aa909f34a99c65648832ae6c'}
VM = Path('/workspace/library-files/heptatorch-execution-cp175/precision/rmsprop-public-f32-v1/numeric-component-v1/controls/ORIGINAL_SOURCE_VM.py')
VM_PIN = {'bytes':7092,'sha256':'35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c'}
ROOT = 'source82/tools/current_runtime/source/'

def need(v,m):
    if not v: raise AssertionError(m)
def pin(b): return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(j): return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: need(f.write(b)==len(b),'whole write');f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'whole readback')
def functions(raw):
    s=raw.decode();m=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\(',s,re.M))
    return {x[1]:s[x.start():m[i+1].start() if i+1<len(m) else len(s)].strip()+'\n' for i,x in enumerate(m)}
def headers(raw): return re.findall(rb'^fn [^\n]+',raw,re.M)
def signature(header):
    m=re.fullmatch(r'fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\([^)]*\) (?:entry\(\w+\)|external\(\))',header)
    need(m,'complete header grammar')
    return m[1],([x.split(':')[1] for x in m[2].split(',') if x],m[3].split(',') if m[3] else [])
def original_module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m

def check_functions(texts,all_headers,parser):
    signatures=dict(signature(x.decode()) for x in all_headers)
    summaries=[]
    for raw in texts:
        f=parser.parse(raw);need(f['blocks'][f['entry']]['params']==f['params'],'function header exactly matches entry')
        names=set();edges={};calls=[];ops=0
        for label,b in f['blocks'].items():
            scope={}
            def define(n,t):
                need(n not in names,'global SSA collision '+f['name']+'/'+n);names.add(n);scope[n]=t
            def types_(xs):
                need(all(x in scope for x in xs),'block-local SSA '+f['name']+'/'+label);return [scope[x] for x in xs]
            need(len(b['params'])<=16,'original block parameter cap')
            for n,t in b['params']: define(n,t)
            for j,ins in enumerate(b['code']):
                if ins[0]!='op':
                    need(j==len(b['code'])-1,'terminator at block end')
                    if ins[0]=='ret': need(types_(ins[1])==f['returns'],'return types'); ee=[]
                    elif ins[0]=='jump': ee=[(ins[1],ins[2])]
                    else: need(ins[0]=='branch' and types_([ins[1]])==['bool'],'branch');ee=[(ins[2],ins[3]),(ins[4],ins[5])]
                    for target,args in ee: need(target in f['blocks'] and types_(args)==[t for n,t in f['blocks'][target]['params']],'complete edge types')
                    edges[label]=[n for n,a in ee];continue
                _,outputs,op,args,attrs=ins;ops+=1;tt=types_(args);ot=[t for n,t in outputs]
                if op=='call':
                    need(list(attrs)==['function'] and attrs['function'] in signatures,'exact known callee');callee=attrs['function'];calls.append(callee);need((tt,ot)==signatures[callee],'callee types '+callee)
                elif op=='const':need(not tt and ot==['u64'] and list(attrs)==['value'] and type(attrs['value']) is int and 0<=attrs['value']<2**64,'u64 constant')
                elif op=='int.cast':need(tt==ot==['u64'] and attrs=={'mode':'wrap'},'exact identity cast')
                elif op.startswith('int.'):
                    need(op in ('int.add.wrap','int.sub.wrap','int.mul.wrap','int.div.checked','int.rem.checked') and tt==['u64','u64'] and ot==['u64'] and not attrs,'u64 arithmetic')
                elif op=='bit.or':need(tt==['u64','u64'] and ot==['u64'] and not attrs,'u64 bit union')
                elif op.startswith('compare.'):need(op in ('compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge') and len(tt)==2 and tt[0]==tt[1] and ot==['bool'] and not attrs,'typed comparison')
                elif op in ('bool.and','bool.or'):need(tt==['bool','bool'] and ot==['bool'] and not attrs,'bool')
                elif op=='select':need(len(tt)==3 and tt[0]=='bool' and tt[1:]==ot*2 and not attrs,'typed select')
                else:raise AssertionError('unexpected new opcode '+op)
                for n,t in outputs: define(n,t)
            need(label in edges,'complete terminator')
        seen=set();todo=[f['entry']]
        while todo:
            x=todo.pop()
            if x not in seen:seen.add(x);todo+=edges[x]
        need(seen==set(f['blocks']),'no unreachable blocks')
        need(len(f['params'])<=16 and len(f['returns'])<=3 and len(seen)<=256 and ops<=8192,'original function limits')
        summaries.append({'name':f['name'],'content':pin(raw.encode()),'blocks':len(seen),'instructions':ops,'calls':calls,'max_block_parameters':max(len(x['params']) for x in f['blocks'].values())})
    return summaries

def assemble(package,patch):
    runtime=(package/(ROOT+'runtime.hepta')).read_bytes();need(pin(runtime)==RUNTIME,'whole ccbe source')
    fs=functions(runtime);need(len(fs)==4682,'parent population')
    need(len(patch['changed'])==1 and patch['changed'][0]['name']=='command','one original function')
    change=patch['changed'][0];before=change['before'].encode();after=change['after'].encode();need(fs['command'].encode()==before,'whole command source')
    oldcall=b'"function":"layernorm_command_r46_v1"';newcall=b'"function":"sum32_rankn_command_v1"'
    need(before.count(oldcall)==1 and before.replace(oldcall,newcall)==after and after.replace(newcall,oldcall)==before,'exact sole callee inverse')
    added=patch['new_functions'];need(len(added)==11,'eleven complete new helpers');newtext=[x['body'] for x in added]
    names=[re.match(r'fn (\w+)',t)[1] for t in newtext];need(len(set(names))==11 and not set(names)&set(fs),'new private names')
    for n,t in patch['frozen_original_bodies'].items():need(fs[n]==t,'frozen source predicate '+n)
    for d in patch['floating_body_derivations']:
        need(fs[d['source']]==d['before'],'whole numeric source')
        if 'renames' in d:
            t=d['before']
            for a,b in d['renames'].items():t=t.replace(a,b)
            need(t==d['after'],'exact full numeric clone')
        else:
            t=d['before'].replace('fn sum32_repeat_sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64)','fn sum32_rankn_sum_v1(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)').replace('block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64)','block entry(entry_s:mutbuf,entry_node:u64,entry_count:u64,entry_plan:u64)')
            need(t.count(d['old_geometry_prefix'])==1,'unique old geometry');t=t.replace(d['old_geometry_prefix'],d['new_geometry_prefix']).replace('"function":"sum32_repeat_row_v1"','"function":"sum32_rankn_row_v1"');need(t==d['after'],'exact fold derivation')
        fp=lambda x:[v for v in x.splitlines() if '"function":"native_softmax_exact_add"' in v]
        need(fp(d['before'])==fp(d['after']),'all FP instructions and operand order unchanged')
    tail=''.join(newtext).encode();need(runtime.count(before)==1,'unique complete command');newruntime=runtime.replace(before,after)+tail
    need(newruntime[:-len(tail)].replace(after,before)==runtime,'entire runtime inverse')
    mathname=ROOT+'units/layernorm_interface_r46_v1.hepta';cmdname=ROOT+'units/scan3920v1_28.hepta'
    math=(package/mathname).read_bytes();cmd=(package/cmdname).read_bytes()
    oldexp=re.findall(rb'^exports\([^\n]*\)\n',math,re.M);need(len(oldexp)==1,'one exports');oldexp=oldexp[0];newexp=oldexp[:-2]+b','+','.join(names).encode()+b')\n'
    existing={signature(x.decode())[0] for x in headers(math)};allhead={signature(x.decode())[0]:x for x in headers(newruntime)}
    calls=set(re.findall(rb'"function":"([^"]+)"',tail));needed=sorted(n.decode() for n in calls if n.decode() not in existing and n.decode() not in names)
    declarations=b''.join(re.sub(rb'entry\(\w+\)$',b'external()',allhead[n])+b'\n' for n in needed)
    newmath=math.replace(oldexp,newexp+declarations)+tail
    olddecl=re.sub(rb'entry\(\w+\)$',b'external()',allhead['layernorm_command_r46_v1'])+b'\n';newdecl=re.sub(rb'entry\(\w+\)$',b'external()',allhead['sum32_rankn_command_v1'])+b'\n'
    need(cmd.count(before)==1 and cmd.count(olddecl)==1,'complete original command unit declaration');newcmd=cmd.replace(before,after).replace(olddecl,newdecl)
    need(newmath[:-len(tail)].replace(newexp+declarations,oldexp)==math and newcmd.replace(after,before).replace(newdecl,olddecl)==cmd,'both complete unit inverses')
    need(headers(newruntime)==headers(runtime)+[x.splitlines()[0].encode() for x in newtext],'all4682 original ABI headers/order exact')
    need(len(headers(newcmd))==256 and len(headers(newmath))<=256,'original declarations cap')
    counts={'functions':len(headers(newruntime)),'blocks':len(re.findall(rb'^block ',newruntime,re.M)),'instructions':newruntime.count(b' = '),'units_planned':64}
    return {'runtime':newruntime,'units':{mathname:newmath,cmdname:newcmd},'counts':counts,'new_texts':newtext,'new_externals':needed,'unit_relation':{'math_before':math.decode(),'math_after':newmath.decode(),'command_before':cmd.decode(),'command_after':newcmd.decode(),'added_external_headers':declarations.decode(),'old_exports':oldexp.decode(),'new_exports':newexp.decode(),'command_external_before':olddecl.decode(),'command_external_after':newdecl.decode()}}

def main():
    p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--patch',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(not a.output.exists(),'fresh output');a.output.mkdir(parents=True);start=time.monotonic();cpu=time.process_time()
    report={'schema':'heptatorch.f32-rankn-sum.original-parser-assembly.v1','status':'FAIL','VM_executed':False,'native_executed':False,'Torch_executed':False,'complete113_gate_executed':False}
    try:
        need(os.nice(0)==19,'nice19');resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('15wall')));signal.alarm(15)
        pb=a.patch.read_bytes();need(pin(pb)==PATCH,'patch pin');patch=json.loads(pb);vb=VM.read_bytes();need(pin(vb)==VM_PIN,'original7092parser')
        M=original_module(vb,VM,'_rankn_static_original');v=assemble(a.package,patch)
        checked=check_functions(v['new_texts'],headers(v['runtime']),M)
        put(a.output/'NEW_RUNTIME.hepta',v['runtime'])
        for n,b in v['units'].items():put(a.output/Path(n).name,b)
        relation={'schema':'heptatorch.f32-rankn-sum.complete-runtime-and-unit-inverses.v1','patch':patch,'runtime_before':RUNTIME,'runtime_after':pin(v['runtime']),'counts':v['counts'],'unit_relation':v['unit_relation'],'all_old_headers_preserved':True,'all_old_bodies_except_command_preserved':True}
        rb=enc(relation);put(a.output/'COMPLETE_ASSEMBLY_RELATION.json',rb)
        need(a.patch.read_bytes()==pb and VM.read_bytes()==vb,'control final full readback');used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=10 and wall<=15,'original source bounds')
        report.update(status='PASS_ORIGINAL_PARSER_TYPED_SSA_WHOLE_SOURCE_INVERSES_ONLY',runtime=pin(v['runtime']),source_counts=v['counts'],functions=checked,new_external_names=v['new_externals'],complete_relation=pin(rb),CPU_seconds=used,wall_seconds=wall);signal.alarm(0)
    except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);raise
    finally:put(a.output/'REPORT.json',enc(report));print(json.dumps({'status':report['status'],'report':pin(enc(report))}),flush=True)

if __name__=='__main__':main()
