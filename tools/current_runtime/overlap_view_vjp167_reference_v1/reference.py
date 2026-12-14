#!/usr/bin/env python3
"""SOURCE-bound fixed-wheel measurement of all fixed48 seeded VJP recipes.

This coordinator is new code. The strict start/finish and custody modules are
the complete, unchanged previously executed framework, loaded at their original
paths. No SOURCE, model, compiler, native or prior forward result is an oracle.
"""
from pathlib import Path
import argparse, fcntl, hashlib, importlib.util, json, os, stat, sys, traceback

def boot(args):
    root=Path(__file__).resolve().parent
    if Path(args.contract)!=root/'reference-contract.json':raise ValueError('exact package contract path')
    raw=Path(args.contract).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=args.expected_contract_sha256:raise ValueError('whole static contract SHA')
    c=json.loads(raw);path=root/'admission.py';b=path.read_bytes();row=c['local_inputs']['admission.py']
    if len(b)!=row['bytes'] or hashlib.sha256(b).hexdigest()!=row['sha256']:
        raise ValueError('whole admission source pin')
    spec=importlib.util.spec_from_file_location('overlap_vjp167_admission',path)
    ad=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ad
    exec(compile(b,str(path),'exec',dont_inherit=True,optimize=0),ad.__dict__)
    ad.contract(c);ad.stable(path,row)
    own,_=ad.stable(Path(__file__),c['local_inputs']['reference.py'])
    ad.need(hashlib.sha256(own).hexdigest()==args.expected_script_sha256,'exact supervisor script')
    ad.need(Path(args.output)==Path(c['paths']['oracle_output']) and
            Path(args.oracle_lock)==Path(c['paths']['oracle_lock']) and
            Path(args.activation)==Path(c['paths']['activation']), 'exact reference namespaces')
    return ad,root,raw,c

def validate_record(ad,row,spec):
    ad.need(row['spec']==spec and row['implementation_domain']==spec['implementation_domain'] and
            row['forward_reference_credit'] is False, 'every original recipe has an independent record')
    ad.need(row['status'] in ('ok','error') and 'release' in row,'complete observation or exact error plus release')
    if row['status']=='ok':
        ad.need(row['stage']=='complete' and set(row['raw_gradient17'])==ad.SNAPSHOT_KEYS and
                set(row['export_gradient17'])==ad.SNAPSHOT_KEYS,'raw and normalized gradient separately observed')
    else:
        ad.need(set(row['error'])=={'type','message','traceback'} and
                row['stage'] in ('construction','backward','gradient_export'),'complete original error observation')
    count=0
    def visit(value):
        nonlocal count
        if isinstance(value,dict):
            if 'physical_hex' in value and 'logical_hex' in value:
                ad.need(set(value)==ad.SNAPSHOT_KEYS,'all17 snapshot fields')
                raw=bytes.fromhex(value['physical_hex']);logical=bytes.fromhex(value['logical_hex'])
                ad.need(len(raw)==value['storage_bytes'] and
                        len(logical)==value['numel']*value['element_width'], 'whole physical and logical bytes')
                count+=1
            for child in value.values():visit(child)
        elif isinstance(value,list):
            for child in value:visit(child)
    visit(row)
    return count

