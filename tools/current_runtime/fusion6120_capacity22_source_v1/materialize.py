"""Repartition fixed 6120 whole functions; execute only the original source checker."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
import re
import stat
import sys
import time
from pathlib import Path

SOURCE_SHA='6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'
MANIFEST_SHA='81cebec2c9aa40bad64c9059cb44f879137c661061cdb9ad8ccfe2439f7c83bf'
BUILDER_SHA='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'
INSPECTOR_SHA='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,
        'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,
        'objects':64,'link_bytes':33554432,'image_bytes':16777216,
        'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}

def sha(b):return hashlib.sha256(b).hexdigest()
def physical(path):
    s=path.stat()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def jbytes(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    path.chmod(mode)
    assert path.read_bytes()==raw
def pin(raw):return {'bytes':len(raw),'sha256':sha(raw)}

def run(args):
    assert __debug__ and not sys.flags.optimize
    basis=args.basis.resolve(strict=True)
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    started=time.monotonic();inputs={};inputs_raw={}
    report={'schema':'heptatorch.6120-whole-function-placement.v1','status':'CHECKING',
            'compiler_executed':False,'native_executed':False,'torch_executed':False,
            'all_14_limits_unchanged':False,'cold_object_image_stack_qualification':False,
            'source33_qualified':False,'original35_qualified':False,
            'global_ownership_qualified':False,'default_changed':False}
    def bind(path,expected=None):
        path=path.resolve(strict=True)
        assert path.is_file() and not path.is_symlink()
        before=physical(path);raw=path.read_bytes();after=physical(path)
        assert before==after
        assert expected is None or sha(raw)==expected
        record={**pin(raw),'physical':before}
        assert str(path) not in inputs or inputs[str(path)]==record
        inputs[str(path)]=record;inputs_raw[str(path)]=raw
        return raw
    try:
        own=bind(Path(__file__))
        request_raw=bind(args.request)
        request=json.loads(request_raw)
        assert request['schema']=='heptatorch.6120-pure-placement-request.v1'
        assert request['source_sha256']==SOURCE_SHA and request['manifest_sha256']==MANIFEST_SHA
        assert request['limits']==LIMITS and request['core_function_count']==3829
        bpath=basis/'tools/current_runtime/build.py';braw=bind(bpath,BUILDER_SHA)
        spec=importlib.util.spec_from_file_location('unchanged_builder',bpath)
        B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
        assert B.LIMITS==LIMITS
        inspector=basis/'tools/stack_budget/inspect_stack.py'
        iraw=bind(inspector,INSPECTOR_SHA)
        src=basis/'tools/current_runtime/source'
        mraw=bind(src/'manifest.json',MANIFEST_SHA)
        old_manifest=json.loads(mraw,object_pairs_hook=B.unique_object)
        raw,old_units,old_summary=B.check_sources(old_manifest,src,bind)
        assert sha(raw)==SOURCE_SHA and old_summary['functions']==3829 and len(old_units)==31
        units={e['name']:(e,u,p) for e,u,p in old_units}
        bodies={};where={};providers={};orders={}
        for e,u,p in old_units:
            name=e['name'];orders[name]=list(p['definitions'])
            for exported in p['exports']:
                assert exported not in providers
                providers[exported]=p['definitions'][exported]
            if name not in B.SUPPORT:
                for fn,body in p['definitions'].items():
                    assert fn not in bodies
                    bodies[fn]=body;where[fn]=name
        assert len(bodies)==3829
        new_where=dict(where);seen=set();moves=request['moves']
        for move in moves:
            fn=move['function'];a=move['from'];b=move['to']
            assert fn not in seen and fn!='main';seen.add(fn)
            assert a!=b and a not in B.SUPPORT and b not in B.SUPPORT
            assert a in units and b in units and where[fn]==a
            assert pin(bodies[fn])==move['body']
            new_where[fn]=b
        changed={m['from'] for m in moves}|{m['to'] for m in moves}
        target=out/'candidate';target_src=target/'tools/current_runtime/source'
        write(target/'tools/current_runtime/build.py',braw,stat.S_IMODE(bpath.stat().st_mode))
        write(target/'tools/stack_budget/inspect_stack.py',iraw,stat.S_IMODE(inspector.stat().st_mode))
        write(target_src/old_manifest['runtime']['path'],raw,stat.S_IMODE((src/old_manifest['runtime']['path']).stat().st_mode))
        candidate_units={};inverse_units={};unit_change=[]
        for entry,old_raw,parsed in old_units:
            name=entry['name']
            if name not in changed:
                new_raw=old_raw
                after_order=orders[name]
            else:
                assert name not in B.SUPPORT
                after_order=[fn for fn in orders[name] if new_where[fn]==name]
                after_order+=sorted(fn for fn in bodies if new_where[fn]==name and where[fn]!=name)
                assert len(after_order)==len(set(after_order)) and after_order
                local=set(after_order)
                needed={x.decode('ascii') for fn in after_order for x in B.CALL.findall(bodies[fn])}-local
                headers=[]
                for fn in sorted(needed):
                    m=B.HEADER.match(providers[fn]);assert m
                    headers.append(b'fn '+m[1]+b'('+m[2]+b') -> ('+m[3]+b') effects('+m[4]+b') external()\n')
                first=old_raw.split(b'\n',1)[0]+b'\n'
                new_raw=first+b'exports('+','.join(after_order).encode()+b')\n'+b''.join(headers)+b''.join(bodies[fn] for fn in after_order)
            candidate_units[name]=new_raw
            write(target_src/entry['path'],new_raw,stat.S_IMODE((src/entry['path']).stat().st_mode))
            if name not in B.SUPPORT:
                first_body=parsed['definitions'][orders[name][0]]
                offset=old_raw.find(first_body)
                assert offset>0 and old_raw[offset:]==b''.join(parsed['definitions'][fn] for fn in orders[name])
                inverse_units[name]={'prefix_utf8':old_raw[:offset].decode('ascii'),'definition_order':orders[name],
                                     'before':pin(old_raw),'after':pin(new_raw)}
            else:
                assert new_raw==old_raw
            unit_change.append({'name':name,'changed':new_raw!=old_raw,'before':pin(old_raw),'after':pin(new_raw)})
        manifest_replacements=[]
        def replace_manifest(old,new):
            nonlocal mraw
            assert mraw.count(old)==1
            mraw=mraw.replace(old,new,1)
            manifest_replacements.append({'before_utf8':old.decode(),'after_utf8':new.decode()})
        old_name=json.dumps(old_manifest['name']).encode()
        new_name=json.dumps(old_manifest['name']+'-whole-function-capacity6120-v1').encode()
        replace_manifest(old_name,new_name)
        assert 'expected_native_sha256' not in old_manifest
        for entry,old_raw,parsed in old_units:
            if candidate_units[entry['name']]!=old_raw:
                assert 'expected_object_sha256' not in entry
                replace_manifest(entry['sha256'].encode(),sha(candidate_units[entry['name']]).encode())
        new_manifest=json.loads(mraw,object_pairs_hook=B.unique_object)
        assert new_manifest['runtime']==old_manifest['runtime']
        write(target_src/'manifest.json',mraw)
        write(out/'request.json',request_raw)
        write(out/'unit-inverse.json',jbytes(inverse_units))
        write(out/'manifest-inverse.json',jbytes({'before':pin(inputs_raw[str((src/'manifest.json').resolve())]),
              'after':pin(mraw),'replacements':manifest_replacements}))
        # This unchanged checker validates every source byte, complete coverage,
        # all exported/imported signatures and effects, and the full module DAG.
        new_raw,new_units,new_summary=B.check_sources(new_manifest,target_src,B.read_file)
        assert new_raw==raw
        new_core={}
        for entry,unit_raw,parsed in new_units:
            if entry['name'] in B.SUPPORT:
                assert unit_raw==units[entry['name']][1]
            else:
                for fn,body in parsed['definitions'].items():
                    assert fn not in new_core and body==bodies[fn]
                    new_core[fn]=body
        assert new_core.keys()==bodies.keys()
        for name,inv in inverse_units.items():
            restored=inv['prefix_utf8'].encode()+b''.join(new_core[fn] for fn in inv['definition_order'])
            assert restored==units[name][1]
        restored_manifest=mraw
        for change in reversed(manifest_replacements):
            a=change['after_utf8'].encode();b=change['before_utf8'].encode()
            assert restored_manifest.count(a)==1
            restored_manifest=restored_manifest.replace(a,b,1)
        assert restored_manifest==inputs_raw[str((src/'manifest.json').resolve())]
        def resources(uu):
            result={};external=0
            for e,u,p in uu:
                count=sum(1 for body in p['definitions'].values() for target in B.CALL.findall(body)
                          if target.decode('ascii') not in p['definitions'])
                external+=count
                result[e['name']]={'source_bytes':len(u),'definitions':len(p['definitions']),
                   'imports':len(p['imports']),'signatures':len(p['signatures']),
                   'instructions':p['instructions'],'blocks':p['blocks'],'external_calls':count,
                   'instruction_headroom':8192-p['instructions'],'signature_headroom':256-len(p['signatures']),
                   'block_headroom':2560-p['blocks']}
            return result,external
        before_resource,before_calls=resources(old_units);after_resource,after_calls=resources(new_units)
        assert before_calls==32614 and after_calls<=32768
        assert after_calls==request['expected_external_calls']
        assert after_calls<before_calls
        assert after_resource['scan3920v1_03']['instructions']<=request['maximum_unit03_instructions']
        for unit,maximum in request.get('maximum_signatures',{}).items():
            assert after_resource[unit]['signatures']<=maximum
        body_pins={fn:{**pin(body),'before_unit':where[fn],'after_unit':new_where[fn]} for fn,body in bodies.items()}
        write(out/'whole-function-pins.json',jbytes(body_pins))
        for path,expected in inputs.items():
            pth=Path(path)
            assert physical(pth)==expected['physical']
            assert pth.read_bytes()==inputs_raw[path]
        write(out/'inputs-before.json',jbytes(inputs));write(out/'inputs-after.json',jbytes(inputs))
        report.update(status='PASS_SOURCE_ONLY_COMPLETE_BODY_UNIT_MANIFEST_INVERSE',
                      source_sha256=SOURCE_SHA,source_bytes=len(raw),manifest=pin(mraw),
                      core_functions=3829,units=31,whole_bodies_byte_identical=3829,
                      support_units_byte_identical=sorted(B.SUPPORT),moves=moves,
                      unchanged_limits=LIMITS,all_14_limits_unchanged=True,
                      baseline_summary=old_summary,candidate_summary=new_summary,
                      before_resources=before_resource,after_resources=after_resource,
                      baseline_external_calls=before_calls,external_calls=after_calls,
                      external_call_headroom=32768-after_calls,
                      full_unit_inverses=31,manifest_inverse_byte_exact=True,
                      all_inputs_physical_and_bytes_unchanged=True,input_count=len(inputs),unit_changes=unit_change,
                      elapsed_seconds=time.monotonic()-started,
                      unexecuted_cold_gates=['compiler acceptance','object bytes','link bytes','image bytes','object stack and longest path'])
        write(out/'report.json',jbytes(report))
        print(json.dumps({k:report[k] for k in ['status','source_sha256','core_functions','units','external_calls','external_call_headroom','elapsed_seconds']}))
        return 0
    except Exception as exc:
        report.update(status='FAIL_SOURCE_ONLY',error_type=type(exc).__name__,error=str(exc),elapsed_seconds=time.monotonic()-started)
        write(out/'inputs-at-failure.json',jbytes(inputs))
        write(out/'report.json',jbytes(report))
        raise

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--basis',type=Path,required=True);a.add_argument('--request',type=Path,required=True)
    a.add_argument('--output',type=Path,required=True)
    raise SystemExit(run(a.parse_args()))
