"""Whole-byte source increment on frozen cd465; no native execution."""
import argparse, copy, hashlib, json, re, stat, time, types
from pathlib import Path

BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
RUNTIME='cd465e1cf3eae5680eb112a898e30770c3140a56d5edffb10f52f6698cb95764'
MANIFEST='77e25ea58c69e24ed3ea6ddad2e875d3c66a7051e21852bbfee0116065274a01'
COMMAND='d66d933da1ddbe3cd7902a320e0e3066cff9ff35dde25a1533f759edf5e3cb3f'
PLACEMENT={'complex_neg_forward_v1':'scan3920v1_16','complex_neg_command_v1':'scan3920v1_28'}

def sha(b): return hashlib.sha256(b).hexdigest()
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(p):
    s=p.stat(); assert not p.is_symlink() and stat.S_ISREG(s.st_mode)
    return {k:getattr(s,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')}
def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: f.write(b)
    p.chmod(mode)

def command_after(before):
    assert sha(before)==COMMAND
    first,rest=before.split(b"\n",1)
    assert first==b'fn command(cg_r:readbuf,cg_o:mutbuf,cg_s:mutbuf,cg_rec:u64,cg_at:u64,cg_floor:u64) -> (u64) effects(read,write,trap) entry(conjugate_guard)'
    prefix=b'fn command(ng_r:readbuf,ng_o:mutbuf,ng_s:mutbuf,ng_rec:u64,ng_at:u64,ng_floor:u64) -> (u64) effects(read,write,trap) entry(negative_guard)\nblock negative_guard(ng_r:readbuf,ng_o:mutbuf,ng_s:mutbuf,ng_rec:u64,ng_at:u64,ng_floor:u64)\n  negative_response:u64 = call(ng_r,ng_o,ng_s,ng_rec,ng_at,ng_floor) {"function":"complex_neg_command_v1"}\n  ng_zero:u64 = const() {"value":0}\n  negative_selected:bool = compare.ne(negative_response,ng_zero)\n  branch negative_selected negative_reply(negative_response) conjugate_guard(ng_r,ng_o,ng_s,ng_rec,ng_at,ng_floor)\nblock negative_reply(nr_response:u64)\n  ret(nr_response)\n'
    after=prefix+rest
    assert first+b"\n"+after[len(prefix):]==before
    return after,dict(prefix_bytes=len(prefix),old_header=first.decode(),original_complete_blocks_preserved=True)

def main():
    ap=argparse.ArgumentParser()
    for n in ('basis','toolchain','helpers','output'): ap.add_argument('--'+n,type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();ledger={}
    def read(p,expected=None):
        p=Path(p).resolve(strict=True);before=identity(p);b=p.read_bytes();assert identity(p)==before
        if expected is not None: assert sha(b)==expected,str(p)
        row=dict(path=str(p),bytes=len(b),sha256=sha(b),physical=before)
        assert str(p) not in ledger or ledger[str(p)]==row
        ledger[str(p)]=row;return b
    read(Path(__file__))
    source=a.basis/'tools/current_runtime/source';builder=a.basis/'tools/current_runtime/build.py'
    br=read(builder,BUILDER);B=types.ModuleType('frozen_builder');B.__file__=str(builder)
    exec(compile(br,str(builder),'exec'),B.__dict__)
    mr=read(source/'manifest.json',MANIFEST);manifest=json.loads(mr)
    runtime,units,old_summary=B.check_sources(manifest,source,read)
    assert sha(runtime)==RUNTIME and len(runtime)==12060288
    old=B.parse_source(runtime);assert old['functions']==3776 and len(units)==31
    providers={n:e['name'] for e,_,p in units if e['name'] not in B.SUPPORT for n in p['definitions']}
    assert set(providers)==set(old['definitions'])
    assert not re.search(rb'(?<![0-9])60123(?![0-9])',runtime)
    assert all(not re.search(rb'(?<![0-9])60123(?![0-9])',raw) for _,raw,_ in units)
    helpers={n:read(a.helpers/(n+'.hepta')) for n in PLACEMENT}
    assert not set(helpers)&set(old['definitions'])
    for n,body in helpers.items():
        parsed=B.parse_source(b'hia-asm.v1 hepta.hia.program.v8 conj_helper\n'+body)
        assert parsed['definitions']=={n:body}
    old_command=old['definitions']['command'];new_command,command_inverse=command_after(old_command)
    old_guard=old['definitions']['complex_command_refusal_v1']
    assert sha(old_guard)=='5f4885a055776b02a6eca9425c86caf39fc79aaf357076f979b0e442817abf89'
    new_guard=read(a.helpers/'complex_command_refusal_v1.after.hepta','b1c22f12cb11556a2225196eb9a3d1308ed8e838ea1ac8ad8b82e7b3898e8a2b')
    guard_prefix_bytes=1110
    assert old_guard.split(b'\n',1)[0]+b'\n'+new_guard[guard_prefix_bytes:]==old_guard
    originals={'command':old_command,'complex_command_refusal_v1':old_guard}
    modified={'command':new_command,'complex_command_refusal_v1':new_guard}
    assert providers['command']==providers['complex_command_refusal_v1']=='scan3920v1_28'
    after=runtime
    for n in modified:
        assert after.count(originals[n])==1
        after=after.replace(originals[n],modified[n],1)
    after+=b''.join(helpers.values())
    restored=after
    for body in reversed(list(helpers.values())):
        assert restored.endswith(body);restored=restored[:-len(body)]
    for n in reversed(list(modified)):
        assert restored.count(modified[n])==1
        restored=restored.replace(modified[n],originals[n],1)
    assert restored==runtime
    current=B.parse_source(after);assert len(current['definitions'])==3778
    assert set(current['definitions'])==set(old['definitions'])|set(helpers)
    assert all(current['definitions'][n]==b for n,b in old['definitions'].items() if n not in modified)
    for n in modified:
        put(a.output/'delta/before'/(n+'.hepta'),originals[n]);put(a.output/'delta/after'/(n+'.hepta'),modified[n])
    for n,b in helpers.items():put(a.output/'delta/added'/(n+'.hepta'),b)
    put(a.output/'delta/before/manifest.json',mr)
    candidate=a.output/'candidate';target=candidate/'tools/current_runtime/source'
    products=[];inverses=[]
    for entry,raw,parsed in units:
        name=entry['name'];additions={n:b for n,b in helpers.items() if PLACEMENT[n]==name}
        changed=name==providers['command'] or bool(additions)
        if not changed:out=raw
        else:
            bodies=dict(parsed['definitions'])
            for n in modified:
                if n in bodies:bodies[n]=modified[n]
            bodies.update(additions)
            first=raw.split(b'\n',1)[0]+b'\n'
            old_exports=b'exports('+','.join(parsed['exports']).encode()+b')\n'
            assert raw.startswith(first+old_exports)
            imports=[m[0] for m in B.HEADER.finditer(raw) if m[5]==b'external()']
            old_prefix=first+old_exports+b''.join(imports)
            assert old_prefix+b''.join(parsed['definitions'].values())==raw
            targets={c.decode() for b in bodies.values() for c in B.CALL.findall(b)}
            extra_names=sorted(targets-set(bodies)-set(parsed['imports']));extra=[]
            for n in extra_names:
                full=current['definitions'].get(n)
                if full is None:
                    matches=[p['definitions'][n] for _,_,p in units if n in p['definitions'] and n in p['exports']]
                    assert len(matches)==1,n
                    full=matches[0]
                m=B.HEADER.match(full);assert m is not None
                extra.append(m[0][:m.start(5)]+b'external()\n')
            exports=b'exports('+','.join(parsed['exports']+list(additions)).encode()+b')\n'
            new_prefix=first+exports+b''.join(imports+extra)
            out=new_prefix+b''.join(bodies.values())
            inverse_bodies=out[len(new_prefix):]
            for b in reversed(list(additions.values())):
                assert inverse_bodies.endswith(b);inverse_bodies=inverse_bodies[:-len(b)]
            for n in modified:
                if n in parsed['definitions']:
                    assert inverse_bodies.count(modified[n])==1
                    inverse_bodies=inverse_bodies.replace(modified[n],originals[n],1)
            assert old_prefix+inverse_bodies==raw
            put(a.output/'delta/unit-before'/(name+'.hepta'),raw)
            inverses.append(dict(unit=name,before=dict(bytes=len(raw),sha256=sha(raw)),after=dict(bytes=len(out),sha256=sha(out)),original_prefix_sha256=sha(old_prefix),new_prefix_sha256=sha(new_prefix),extra_imports=extra_names,additions=list(additions),whole_inverse=True))
        B.parse_source(out,unit=True)
        put(target/entry['path'],out,stat.S_IMODE((source/entry['path']).stat().st_mode))
        products.append((entry,out))
    nm=copy.deepcopy(manifest);nm.pop('expected_native_sha256',None);nm['name']+='-eager-complex-neg-v1'
    nm['runtime']=dict(path='runtime.hepta',sha256=sha(after),**{k:current[k] for k in ('functions','blocks','instructions')})
    for entry,(_,out) in zip(nm['units'],products):
        if sha(out)!=entry['sha256']:entry.pop('expected_object_sha256',None)
        entry['sha256']=sha(out)
    put(target/'runtime.hepta',after,stat.S_IMODE((source/'runtime.hepta').stat().st_mode))
    new_mr=enc(nm);put(target/'manifest.json',new_mr)
    put(candidate/'tools/current_runtime/build.py',br,stat.S_IMODE(builder.stat().st_mode))
    inspector=a.basis/'tools/stack_budget/inspect_stack.py'
    put(candidate/'tools/stack_budget/inspect_stack.py',read(inspector,INSPECTOR),stat.S_IMODE(inspector.stat().st_mode))
    for name,expected in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:
        put(a.output/'toolchain'/name,read(a.toolchain/name,expected),0o500)
    def read_new(p,expected=None):
        b=Path(p).read_bytes()
        if expected:assert sha(b)==expected
        return b
    new_runtime,new_units,summary=B.check_sources(nm,target,read_new);assert new_runtime==after
    old_external=sum(c.decode() not in p['definitions'] for _,raw,p in units for c in B.CALL.findall(raw))
    rows=[]
    for e,raw,p in new_units:
        external=sum(c.decode() not in p['definitions'] for c in B.CALL.findall(raw))
        rows.append(dict(unit=e['name'],bytes=len(raw),sha256=sha(raw),definitions=len(p['definitions']),signatures=len(p['signatures']),instructions=p['instructions'],blocks=p['blocks'],external_calls=external))
    total_external=sum(x['external_calls'] for x in rows)
    assert old_external==31764 and total_external<=32768
    assert len(inverses)==2 and {x['unit'] for x in inverses}=={'scan3920v1_16','scan3920v1_28'}
    for p,row in ledger.items():assert identity(Path(p))==row['physical'] and sha(Path(p).read_bytes())==row['sha256']
    put(a.output/'inputs.json',enc(list(ledger.values())));put(a.output/'delta/unit-inverses.json',enc(inverses))
    report=dict(schema='heptatorch.complex-neg.source.v1',status='PASS_COMPLETE_SOURCE_INVERSE',baseline=dict(runtime_sha256=RUNTIME,manifest_sha256=MANIFEST),runtime=dict(bytes=len(after),sha256=sha(after)),manifest=dict(bytes=len(new_mr),sha256=sha(new_mr)),changed_functions=list(modified),added_functions=PLACEMENT,unchanged_functions=3774,command_inverse=command_inverse,whole_runtime_inverse=True,whole_unit_inverse=True,previous_refusal_body_unchanged=False,previous_refusal_complete_blocks_unchanged=True,guard_exact_opcode3_kind60123_only=True,guard_prefix_bytes=guard_prefix_bytes,support_units_unchanged=True,function_repartition_unchanged=True,limits=B.LIMITS,external_calls_before=old_external,external_calls_after=total_external,external_calls_limit=32768,complete_source_summary=summary,units=rows,input_count=len(ledger),all_inputs_unchanged=True,native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_changed=False,elapsed_seconds=time.monotonic()-started)
    put(a.output/'source-report.json',enc(report))
    print(json.dumps({k:report[k] for k in ('status','runtime','manifest','external_calls_before','external_calls_after','input_count','elapsed_seconds')}))

if __name__=='__main__':main()