def main(args):
    ad,root,contract_raw,c=boot(args)
    ad.need('torch' not in sys.modules and sys.version_info[:2]==(3,12) and
            sys.flags.isolated and not sys.flags.no_site and sys.flags.dont_write_bytecode and
            not sys.flags.optimize and str(Path.cwd().resolve())==c['repository'],
            'original fresh isolated CPython3.12 before Torch')
    for name,value in c['oracle_environment'].items():
        ad.need(os.environ.get(name)==value,'original explicit CPU environment '+name)
    ad.need(str(Path(sys.executable).resolve())==c['python']['path'],'same original dedicated Python')
    _,python_before=ad.stable(sys.executable,c['python'])
    activation_raw,activation_meta=ad.stable(args.activation,{'sha256':args.expected_activation_sha256,'mode':0o600})
    source=ad.bind_actual_source(root,c,contract_raw,activation_raw)
    before=ad.source_manifest(root,c)
    for expected in c['custody']['fixed_runtime_inputs'].values():
        _,runtime_meta=ad.stable(expected['path'],expected)
        before[expected['path']]=runtime_meta
    before[str(Path(args.activation).absolute())]=activation_meta
    before.update({row['path']:row for row in source['physical'].values()})
    ad.need(not Path(args.output).exists() and not Path(args.output).is_symlink(),'fresh reference output')
    framework=c['framework']
    common=ad.load(framework['common']['path'],'overlap_vjp167_common',framework['common'])
    common.runtime_guard()
    strict=ad.load(framework['strict']['path'],'overlap_vjp167_strict',framework['strict'])
    custody=ad.load(framework['custody']['path'],'overlap_vjp167_custody',framework['custody'])
    helpers=ad.load(framework['helpers']['path'],'overlap_vjp167_helpers',framework['helpers'])
    recipes=ad.load(root/'recipes.py','overlap_vjp167_recipes',c['local_inputs']['recipes.py'])
    observer=ad.load(root/'observer.py','overlap_vjp167_observer',c['local_inputs']['observer.py'])
    rows=recipes.rows();raw_rows=b''.join(ad.encode(row,compact=True) for row in rows)
    ad.need(raw_rows==(root/'recipes48.jsonl').read_bytes() and ad.identity(raw_rows)==c['recipes']
            and len(rows)==48,'whole fixed48 input sequence before any Torch operation')
    output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    cache=output/'NO_BYTECODE_CACHE';sys.pycache_prefix=str(cache)
    bind,sources=common.source_capture(output)
    for path,row in before.items():bind(path,row['sha256'])
    bind(args.activation,activation_meta['sha256'])
    for row in source['physical'].values():bind(row['path'],row['sha256'])
    discovered=helpers.witness.source_inventory([ad,common,strict,custody,helpers,recipes,observer,*list(sys.modules.values())])
    ad.need(set(map(str,discovered))<=set(before),'no undeclared imported repository Python source')
    for path,raw in discovered.items():
        ad.need(bind(path,before[str(path)]['sha256'])==raw,'whole actual imported source bytes')
    ad.write(output/'source-input-manifest.json',ad.encode(sources))
    ad.write(output/'source-admission.json',ad.encode(source))
    state=dict(strict=strict,custody=custody,sources=sources,cache=cache)
    _,lock_before=ad.stable(args.oracle_lock,{'bytes':0})
    lock_fd=os.open(args.oracle_lock,os.O_RDWR|os.O_NOFOLLOW)
    finished=False
    lock=os.fdopen(lock_fd,'r+b')
    try:
        fcntl.flock(lock,fcntl.LOCK_EX)
        ad.need(ad.fields(os.fstat(lock.fileno()))=={k:lock_before[k] for k in ad.fields(os.fstat(lock.fileno()))},
                'same original physical oracle lock')
        torch=strict.start_oracle(state,output)
        records=[];snapshots=0;obs=output/'observations.jsonl'
        with obs.open('xb') as stream:
            for spec in rows:
                # No implementation-domain branch; unsupported labels are still measured.
                row=observer.observe_one(torch,spec)
                snapshots+=validate_record(ad,row,spec)
                encoded=ad.encode(row,compact=True);stream.write(encoded);stream.flush()
                records.append(dict(index=spec['index'],status=row['status'],stage=row['stage'],
                    implementation_domain=spec['implementation_domain'],record=ad.identity(encoded)))
        receipt=strict.finish_oracle(state,output);finished=True
        ad.recheck(before)
        ad.need(ad.stable(sys.executable,c['python'])[1]==python_before,'whole interpreter unchanged')
        ad.need(ad.stable(args.oracle_lock,{'bytes':0})[1]==lock_before,'original lock unchanged')
        ad.stable(args.activation,activation_meta)
        for row in source['physical'].values():ad.stable(row['path'],row)
        observations_raw,_=ad.stable(obs)
        ad.need(len(records)==48 and [row['index'] for row in records]==list(range(48)),
                'every fixed48 has one complete observation')
        result=dict(schema='heptatorch.overlap-vjp167.fixed48-reference-report.v2',
            status='PASS_REFERENCE_CAPTURE_FIXED48',source_contract=ad.identity(contract_raw),
            source_admission=source,recipes=ad.identity(raw_rows),
            observations=ad.identity(observations_raw),rows=records,cases=48,
            observed_successes=sum(row['status']=='ok' for row in records),
            observed_errors=sum(row['status']=='error' for row in records),
            snapshot_count=snapshots,observed_fields=snapshots*17,
            raw_gradient_and_export_metadata_observed_separately=True,
            implementation_labels_never_filter_reference=True,
            receipt=receipt,python=python_before,oracle_lock=lock_before,
            old_forward_credit=False,fixed48_HIA_model_replayed=False,
            native_executed=False,compiler_executed=False,HIA_executed=False,
            mathematical_VJP_and_export_metadata_compared=False,
            actual_native=None,root_reference_review=None)
        ad.write(output/'report.json',ad.encode(result))
        print(ad.encode(result,compact=True).decode(),end='',flush=True)
        return result
    except BaseException as exc:
        original=traceback.format_exc();finish_error=None
        if 'wheel' in state and not finished:
            try:strict.finish_oracle(state,output)
            except BaseException:finish_error=traceback.format_exc()
        failure=dict(schema='heptatorch.overlap-vjp167.reference-failure.v1',
            type=type(exc).__name__,message=str(exc),traceback=original,
            custody_finish_error=finish_error,partial_outputs_preserved=True,
            no_retry_key_created=True,native_executed=False,HIA_executed=False)
        ad.write(output/'failure.json',ad.encode(failure))
        raise
    finally:
        lock.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('contract','expected-contract-sha256','expected-script-sha256','activation',
                 'expected-activation-sha256','output','oracle-lock'):
        p.add_argument('--'+name,required=True)
    main(p.parse_args())
