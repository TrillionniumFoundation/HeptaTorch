#!/usr/bin/env python3
"""Observe legal two-broadcast-axis view gradients on frozen 2831."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
BUILD=Path('/workspace/scratch/c10d27f434b9/rank-strided-sum2831-v1/cold-a-v1')
NATIVE='adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15'
SOURCE='b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963'
READER=Path('/workspace/scratch/c10d27f434b9/native-frontier-2831-inherited-v1/boundary40-v1/reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py')

def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def file_pin(path):
    p=Path(path)
    with p.open('rb') as stream:
        return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(stream,'sha256').hexdigest())
def save(path,value):
    Path(path).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def load(path,name):
    before=file_pin(path)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(before==file_pin(path),'whole imported observer source unchanged')
    return module
def sources():
    paths=[Path(__file__),HERE/'original-capacity-observer.py',*sorted((HERE/'support').glob('*.py'))]
    return {str(p):file_pin(p) for p in paths}
def census(root):
    return {str(p.relative_to(root)):dict(**file_pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(root.rglob('*')) if p.is_file()}

def cases():
    result=[]
    for dtype in [5,6]:
        one=0x3c00 if dtype==5 else 0x3f80
        for rank in [18,64]:
            active=list(range(18)) if rank==18 else list(range(0,54,3))
            shape=[2 if axis in active else 1 for axis in range(rank)]
            strides=[0 if axis in active else 7 for axis in range(rank)]
            step=1;seed_strides=[0]*rank
            for axis in range(rank-1,-1,-1):
                seed_strides[axis]=step;step*=shape[axis]
            need(step==262144 and len(active)==18,'exact maximum eighteen expanded axes')
            result.append(dict(id=f'd{dtype}-rank{rank}-eighteen-zero-axes-262144',dtype=dtype,
                shape=[1]*rank,base_strides=[1]*rank,
                view_shape=shape,view_strides=strides,offset=0,
                seed_shape=shape,seed_strides=seed_strides,seed_words=[one]*step))
    need(len(result)==4,'all two dtypes and rank18/64 maximum-stage cases')
    return result

def reverse_axis_stages(seed,case):
    current=seed;first=None;count=0
    for axis in range(len(case['view_shape'])-1,-1,-1):
        if case['view_shape'][axis]==1:
            current=current.squeeze(axis)
        elif case['view_strides'][axis]==0:
            current=current.sum(axis,False);count+=1
            if first is None:first=current
    need(count==18 and current.numel()==1,'complete original reverse-axis eighteen typed sums')
    return first,current


def reference(output):
    import torch
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    identity=load(HERE/'support/reference_identity.py','double_zero_reference_identity')
    wheel=dict(members={k:dict(bytes=v[0],sha256=v[1]) for k,v in identity.MEMBERS.items()})
    before=identity.loaded_members(torch,wheel);producer=sources();rows=[]
    def raw(t):
        return bytes(t.detach().contiguous().reshape(-1).view(torch.uint8).tolist()).hex()
    def value(t):
        return dict(hex=raw(t),version=int(t._version))
    for case in cases():
        dtype=torch.float16 if case['dtype']==5 else torch.bfloat16
        leaf=torch.ones(case['shape'],dtype=dtype).requires_grad_()
        view=torch.as_strided(leaf,case['view_shape'],case['view_strides'],case['offset'])
        clone=view.clone();clone.retain_grad()
        seed=torch.tensor(case['seed_words'],dtype=torch.uint16).view(dtype).reshape(case['seed_shape'])
        need(list(seed.stride())==case['seed_strides'],'actual complete contiguous seed geometry')
        clone.backward(seed,retain_graph=True)
        first,second=reverse_axis_stages(seed,case)
        rows.append(dict(case=case,leaf=value(leaf),view=value(view),clone=value(clone),seed=value(seed),
                         leaf_gradient=value(leaf.grad),clone_gradient=value(clone.grad),
                         reverse_dimension_first_sum=value(first),reverse_dimension_second_sum=value(second),
                         flattened_sum=value(seed.sum()),actual_Torch_as_strided_and_backward_succeeded=True))
    after=identity.loaded_members(torch,wheel)
    need(before==after and producer==sources(),'all actual reference and producer bytes unchanged')
    report=dict(status='PASS_FRESH_FIXED_TORCH_LEGAL_MULTIPLE_ZERO_MAXIMUM_STAGE4_REFERENCE',cases=4,backward_calls=4,
                rows=rows,sources=producer,source=pin(Path(__file__).read_bytes()),
                loaded_members_before=before,loaded_members_after=after,
                torch_version=str(torch.__version__),torch_git=torch.version.git_version,
                cpu_capability=torch.backends.cpu.get_cpu_capability(),threads=torch.get_num_threads(),
                interop_threads=torch.get_num_interop_threads(),actual_Torch_executed=True,
                native_executed=False,complete_fixed_private_environment_verified=False,
                full_pytorch_rewrite_complete=False)
    save(output/'report.json',report)
    print(json.dumps({k:report[k] for k in ['status','cases','backward_calls']}),flush=True)

def bind_build():
    before=census(BUILD);top=json.loads((BUILD/'build.json').read_bytes())
    need(top['status']=='PASS_COMPLETE_NATIVE_BUILD_ONLY' and top['functions']==2831
         and top['units']==54 and top['native_processes']==55,'whole actual fixed cold receipt')
    need(file_pin(BUILD/'native/heptatorch')['sha256']==NATIVE
         and file_pin(BUILD/'aggregate.hepta')['sha256']==SOURCE,'whole actual 2831 source/executable')
    original=json.loads((BUILD/'inputs-before.json').read_bytes())
    need(len(original)==14 and original==json.loads((BUILD/'inputs-after.json').read_bytes())
         and {p:file_pin(p) for p in original}==original,'all fourteen complete original build inputs')
    need(len(top['processes'])==3,'all three outer build processes')
    for index,stage in enumerate(['compose','partition','cold-native']):
        root=BUILD/'processes'/stage;request=json.loads((root/'request.json').read_bytes())
        terminal=json.loads((root/'terminal.json').read_bytes())
        need(terminal==top['processes'][index] and request['argv']==terminal['argv'],
             'entire original request and terminal')
        need(terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF']
             and not terminal['timed_out'] and terminal['stderr']['bytes']==0,
             'whole successful original terminal')
        need(file_pin(root/'stdout')==terminal['stdout'] and file_pin(root/'stderr')==terminal['stderr'],
             'every original outer stdout/stderr byte')
    reader=load(READER,'double_zero_complete_original_artifact_reader')
    reader.PROFILES['double_zero2831']=dict(functions=2831,units=54,prefix='hiatypedseed2831',
        source=SOURCE,native=NATIVE,linker='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')
    binding=reader.bind(BUILD/'native','double_zero2831')
    composer=load(Path(top['composer']['path']),'double_zero_complete_parent_composer')
    need(file_pin(top['composer']['path'])=={k:top['composer'][k] for k in ['bytes','sha256']},
         'whole actual composer bytes')
    combined,admission=composer.compose(Path(top['parent']['path']))
    need(combined==(BUILD/'aggregate.hepta').read_bytes()
         and admission==json.loads((BUILD/'source-admission.json').read_bytes()),
         'every original source-admission field and complete source reconstructed')
    need(all(admission[k] is True for k in ['complete_parent_source_inverse',
        'complete_second_parent_source_inverse','complete_common_ancestor_source_inverse']),
        'both complete parent and common ancestor inverses')
    need(census(BUILD)==before and {p:file_pin(p) for p in original}==original,
         'all original cold artifacts and inputs unchanged during complete bind')
    return dict(binding=binding,source_admission=admission,cold_census=before,
                original_inputs=original,original_outer_processes=top['processes'])

def native(reference_path,output):
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated complete native observer')
    refraw=reference_path.read_bytes();reference=json.loads(refraw)
    need(reference['status']=='PASS_FRESH_FIXED_TORCH_LEGAL_MULTIPLE_ZERO_MAXIMUM_STAGE4_REFERENCE'
         and reference['source']==pin(Path(__file__).read_bytes())
         and [r['case'] for r in reference['rows']]==cases(),'exact fresh source and population reference')
    helper=load(HERE/'original-capacity-observer.py','double_zero_original_complete_tensor_owner_observer')
    need(file_pin(HERE/'original-capacity-observer.py')['sha256']
         =='3e12f869be94cec0649ec31459bcc577d0bfe33637586b32a6780f50518b6308',
         'whole frozen original tensor and eight-table lifetime observer')
    wire=load(HERE/'support/protocol.py','double_zero_original_wire')
    decoder=load(HERE/'support/owner_memory.py','double_zero_original_owner_decoder')
    before=bind_build();save(output/'binding-before.json',before)
    producer=sources();owner_dir=output/'owners';owner_dir.mkdir();snapshots=[];results=[];failures=[]
    for index,expected in enumerate(reference['rows']):
        case=expected['case'];directory=output/f'case-{index:04d}';directory.mkdir()
        session=wire.Session(BUILD/'native/heptatorch',directory=directory/'transport')
        events=[];leaf=view=clone=seed=0;held=[]
        def owner(label):
            raw=session.owner();identity=pin(raw['bytes']);key=identity['sha256']
            target=owner_dir/(key+'.bin.gz')
            if not target.exists():
                with gzip.open(target,'wb') as stream:stream.write(raw['bytes'])
            else:
                with gzip.open(target,'rb') as stream:need(stream.read()==raw['bytes'],'entire repeated Owner bytes')
            record=dict(case=index,label=label,**{k:v for k,v in raw.items() if k!='bytes'},**identity)
            snapshots.append(record);events.append(dict(owner=record))
            if not raw['bytes']:
                need(raw['pointer']==0 and session.frames==0,'only the pristine native Owner is absent')
                return None,raw
            return decoder.Memory(raw['bytes']),raw
        def exchange(command,label,required=True,readonly=False):
            bm,br=owner(label+':before')
            status,records=wire.parse(session.exchange(wire.packet([command])))
            am,ar=owner(label+':after')
            if status:
                need(not records and br==ar,'every error frame preserves the entire exact Owner object')
            else:
                need(len(records)==1 and records[0]['opcode']==command[0],'entire original response framing')
                if readonly:need(all(br[k]==ar[k] for k in ['bytes','length','live']),
                                 'complete original readonly Owner assertion')
            events.append(dict(label=label,opcode=command[0],status=status,
                records=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex()) for r in records]))
            if required:need(status==0,('legal positive-prefix frame rejected',label,status))
            return status,records,am
        def call(command,label,readonly=False):
            status,records,memory=exchange(command,label,readonly=readonly)
            return records[0]
        def geometry(shape,strides,count):
            values=[case['dtype'],len(shape),0,count,*shape,*strides]
            return struct.pack('<'+'Q'*len(values),*values)
        def create(shape,strides,data,label):
            raw=bytes.fromhex(data);geo=geometry(shape,strides,len(raw)//2)
            r=call((147,1,1,wire.Payload(geo),len(geo),wire.Payload(raw),len(raw),0),label)
            need(r['value']>0 and not r['payload'],'original typed factory succeeds')
            return r['value']
        def value(token,label):
            memory,_=owner(label);return helper.tensor(memory,token)
        try:
            leaf=create(case['shape'],case['base_strides'],expected['leaf']['hex'],'create-leaf')
            seed=create(case['seed_shape'],case['seed_strides'],expected['seed']['hex'],'create-seed')
            need(value(leaf,'leaf-value')['hex']==expected['leaf']['hex']
                 and value(seed,'seed-value')['hex']==expected['seed']['hex'],'all source tensor bytes')
            need(call((202,1,1,leaf),'enable-grad')['value']==leaf,'original factory handle is enabled')
            geo=geometry(case['view_shape'],case['view_strides'],math.prod(case['shape']))
            view=call((211,1,1,leaf,wire.Payload(geo),len(geo),0,0),'create-direct-view')['value']
            observed_view=value(view,'view-value')
            need(observed_view['hex']==expected['view']['hex']
                 and observed_view['shape']==case['view_shape']
                 and observed_view['strides']==case['view_strides'],'entire legal actual two-zero view')
            clone=call((60020,1,1,view,0,0,0,0),'clone-view')['value']
            need(value(clone,'clone-value')['hex']==expected['clone']['hex'],'complete clone forward values')
            call((60025,1,8,clone,0,0,0,0),'retain-clone')
            need(call((60025,1,9,clone,0,0,0,0),'retained-query',True)['value']==1,'original retained flag')
            status,records,memory=exchange((60025,1,2,clone,seed,1,0,0),'first-backward',required=False)
            result=dict(case=case,positive_creation_and_clone_prefix_succeeded=True,
                        backward_status=status,reference=expected,actual_native_executed=True)
            if status:
                result.update(status='OBSERVED_NATIVE_BACKWARD_REJECTION_OF_TORCH_VALID_TWO_ZERO_VIEW',
                              complete_error_Owner_rollback_verified=True)
            else:
                need(records[0]['value']==1,'original backward successful result')
                actual=[]
                for family,target,label in [(60020,leaf,'leaf'),(60025,clone,'clone')]:
                    token=call((family,1,3,target,0,0,0,0),'get-'+label+'-gradient')['value'];held.append(token)
                    actual.append(value(token,label+'-gradient-value'))
                match=all({k:x[k] for k in ['hex','version']}==expected[label]
                          for x,label in zip(actual,['leaf_gradient','clone_gradient']))
                result.update(status='OBSERVED_MATCHING_NATIVE_TWO_ZERO_GRADIENT' if match
                              else 'OBSERVED_NATIVE_TWO_ZERO_GRADIENT_MISMATCH',actual_gradients=actual,
                              all_gradient_bits_and_versions_match=match)
            results.append(result)
        except BaseException as error:
            failures.append(dict(case=case,error=str(error),traceback=traceback.format_exc()))
        finally:
            try:
                for token in reversed(held):call((147,1,5,token,0,0,0,0),'release-held')
                if clone:call((60025,1,7,clone,0,0,0,0),'release-clone')
                if view:call((211,1,4,view,0,0,0,0),'release-view')
                if leaf:call((211,1,4,leaf,0,0,0,0),'release-leaf')
                if seed:call((147,1,5,seed,0,0,0,0),'release-seed')
                memory,_=owner('all-objects-released')
                release=helper.released(memory,decoder)
                save(directory/'release.json',release)
            except BaseException as error:
                failures.append(dict(case=case,release_error=str(error),traceback=traceback.format_exc()))
            save(directory/'events.json',events)
            session.finish()
            save(directory/'observation.json',dict(results=[r for r in results if r['case']==case],
                                                   failures=[r for r in failures if r['case']==case]))
    after=bind_build();save(output/'binding-after.json',after)
    need(before==after and producer==sources() and reference_path.read_bytes()==refraw,
         'complete native artifacts, both source parents, Owner observers and reference unchanged')
    save(output/'owner-snapshots.json',snapshots)
    report=dict(status='COMPLETE_ACTUAL_MULTIPLE_ZERO_MAXIMUM_STAGE4_DIAGNOSTIC' if not failures else 'FAIL_DOUBLE_ZERO_OBSERVER',
        cases=len(results),planned_cases=4,rows=results,observer_failures=failures,
        native=dict(sha256=NATIVE),source=dict(sha256=SOURCE),
        original_tensor_and_all_eight_owner_table_assertions_unchanged=True,
        complete_original_artifact_reader_and_dual_parent_inverse_before_after=True,
        owner_snapshots=len(snapshots),owner_logical_bytes=sum(x['bytes'] for x in snapshots),
        sources=producer,reference=pin(refraw),actual_native_executed=True,actual_Torch_executed=False,
        HIA_population_qualified=False,full_pytorch_rewrite_complete=False)
    save(output/'report.json',report)
    print(json.dumps(dict(status=report['status'],cases=report['cases'],
                         observations=[(r['case']['id'],r['status'],r['backward_status']) for r in results],
                         observer_failures=failures)),flush=True)
    need(not failures and len(results)==12,'all legal diagnostic prefixes and full cleanup complete')

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--mode',choices=['reference','native'],required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--reference',type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    if a.mode=='reference':reference(a.output)
    else:native(a.reference,a.output)

if __name__=='__main__':main()
