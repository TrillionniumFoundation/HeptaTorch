#!/usr/bin/env python3
"""Compare one development HIA image to all1536 already captured fixed-Torch cases.

This development gate executes no Torch and claims no fresh reference execution,
second cold build, complete physical-owner replay, or full integration qualification.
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

HERE=Path(__file__).resolve().parent
COMPONENT=HERE.parent
REPOSITORY=COMPONENT.parents[2]
CASES='ba925aa6522f85bba0c6994e226e910853a48eb48f8ca805aff4d68f42679464'
OBSERVATIONS='3e1d684a3e5cc3a99025a8151abafa2529e39ad404750daf418325dbb6b83a89'
REFERENCE_REPORT='60571277c5efa346982558a5dfa59ff0180beb83f26f4217fc42f174a98d1dde'

def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def read(path,wanted=None):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink==1,'regular single-link input')
    raw=path.read_bytes();need(wanted is None or sha(raw)==wanted,'input identity '+str(path));return raw
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def load(path,name,wanted=None):
    raw=read(path,wanted);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__);return module
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('build','parent-source','reference','output'):p.add_argument('--'+name,type=lambda s:Path(s).absolute(),required=True)
    p.add_argument('--expected-source-sha256',required=True);p.add_argument('--expected-native-sha256',required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    need(__debug__ and not sys.flags.optimize,'assertions enabled')
    q=load(REPOSITORY/'tools/current_runtime/empty_saved_view_lifetime/qualify.py','elu_pilot_bound_helpers',
        '9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7')
    ctx=q.helpers();wire,prod,count,life,Memory,old=(ctx[k] for k in ('wire','prod','count','life','Memory','old'))
    common=load(REPOSITORY/'tools/current_runtime/unified_cpu/qualify.py','elu_pilot_common',
        '4e39fabfcdf2975b40f024420163e1af02926e98b17f9de1b95c68353ed95b8b')
    project=load(COMPONENT/'project.py','elu_pilot_project')
    built,_=common.admit_build(REPOSITORY,a.build)
    source=read(a.build/'runtime.hepta',a.expected_source_sha256)
    read(a.build/'heptatorch',a.expected_native_sha256)
    need(built['source_sha256']==a.expected_source_sha256 and built['native_sha256']==a.expected_native_sha256,'actual admitted image')
    proof=project.verify(read(a.parent_source,project.FIXED858),source)
    need(proof['complete_source_inverse_chain_verified'],'full fixed858-to972-toELU inverse')
    dump(a.output/'source-admission.json',proof)
    cr=read(a.reference/'cases.json',CASES);rr=read(a.reference/'observations.jsonl',OBSERVATIONS)
    reference_report=json.loads(read(a.reference/'report.json',REFERENCE_REPORT))
    need(reference_report['status']=='PASS_FIXED_TORCH_ELU_OBSERVATION_CAPTURE'
         and reference_report['cases']==1536 and reference_report['installed_reference_custody']
         and reference_report['original_eleven_checks_unchanged'] and reference_report['backend']=='AVX2'
         and reference_report['threads']==1,'actual completed pinned reference capture')
    cases=json.loads(cr);references=[json.loads(line) for line in rr.splitlines()]
    need(len(cases)==len(references)==1536 and rr.endswith(b'\n'),'all declared and observed reference rows')
    watched=project.verify_inputs(REPOSITORY)
    watched.update({Path(__file__).resolve():read(Path(__file__).resolve()),a.reference/'cases.json':cr,
                    a.reference/'observations.jsonl':rr,a.reference/'report.json':read(a.reference/'report.json')})
    snap=a.output/'source-inputs';snap.mkdir()
    manifest=[]
    for path,raw in sorted(watched.items(),key=lambda x:str(x[0])):
        s=snap/(sha(raw)+'.bin')
        if s.exists():need(s.read_bytes()==raw,'same digest exact bytes')
        else:s.write_bytes(raw)
        manifest.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),snapshot=str(s.relative_to(a.output))))
    dump(a.output/'source-input-manifest.json',manifest)
    native=wire.Session(a.build/'heptatorch',directory=a.output/'native')
    completed=[];forward=refused=backward=0;start=time.monotonic();active=None
    try:
        count.initialize(prod,wire,native,Memory,life)
        for case,reference in zip(cases,references,strict=True):
            need(case['index']==reference['index']==len(completed),'original1536 fixture order')
            active={'case':case,'reference':reference,'native':{}}
            dump(a.output/'current-case.json',active)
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
                    seed_root=prod.create(wire,native,0,(1,),struct.pack('<I',0xffc000ef),0)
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
            if len(completed)%64==0:
                dump(a.output/'partial-cases.json',completed)
                print(json.dumps(dict(completed=len(completed),declared=1536,seconds=time.monotonic()-start)),flush=True)
        need(forward==backward==1440 and refused==96,'all original declared reference successes and refusals')
        need(native.run([(53,)])[0]['value']==1,'final native public owner audit')
        native.finish()
        need(native.exit_code==0 and native.input is native.output is native.stderr is None,'native exit and both physical EOFs')
        need(all(read(p)==raw for p,raw in watched.items()),'all native and captured reference inputs unchanged')
        dump(a.output/'cases.json',completed)
        result=dict(schema='heptatorch.parameterized-elu-development-pilot.v1',status='PASS_CAPTURED1536_ON_ONE_DEVELOPMENT_NATIVE',
          cases=1536,forwards=forward,backwards=backward,alpha_refusals=refused,source_sha256=a.expected_source_sha256,
          native_sha256=a.expected_native_sha256,build_sha256=sha(read(a.build/'build.json')),
          reference_cases_sha256=CASES,reference_observations_sha256=OBSERVATIONS,reference_report_sha256=REFERENCE_REPORT,
          actual_native_pid=native.pid,native_frames=native.frames,native_exit_code=0,stdout_EOF=True,stderr_EOF=True,
          native_executed=True,Torch_executed_by_this_pilot=False,previous_captured_strict_reference_used=True,
          source_inputs=len(watched),all_inputs_unchanged=True,one_cold_build_only=True,
          physical_owner_snapshots_saved=False,complete_physical_owner_replay_claimed=False,
          full_integration_qualification_claimed=False,seconds=time.monotonic()-start)
        dump(a.output/'report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
    except BaseException:
        dump(a.output/'partial-cases.json',completed)
        dump(a.output/'failure.json',dict(status='FAIL',completed=len(completed),case=active,traceback=traceback.format_exc(),native_qualified=False))
        raise
    finally:
        if native.poll() is None:native.finish()

if __name__=='__main__':main()
