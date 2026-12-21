"""Materialize the exact bounded state-copy delta and run the pinned source checker."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
import stat
import time
from pathlib import Path

SOURCE='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
MANIFEST='897a07f5d0e4e5ce80ce5e311f3f3658cb992a8b0e464464b406d746b5b6a24d'
BUILDER='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'

def sha(b): return hashlib.sha256(b).hexdigest()
def pin(b): return {'bytes':len(b),'sha256':sha(b)}
def physical(p):
    s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def jb(o): return (json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b,mode=0o644):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f: f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(mode);assert p.read_bytes()==b

def run(a):
    start=time.monotonic();a.output.mkdir(parents=True,exist_ok=False)
    inputs={};raws={};report={'schema':'heptatorch.loadstate-copy.materialization.v1','status':'CHECKING',
        'compiler_executed':False,'native_executed':False,'default_changed':False,
        'original35_qualified':False,'source33_qualified':False,'full_AD_copy_qualified':False}
    def bind(p,expected=None):
        p=p.resolve(strict=True);before=physical(p);b=p.read_bytes();assert before==physical(p)
        assert expected is None or sha(b)==expected
        if str(p) in inputs: assert inputs[str(p)]=={**pin(b),'physical':before}
        inputs[str(p)]={**pin(b),'physical':before};raws[str(p)]=b;return b
    try:
        bind(Path(__file__));request=json.loads(bind(a.request))
        assert request['basis_source_sha256']==SOURCE and request['basis_manifest_sha256']==MANIFEST
        assert set(request['changed'])=={'command','complex_command_refusal_v1'} and len(request['added'])==3
        bpath=a.basis/'tools/current_runtime/build.py';bb=bind(bpath,BUILDER)
        ipath=a.basis/'tools/stack_budget/inspect_stack.py';ib=bind(ipath,INSPECTOR)
        spec=importlib.util.spec_from_file_location('original_builder',bpath);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
        src=a.basis/'tools/current_runtime/source';mb=bind(src/'manifest.json',MANIFEST);m=json.loads(mb,object_pairs_hook=B.unique_object)
        runtime,units,before_summary=B.check_sources(m,src,bind);assert sha(runtime)==SOURCE and len(units)==31
        original=B.parse_source(runtime);defs=dict(original['definitions']);changed={}
        for n,c in request['changed'].items():
            old=c['before'].encode();new=c['after'].encode();assert defs[n]==old
            assert B.signature(B.HEADER.match(old))==B.signature(B.HEADER.match(new))
            # The selected prefix is the only modification. All old command
            # blocks, including every prior dispatcher, remain exact bytes.
            assert new.endswith(old.split(b'\n',1)[1])
            defs[n]=new;changed[n]={'before':pin(old),'after':pin(new)}
        for n,item in request['added'].items():
            assert n not in defs;defs[n]=item['body'].encode()
            assert defs[n].startswith(('fn '+n+'(').encode())
        first=runtime.split(b'\n',1)[0]+b'\n'
        new_runtime=first+b''.join(defs[n] for n in original['definitions'])+b''.join(defs[n] for n in request['added'])
        parsed=B.parse_source(new_runtime);assert len(parsed['definitions'])==3832
        assert parsed['definitions']==defs
        inverse=first+b''.join(request['changed'][n]['before'].encode() if n in changed else defs[n] for n in original['definitions'])
        assert inverse==runtime
        providers={};where={}
        for e,u,p in units:
            for n in p['exports']: providers[n]=defs[n] if n in defs else p['definitions'][n]
            if e['name'] not in B.SUPPORT:
                for n in p['definitions']: where[n]=e['name']
        for n,item in request['added'].items(): providers[n]=defs[n];where[n]=item['unit']
        affected={where[n] for n in changed}|{item['unit'] for item in request['added'].values()}
        target=a.output/'candidate';ts=target/'tools/current_runtime/source'
        write(target/'tools/current_runtime/build.py',bb,stat.S_IMODE(bpath.stat().st_mode))
        write(target/'tools/stack_budget/inspect_stack.py',ib,stat.S_IMODE(ipath.stat().st_mode))
        write(ts/'runtime.hepta',new_runtime)
        unit_inverse={};new_units={};unit_pins=[]
        for e,u,p in units:
            name=e['name'];order=list(p['definitions']);new=u
            if name in affected:
                assert name not in B.SUPPORT
                order += [n for n,item in request['added'].items() if item['unit']==name]
                local=set(order);needed={n.decode() for fn in order for n in B.CALL.findall(defs[fn])}-local
                imports=[]
                for n in sorted(needed):
                    head=B.HEADER.match(providers[n]);assert head
                    imports.append(b'fn '+head[1]+b'('+head[2]+b') -> ('+head[3]+b') effects('+head[4]+b') external()\n')
                new=u.split(b'\n',1)[0]+b'\nexports('+','.join(order).encode()+b')\n'+b''.join(imports)+b''.join(defs[n] for n in order)
            write(ts/e['path'],new,stat.S_IMODE((src/e['path']).stat().st_mode));new_units[name]=new
            unit_pins.append({'name':name,'changed':new!=u,'before':pin(u),'after':pin(new)})
            if name not in B.SUPPORT:
                first_body=next(iter(p['definitions'].values()));off=u.index(first_body)
                inv={'prefix_utf8':u[:off].decode(),'definition_order':list(p['definitions']),'before':pin(u),'after':pin(new)}
                recovered=u[:off]+b''.join(request['changed'][n]['before'].encode() if n in changed else defs[n] for n in p['definitions'])
                assert recovered==u;unit_inverse[name]=inv
            else: assert new==u
        nm=copy.deepcopy(m);nm['name']=m['name']+'-bounded-no-grad-state-copy-v2'
        nm.pop('expected_native_sha256',None)
        nm['runtime'].update(sha256=sha(new_runtime),functions=parsed['functions'],blocks=parsed['blocks'],instructions=parsed['instructions'])
        for e in nm['units']:
            if new_units[e['name']]!=next(u for old,u,p in units if old['name']==e['name']):
                e.pop('expected_object_sha256',None);e['sha256']=sha(new_units[e['name']])
        nmb=jb(nm);write(ts/'manifest.json',nmb)
        nr,nu,summary=B.check_sources(nm,ts,B.read_file);assert nr==new_runtime
        resources={};calls=0
        for e,u,p in nu:
            c=sum(1 for body in p['definitions'].values() for target in B.CALL.findall(body) if target.decode() not in p['definitions'])
            calls+=c;resources[e['name']]={'source_bytes':len(u),'signatures':len(p['signatures']),'instructions':p['instructions'],'blocks':p['blocks'],'external_calls':c}
        assert calls<=32768
        assert all(defs[n]==b for n,b in original['definitions'].items() if n not in changed)
        write(a.output/'request.json',jb(request));write(a.output/'unit-inverse.json',jb(unit_inverse))
        write(a.output/'manifest.before.json',mb);write(a.output/'manifest.after.json',nmb)
        for kind,items in [('before',{n:c['before'].encode() for n,c in request['changed'].items()}),('after',{n:c['after'].encode() for n,c in request['changed'].items()}),('added',{n:item['body'].encode() for n,item in request['added'].items()})]:
            for n,b in items.items():write(a.output/'delta'/kind/(n+'.hepta'),b)
        report.update(status='PASS_SOURCE_ONLY',source=pin(new_runtime),manifest=pin(nmb),before_summary=before_summary,summary=summary,
            changed_functions=changed,added_functions={n:pin(defs[n]) for n in request['added']},unchanged_core_functions=3827,
            full_runtime_inverse=True,full_31_unit_inverse=True,full_manifest_inverse=True,unit_pins=unit_pins,
            external_calls=calls,external_call_headroom=32768-calls,resources=resources,limits=B.LIMITS,
            cold_qualification=False,source_input_count=len(inputs))
    except BaseException as e:
        report.update(status='FAIL_SOURCE_ONLY',error_type=type(e).__name__,error=str(e));raise
    finally:
        unchanged=all(physical(Path(p))==v['physical'] and Path(p).read_bytes()==raws[p] for p,v in inputs.items())
        report.update(inputs_unchanged=unchanged,elapsed_seconds=time.monotonic()-start)
        write(a.output/'inputs-before.json',jb(inputs));write(a.output/'inputs-after.json',jb({p:{**pin(Path(p).read_bytes()),'physical':physical(Path(p))} for p in inputs}))
        write(a.output/'report.json',jb(report));print(json.dumps({k:report[k] for k in ['status','elapsed_seconds','inputs_unchanged']}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--request',type=Path,required=True);p.add_argument('--output',type=Path,required=True);run(p.parse_args())
