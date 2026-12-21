"""Rebuild complete 31-unit sources with two whole-prefix changes and two helpers."""
import argparse
import copy
import hashlib
import json
import re
import stat
import sys
import time
import types
from pathlib import Path

RUNTIME = 'a3c330d6d93b2ecf8086b0625701411b6c4aa1e8b119dc48216f4eb77dc43de5'
MANIFEST = '5ec87c3ac4139528f8b1b7277b48c1b9458f66ae14d354e4b66fa5c32291ff06'
BUILDER = '7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR = '71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
PLACEMENT = {'complex_component_pair_v1':'scan3920v1_01','complex_component_retain_v1':'scan3920v1_02','complex_component_valid_v1':'scan3920v1_02','complex_component_geometry_v1':'scan3920v1_20','complex_component_carrier_v1':'scan3920v1_20','complex_component_command_v1':'scan3920v1_28'}
LIMITS = {'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,
    'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,
    'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,
    'stack_bytes':8388608,'stack_reserve_bytes':4096}
ATTRS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')


def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}


def enc(x):
    return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()


def physical(p):
    s=p.lstat(); assert stat.S_ISREG(s.st_mode) and not p.is_symlink()
    return {k:getattr(s,k) for k in ATTRS}


def put(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: assert f.write(b)==len(b)
    p.chmod(mode); assert p.read_bytes()==b


def check_cfg(body):
    blocks={m[1].decode():m[0] for m in re.finditer(rb'^block ([^(\n]+)[^\n]*\n.*?(?=^block |^end\n)',body,re.M|re.S)}
    start=re.search(rb' entry\(([^)]+)\)\n',body)[1].decode()
    header_parameters=re.match(rb'^fn [^(]+\(([^)]*)\)',body)[1]
    entry_parameters=re.match(rb'^block [^(]+\(([^)]*)\)',blocks[start])[1]
    assert header_parameters==entry_parameters, (start, header_parameters, entry_parameters)
    todo=[start];seen=set()
    while todo:
        label=todo.pop()
        if label in seen:continue
        seen.add(label); assert label in blocks,label
        line=blocks[label].splitlines()[-1].strip()
        if line.startswith(b'branch '):
            ns=re.findall(rb' ([A-Za-z_][A-Za-z0-9_]*)\(',line)
            assert len(ns)==2,line;todo.extend(n.decode() for n in ns)
        elif line.startswith(b'jump '):todo.append(re.match(rb'jump ([^(]+)\(',line)[1].decode())
        else:assert line.startswith(b'ret('),line
    assert seen==set(blocks),sorted(set(blocks)-seen)
    return {'blocks':len(blocks),'all_blocks_reachable':True}


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for k in ['basis','toolchain','generator','delta','output']:parser.add_argument('--'+k,type=Path,required=True)
    a=parser.parse_args(); assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();ledger={}
    def read(p,expected=None):
        p=p.resolve(strict=True);ph=physical(p);b=p.read_bytes();assert physical(p)==ph
        if expected:assert pin(b)['sha256']==expected,str(p)
        row={'path':str(p),**pin(b),'physical':ph}
        assert str(p) not in ledger or ledger[str(p)]==row
        ledger[str(p)]=row;return b
    own=read(Path(__file__));put(a.output/'executed-materializer.py',own)
    bpath=a.basis/'tools/current_runtime/build.py';builder=read(bpath,BUILDER)
    B=types.ModuleType('frozen_original_builder');B.__file__=str(bpath)
    exec(compile(builder,str(bpath),'exec'),B.__dict__);assert B.LIMITS==LIMITS
    S=a.basis/'tools/current_runtime/source';mraw=read(S/'manifest.json',MANIFEST);m=json.loads(mraw)
    runtime,units,summary_before=B.check_sources(m,S,read);assert pin(runtime)=={'bytes':12123516,'sha256':RUNTIME}
    old=B.parse_source(runtime);assert old['functions']==3788 and len(units)==31
    providers={n:e['name'] for e,_,p in units if e['name'] not in B.SUPPORT for n in p['definitions']}
    assert set(providers)==set(old['definitions'])
    grow=read(a.generator);G=types.ModuleType('exact_delta_generator');G.__file__=str(a.generator)
    exec(compile(grow,str(a.generator),'exec'),G.__dict__)
    helper_inputs={p.name:read(p) for p in sorted(a.generator.parent.iterdir()) if p.suffix in ('.py','.hepta')}
    originals,changes_text,added_text,derived=G.generate(runtime,helper_inputs)
    changes={n:s.encode() for n,s in changes_text.items()};added={n:s.encode() for n,s in added_text.items()}
    assert set(added)==set(PLACEMENT) and not set(added)&set(old['definitions'])
    for kind,values in [('before',{n:old['definitions'][n] for n in changes}),('after',changes),('added',added)]:
        for n,b in values.items():
            assert read(a.delta/kind/(n+'.hepta'))==b
            put(a.output/'delta'/kind/(n+'.hepta'),b)
    assert json.loads(read(a.delta/'helper-derivation.json'))==derived
    put(a.output/'delta/helper-derivation.json',enc(derived))
    cfg={n:check_cfg(b) for n,b in {**changes,**added}.items()}
    updated=runtime
    for n,b in changes.items():
        before=old['definitions'][n];assert updated.count(before)==1
        updated=updated.replace(before,b,1)
    updated+=b''.join(added.values())
    inverse=updated
    for b in reversed(list(added.values())):assert inverse.endswith(b);inverse=inverse[:-len(b)]
    for n,b in reversed(list(changes.items())):assert inverse.count(b)==1;inverse=inverse.replace(b,old['definitions'][n],1)
    assert inverse==runtime
    current=B.parse_source(updated);assert current['functions']==3794
    assert set(current['definitions'])==set(old['definitions'])|set(added)
    assert all(current['definitions'][n]==b for n,b in old['definitions'].items() if n not in changes)
    assert all(current['definitions'][n]==b for n,b in {**changes,**added}.items())
    all_providers={**providers,**PLACEMENT};inverses=[];products=[];target=a.output/'candidate/tools/current_runtime/source'
    for entry,raw,parsed in units:
        name=entry['name'];local_changes={n:b for n,b in changes.items() if providers[n]==name}
        local_added={n:b for n,b in added.items() if PLACEMENT[n]==name}
        if not local_changes and not local_added:out=raw
        else:
            first=raw.split(b'\n',1)[0]+b'\n';ex0=b'exports('+','.join(parsed['exports']).encode()+b')\n'
            im0=[h[0] for h in B.HEADER.finditer(raw) if h[5]==b'external()']
            prefix0=first+ex0+b''.join(im0);assert prefix0+b''.join(parsed['definitions'].values())==raw
            bodies=dict(parsed['definitions']);bodies.update(local_changes);bodies.update(local_added)
            targets={x.decode() for b in bodies.values() for x in B.CALL.findall(b)}-set(bodies)
            extra=sorted(targets-set(parsed['imports']));imextra=[]
            for n in extra:
                assert n in current['definitions'] and n in all_providers
                h=B.HEADER.match(current['definitions'][n]);assert h is not None
                imextra.append(h[0][:h.start(5)]+b'external()\n')
            ex1=b'exports('+','.join(parsed['exports']+list(local_added)).encode()+b')\n'
            prefix1=first+ex1+b''.join(im0+imextra);out=prefix1+b''.join(bodies.values())
            inv=out[len(prefix1):]
            for b in reversed(list(local_added.values())):assert inv.endswith(b);inv=inv[:-len(b)]
            for n,b in reversed(list(local_changes.items())):assert inv.count(b)==1;inv=inv.replace(b,parsed['definitions'][n],1)
            assert prefix0+inv==raw
            for label,b in [('before',raw),('prefix-before',prefix0),('prefix-after',prefix1)]:put(a.output/'delta'/('unit-'+label)/(name+'.hepta'),b)
            inverses.append({'unit':name,'before':pin(raw),'after':pin(out),'modified':list(local_changes),
                'added':list(local_added),'extra_imports':{n:all_providers[n] for n in extra},'whole_inverse':True})
        B.parse_source(out,unit=True);put(target/entry['path'],out,stat.S_IMODE((S/entry['path']).stat().st_mode));products.append((entry,out))
    nm=copy.deepcopy(m);nm.pop('expected_native_sha256',None);nm['name']+='-complex-components-v1'
    nm['runtime']={'path':'runtime.hepta','sha256':pin(updated)['sha256'],**{k:current[k] for k in ['functions','blocks','instructions']}}
    for entry,(_,raw) in zip(nm['units'],products,strict=True):
        if entry['sha256']!=pin(raw)['sha256']:entry.pop('expected_object_sha256',None)
        entry['sha256']=pin(raw)['sha256']
    restored_manifest=copy.deepcopy(nm);restored_manifest['name']=m['name'];restored_manifest['runtime']=m['runtime'];restored_manifest['units']=m['units']
    if 'expected_native_sha256' in m:restored_manifest['expected_native_sha256']=m['expected_native_sha256']
    assert enc(restored_manifest)==mraw
    nmraw=enc(nm);put(target/'runtime.hepta',updated);put(target/'manifest.json',nmraw)
    put(a.output/'delta/before/manifest.json',mraw);put(a.output/'delta/after/manifest.json',nmraw)
    put(a.output/'candidate/tools/current_runtime/build.py',builder,stat.S_IMODE(bpath.stat().st_mode))
    ip=a.basis/'tools/stack_budget/inspect_stack.py';put(a.output/'candidate/tools/stack_budget/inspect_stack.py',read(ip,INSPECTOR),stat.S_IMODE(ip.stat().st_mode))
    for n,digest in [('stack-module-compiler',B.COMPILER),('stack-linker-session',B.LINKER)]:put(a.output/'toolchain'/n,read(a.toolchain/n,digest),0o500)
    def read_new(p,expected=None):
        b=p.read_bytes()
        if expected:assert pin(b)['sha256']==expected
        return b
    checked,new_units,summary_after=B.check_sources(nm,target,read_new);assert checked==updated
    rows=[]
    for e,b,p in new_units:
        ext=sum(x.decode() not in p['definitions'] for x in B.CALL.findall(b))
        rows.append({'unit':e['name'],**pin(b),'signatures':len(p['signatures']),'instructions':p['instructions'],'blocks':p['blocks'],'external_calls':ext})
    external=sum(x['external_calls'] for x in rows);assert external<=32768
    for p,row in ledger.items():assert physical(Path(p))==row['physical'] and pin(Path(p).read_bytes())=={k:row[k] for k in ['bytes','sha256']}
    for label in ['before','after']:put(a.output/('inputs-'+label+'.json'),enc(list(ledger.values())))
    put(a.output/'delta/whole-unit-inverse.json',enc(inverses))
    report={'schema':'heptatorch.complex-components.source.v1','status':'PASS_SOURCE_CHECK_AND_COMPLETE_INVERSES',
        'baseline':{'runtime':pin(runtime),'manifest':pin(mraw)},'runtime':pin(updated),'manifest':pin(nmraw),
        'changed_functions':{n:{'before':pin(old['definitions'][n]),'after':pin(b)} for n,b in changes.items()},
        'added_functions':PLACEMENT,'unchanged_old_functions':len(old['definitions'])-len(changes),
        'whole_runtime_inverse':True,'whole_unit_inverse':True,'whole_manifest_inverse':True,
        'unchanged_complete_units':31-len(inverses),'same_dtype_base_guard_blocks_preserved':True,'old_fill_and_word_width_guards_unchanged':True,
        'limits':LIMITS,'external_calls':external,'external_call_limit':32768,'units':rows,'cfg':cfg,
        'original_source_summary':summary_before,'candidate_source_summary':summary_after,
        'input_count':len(ledger),'all_inputs_physical_and_bytes_unchanged':True,
        'compiler_executed':False,'native_executed':False,'torch_executed':False,
        'source33_qualified':False,'original35_qualified':False,'default_changed':False,
        'elapsed_seconds':time.monotonic()-started}
    put(a.output/'source-report.json',enc(report))
    print(json.dumps({k:report[k] for k in ['status','runtime','manifest','changed_functions','added_functions','external_calls','input_count','elapsed_seconds']},sort_keys=True))


if __name__=='__main__':main()
