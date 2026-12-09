#!/usr/bin/env python3
"""Full physical captures for512 additional finite-input ELU reference cases.

Two independently rebuilt native images are admitted byte-for-byte. No Torch is
executed here: all expected bytes are from the immutable strict reference capture.
The subsequent replay reuses these frozen numerical assertions while independently
decoding and binding every saved public frame and physical owner.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import time
import traceback
from types import SimpleNamespace

HERE=Path(__file__).resolve().parent
COMPONENT=HERE.parent
REPOSITORY=COMPONENT.parents[2]
PILOT='f9cb2f30e69e631cb0a74a4c0c655ae7981d3dc5130a107bc486197b3c4052c7'
CASES='6c9ad2d84aba5d5a77af66a923b26cf7a4e44bfd0956f9003af033c2938e09df'
OBSERVATIONS='7cdda2d83d61c80a79c48804014bada348f304c98ee706618a056f320cd8fa56'
REFERENCE_REPORT='a00fcb96610c4f0680e5f335717d527a014875c21d2472ae83256ff98bae50ab'
OLD_REFERENCE=REPOSITORY.parent/'elu-reference-probe-v1'
OLD_CASES='ba925aa6522f85bba0c6994e226e910853a48eb48f8ca805aff4d68f42679464'
OLD_OBSERVATIONS='3e1d684a3e5cc3a99025a8151abafa2529e39ad404750daf418325dbb6b83a89'
HELPERS='9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7'
SOURCE='05fb69d8a2ef9e863b9af659fe2acc55a0bdd7746091d4b491543e24f97cfe4d'
NATIVE='1f67b44c5e1626c0496efa27ae1bfde7d43d8d3f069082ad2bce5b7be07b2611'
BATCH=32
EXPECTED_CASES=512
EXPECTED_NATIVE_FRAMES=9520

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def read(path,wanted=None):
    path=Path(path)
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1,'regular single-link input')
    raw=path.read_bytes();need(wanted is None or sha(raw)==wanted,'input identity '+str(path));return raw
def dump(path,value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(path,name,wanted=None):
    raw=read(path,wanted);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def helpers():
    q=load(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
           'elu_complete_frozen_public_capture',HELPERS)
    return q,q.helpers()
def references(directory):
    cr=read(directory/'cases.json',CASES);rr=read(directory/'observations.jsonl',OBSERVATIONS)
    report=json.loads(read(directory/'report.json',REFERENCE_REPORT))
    need(report['status']=='PASS_FIXED_TORCH_ELU_OBSERVATION_CAPTURE'
         and report['cases']==2048 and report['forward_successes']==1952 and report['forward_refusals']==96
         and report['additional_finite_cases']==512 and report['additional_observed_element_lanes']==131584
         and report['additional_unique_negative_words']==4112 and report['original1536_fixtures_and_observations_exact'] is True
         and report['installed_reference_custody'] and report['original_eleven_checks_unchanged']
         and report['backend']=='AVX2' and report['threads']==1,'complete actual strict extended2048 capture')
    cases=json.loads(cr);rows=[json.loads(x)for x in rr.splitlines()]
    old_cases=json.loads(read(OLD_REFERENCE/'cases.json',OLD_CASES))
    old_rows=[json.loads(x)for x in read(OLD_REFERENCE/'observations.jsonl',OLD_OBSERVATIONS).splitlines()]
    need(len(cases)==len(rows)==2048 and rr.endswith(b'\n') and cases[:1536]==old_cases
         and rows[:1536]==old_rows,'all original1536 declarations and new strict observations preserved')
    selected_cases,selected_rows=cases[1536:],rows[1536:]
    need(len(selected_cases)==len(selected_rows)==512 and all(c['length']==257 for c in selected_cases)
         and all('output_hex'in r and 'forward_exception'not in r for r in selected_rows),
         'all512 additional finite-input forward/backward cases')
    need([c['index']for c in selected_cases]==list(range(1536,2048))
         and [r['index']for r in selected_rows]==list(range(1536,2048)),
         'explicit original reference indices1536 through2047')
    return selected_cases,selected_rows
def verify_case_body():
    original=read(HERE/'pilot_captured.py',PILOT).decode()
    begin=original.index('            baseline=life.counts')
    end=original.index('            if len(completed)%64==0:',begin)
    source=read(Path(__file__).resolve()).decode()
    begin_new=source.index('    baseline=life.counts',source.index('def run_case('))
    end_new=source.index('    return completed[0],',begin_new)
    transformed=source[begin_new:end_new]
    restored=''.join('        '+line if line.strip() else line for line in transformed.splitlines(keepends=True))
    seed_before="struct.pack('<I',0xffc000ef)"
    seed_after="struct.pack('<I',case.get('broadcast_word',0xffc000ef))"
    need(restored.count(seed_after)==1,'one explicit declared-broadcast-seed adaptation')
    restored=restored.replace(seed_after,seed_before,1)
    need(restored==original[begin:end],'entire original per-case body after one explicit seed-word inverse')
    return dict(original_pilot_sha256=PILOT,case_block_sha256=sha(original[begin:end].encode()),
                original_case_block_bytes=len(original[begin:end].encode()),
                every_original_case_assertion_preserved=True,indent_only_case_extraction=False,
                declared_broadcast_seed_word_explicit=True,entire_case_inverse_exact=True)
def run_case(case,reference,native,ctx,output):
    wire,prod,count,life,Memory,old=(ctx[k] for k in ('wire','prod','count','life','Memory','old'))
    a=SimpleNamespace(output=output)
    forward=backward=refused=0;completed=[]
    active={'case':case,'reference':reference,'native':{}}
    dump(output/'current-case.json',active)
    baseline=life.counts(native.owner(),Memory)
    n,stride=case['length'],case['input_stride']
    root_raw=bytes.fromhex(reference['physical_input_hex']);width=len(root_raw)//4
    need(width==(0 if n==0 else (n-1)*stride+1),'declared complete physical source extent')
    root=prod.create(wire,native,0,(width,),root_raw,1)
    root_meta=prod.meta(wire,native,root)
    view=native.run([old.view_packet(wire,root,(n,),(stride,),0)])[0]['value']
    view_meta=prod.meta(wire,native,view)
    need(native.run([(93,view)])[0]['value']==1,'retain the actual public input view')
    before=native.owner()
    status,records=wire.parse(native.exchange(wire.packet([(3,65545,view,case['alpha_u64'])])))
    active['native']['forward_status']=status
    if 'forward_exception' in reference:
        need(status==1 and records==[] and native.owner()==before,'finite alpha overflow rejects with complete owner rollback')
        refused+=1
    else:
        need(status==0 and len(records)==1 and records[0]['opcode']==3,'actual native ELU forward success')
        output=records[0]['value'];meta=prod.meta(wire,native,output)
        physical,node=prod.physical(native,Memory,output,meta)
        logical=native.run([(98,output,0,n)])[0]
        active['native'].update(output_meta=meta,output_physical_hex=physical.hex(),output_logical_hex=logical['payload'].hex())
        dump(a.output/'current-case.json',active)
        need(meta['rank']==1 and tuple(meta['shape'][:1])==(n,) and tuple(meta['strides'][:1])==tuple(reference['output']['strides'])
             and meta['numel']==n and meta['storage_offset']==0 and meta['storage_bytes']==4*n
             and meta['requires_grad']==1 and meta['version']==0 and node[72]==0
             and meta['storage_id'] not in (root_meta['storage_id'],view_meta['storage_id'])
             and meta['version_id'] not in (root_meta['version_id'],view_meta['version_id']),
             'actual complete fresh F32 ELU output metadata')
        need(logical['value']==n and physical==logical['payload']==bytes.fromhex(reference['output_hex']),
             'exact fixed-Torch forward physical and logical F32 words')
        forward+=1
        if case['seed_mode']=='broadcast':
            seed_root=prod.create(wire,native,0,(1,),struct.pack('<I',case.get('broadcast_word',0xffc000ef)),0)
            seed=native.run([old.view_packet(wire,seed_root,(n,),(0,),0)])[0]['value']
            seed_handles=[seed,seed_root]
        else:
            seed=prod.create(wire,native,0,(n,),bytes.fromhex(reference['seed_hex']),0)
            seed_handles=[seed]
        need(native.run([(29,output,seed)])[0]['value']==1,'actual native first backward')
        root_gradient=native.run([(11,root)])[0]
        retained=native.run([(91,view)])[0]['value'];retained_meta=prod.meta(wire,native,retained)
        retained_raw,retained_node=prod.physical(native,Memory,retained,retained_meta)
        retained_logical=native.run([(98,retained,0,n)])[0]
        active['native'].update(root_gradient_hex=root_gradient['payload'].hex(),retained_gradient_hex=retained_logical['payload'].hex())
        dump(a.output/'current-case.json',active)
        need(root_gradient['value']==width and root_gradient['payload']==bytes.fromhex(reference['root_gradient_hex']),
             'exact full root cotangents including strided storage holes')
        need(retained_logical['value']==n and retained_raw==retained_logical['payload']==bytes.fromhex(reference['retained_gradient_hex'])
             and retained_meta['numel']==n and retained_meta['requires_grad']==0 and retained_node[72]==0,
             'exact actual retained input-view cotangents')
        need(prod.meta(wire,native,root)==root_meta and prod.physical(native,Memory,root,root_meta)[0]==root_raw,
             'ELU and backward preserve complete original source storage and version')
        released=native.run([(41,h) for h in [retained,output,*seed_handles]])
        need(all(r['value']==1 for r in released),'every output/gradient/seed release succeeds')
        backward+=1
    need(prod.meta(wire,native,root)==root_meta and prod.physical(native,Memory,root,root_meta)[0]==root_raw,
         'source unchanged after success or refusal')
    releases=native.run([(41,view),(41,root)])
    need(all(r['value']==1 for r in releases),'public root and view release succeed')
    terminal=life.counts(native.owner(),Memory);life.assert_results(baseline,terminal,0)
    completed.append(dict(index=case['index'],forward_status=status,forward_success='output_hex' in reference,
                          output_hex=active['native'].get('output_logical_hex'),root_gradient_hex=active['native'].get('root_gradient_hex'),
                          retained_gradient_hex=active['native'].get('retained_gradient_hex'),cleanup=terminal))
    return completed[0],dict(forwards=forward,backwards=backward,alpha_refusals=refused)

def verify_build(common,directory):
    built,_=common.admit_build(REPOSITORY,directory)
    source=read(directory/'runtime.hepta',SOURCE);native=read(directory/'heptatorch',NATIVE)
    need(built['status']=='PASS_NATIVE_BUILD_ONLY' and built['source_sha256']==SOURCE
         and built['native_sha256']==NATIVE and built['functions']==994
         and built['units_planned']==21 and len(built['units'])==21 and built['objects_reused'] is False,
         'actual complete fresh994 build admission')
    for unit in built['units']:
        read(directory/(unit['name']+'.hepta'),unit['source_sha256'])
        obj=read(directory/(unit['name']+'.o'),unit['object_sha256'])
        need(len(obj)==unit['object_bytes'],'complete actual object extent')
    return built,source,native

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('build-first','build-second','parent-source','reference','output'):
        p.add_argument('--'+name,type=lambda s:Path(s).absolute(),required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    need(__debug__ and not sys.flags.optimize,'assertions enabled')
    q,ctx=helpers();wire,prod,count,life,Memory=(ctx[k] for k in ('wire','prod','count','life','Memory'))
    common=load(REPOSITORY/'tools/current_runtime/unified_cpu/qualify.py','elu_complete_admission',
      '4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b')
    project=load(COMPONENT/'project.py','elu_complete_project')
    b1,source,image=verify_build(common,a.build_first);b2,source2,image2=verify_build(common,a.build_second)
    need(a.build_first!=a.build_second and source==source2 and image==image2 and b1['units']==b2['units'],
         'two distinct cold build directories with every object/source and native byte equal')
    proof=project.verify(read(a.parent_source,project.FIXED858),source)
    need(proof['complete_source_inverse_chain_verified'],'full fixed858-to972-to994 source inverse')
    dump(a.output/'source-admission.json',proof)
    derivation=verify_case_body();dump(a.output/'case-body-preservation.json',derivation)
    cases,rows=references(a.reference)
    watched=project.verify_inputs(REPOSITORY)
    for module in (q,common,*ctx['modules']):
        path=Path(module.__file__).resolve();watched[path]=read(path)
    for path in (Path(__file__).resolve(),HERE/'pilot_captured.py',
                 a.reference/'cases.json',a.reference/'observations.jsonl',a.reference/'report.json',
                 OLD_REFERENCE/'cases.json',OLD_REFERENCE/'observations.jsonl'):
        watched[path]=read(path)
    snap=a.output/'source-inputs';snap.mkdir();manifest=[]
    for path,raw in sorted(watched.items(),key=lambda x:str(x[0])):
        dst=snap/(sha(raw)+'.bin')
        if dst.exists():need(dst.read_bytes()==raw,'source digest collision')
        else:dst.write_bytes(raw)
        manifest.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),snapshot=str(dst.relative_to(a.output))))
    dump(a.output/'source-input-manifest.json',manifest)
    owners=q.Owners(a.output);Capture=q.capture_session_class(wire)
    completed=[];processes=[];totals=dict(forwards=0,backwards=0,alpha_refusals=0)
    start=time.monotonic();native=None
    try:
        for group,first in enumerate(range(0,512,BATCH)):
            directory=a.output/('native-%03d'%group)
            native=Capture(a.build_first/'heptatorch',directory,owners)
            count.initialize(prod,wire,native,Memory,life)
            for index in range(first,min(first+BATCH,512)):
                case,reference=cases[index],rows[index]
                need(case['index']==reference['index']==len(completed)+1536,'fixed additional512 reference fixture order')
                native.phase='case-%04d'%index
                result,counts=run_case(case,reference,native,ctx,a.output)
                completed.append(result)
                for key in totals:totals[key]+=counts[key]
            native.phase='terminal-public-audit'
            need(native.run([(53,)])[0]['value']==1,'final public owner audit')
            native.finish()
            need(native.exit_code==0 and native.input is native.output is native.stderr is None,
                 'actual native success and both original frozen EOF assertions')
            proc=dict(path=directory.name,pid=native.pid,frames=native.frames,first_case=first,cases=min(BATCH,512-first),
                      native_sha256=NATIVE,source_sha256=SOURCE)
            for name,key in (('requests.frames.bin','requests'),('responses.frames.bin','responses'),
                             ('owner-events.jsonl','owner_events'),('transport.json','transport'),('native-terminal.json','terminal')):
                raw=read(directory/name);proc[key+'_sha256']=sha(raw);proc[key+'_bytes']=len(raw)
            processes.append(proc)
            dump(a.output/'native-processes.json',processes);dump(a.output/'partial-cases.json',completed)
            dump(a.output/'progress.json',dict(completed=len(completed),declared=512,seconds=time.monotonic()-start))
            print(json.dumps(dict(completed=len(completed),declared=512,native_processes=len(processes),seconds=time.monotonic()-start)),flush=True)
            native=None
        need(totals==dict(forwards=512,backwards=512,alpha_refusals=0),'all declared additional finite-input forward/backward cases')
        frames=sum(x['frames'] for x in processes)
        need(len(processes)==16 and frames==EXPECTED_NATIVE_FRAMES and len({x['pid']for x in processes})==16,
             'sixteen children:256 contiguous18-frame cases,256 broadcast19-frame cases,and16 initializer/audit triplets')
        need(all(read(p)==raw for p,raw in watched.items()),'all current executed sources and reference captures unchanged')
        dump(a.output/'cases.json',completed)
        owner_manifest=dict(schema='heptatorch.physical-owner-captures.v1',files=owners.records,
           count=len(owners.records),raw_bytes=sum(x['bytes']for x in owners.records.values()),
           compressed_bytes=sum(x['compressed_bytes']for x in owners.records.values()))
        dump(a.output/'owner-manifest.json',owner_manifest)
        result=dict(schema='heptatorch.parameterized-elu-additional512-physical.v1',
            status='PASS_ADDITIONAL512_NATIVE_WITH_COMPLETE_PUBLIC_FRAMES_AND_PHYSICAL_CAPTURES',
            cases=512,original_reference_first_index=1536,original_reference_last_index=2047,
            additional_input_lanes=131584,original1536_reexecuted_by_this_gate=False,**totals,source_sha256=SOURCE,native_sha256=NATIVE,functions=994,objects=21,
            actual_cold_builds=2,build_first_sha256=sha(read(a.build_first/'build.json')),
            build_second_sha256=sha(read(a.build_second/'build.json')),all21_objects_read_and_equal=True,
            native_frames=frames,native_processes=16,all_native_exit_zero_and_both_EOF=True,
            owner_files=owner_manifest['count'],owner_raw_bytes=owner_manifest['raw_bytes'],
            owner_compressed_bytes=owner_manifest['compressed_bytes'],source_inputs=len(manifest),
            source_input_manifest_sha256=sha(read(a.output/'source-input-manifest.json')),
            owner_manifest_sha256=sha(read(a.output/'owner-manifest.json')),
            native_processes_sha256=sha(read(a.output/'native-processes.json')),cases_sha256=sha(read(a.output/'cases.json')),
            case_body_preservation_sha256=sha(read(a.output/'case-body-preservation.json')),
            reference_cases_sha256=CASES,reference_observations_sha256=OBSERVATIONS,reference_report_sha256=REFERENCE_REPORT,
            native_executed=True,Torch_executed_by_this_gate=False,previous_captured_strict_reference_used=True,
            physical_owner_snapshots_saved=True,independent_physical_replay_completed=False,
            wider_ELU_geometry_and_lifecycle_qualification_claimed=False,complete_archive_verified=False,
            full_pytorch_rewrite_complete=False,seconds=time.monotonic()-start)
        dump(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/'partial-cases.json',completed)
        dump(a.output/'failure.json',dict(status='FAIL',completed=len(completed),traceback=traceback.format_exc(),
                                        numerical_scope_not_falsely_qualified=True))
        raise
    finally:
        if native is not None and native.poll() is None:native.finish()

if __name__=='__main__':main()
