#!/usr/bin/env python3
"""Observe the frozen public MSE forward/backward matrix through public responses only."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
SOURCE={'bytes': 11877133, 'sha256': '24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3'}
NATIVE={'bytes': 13447168, 'sha256': '57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5'}
OPTIONS=('lr','beta1','beta2','eps','weight_decay','amsgrad','maximize')
STATES=('step','exp_avg','exp_avg_sq','max_exp_avg_sq')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary complete public input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable complete public input')
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')
def wire():
    spec=importlib.util.spec_from_file_location('rmsprop_normal_public_wire',HERE/'public_wire.py')
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def options_words(options):
    values=[options['lr'],*options['betas'],options['eps'],options['weight_decay']]
    return [struct.unpack('<I',struct.pack('<f',x))[0] for x in values]+[int(options['amsgrad']),int(options['maximize']),0]

def observe(binary,out,spec):
    W=wire();n=W.Session(binary,out);owned=[];held={};previous={}
    row=dict(name=spec['name'],spec=spec,status='FAIL',inputs={},cycles=[],held_gradients={},snapshot_count=0,error=None)
    def keep(token):
        need(type(token) is int and token>0,'real public Tensor handle')
        if token not in owned:owned.append(token)
        return token
    def drop(token):
        need(token in owned,'one public release per retained handle')
        r=n.one((41,token));need(not r['payload'],'normal Tensor release response');owned.remove(token)
    def make(description):return keep(n.create(description))
    def snap(token):return None if not token else n.tensor(token)
    def grad(token):
        r=n.one((91,token));need(not r['payload'],'whole public optional gradient')
        return keep(r['value']) if r['value'] else 0
    try:
        audit=n.one((53,));need(audit['value']==1 and not audit['payload'],'ordinary audit before MSE')
        x=make(spec['input']);target=make(spec['target']);tensors=dict(input=x,target=target)
        row['inputs']={name:snap(t) for name,t in tensors.items()}
        response=n.one((60121,1,1,x,target,spec['reduction'],0,0))
        need(not response['payload'],'whole public MSE response');loss=keep(response['value'])
        row['loss']=snap(loss);row['gradients_before']={name:snap(grad(t)) for name,t in tensors.items()}
        need(all(v is None for v in row['gradients_before'].values()),'new literal gradients absent')
        seed=make(spec['seed']) if spec['seed'] else None;row['seed']=snap(seed)
        for cycle in spec['cycles']:
            r=n.one((57,loss,seed,int(cycle['retain_graph'])))
            need(r['value']==1 and not r['payload'],'whole ordinary backward response')
            gradients={}
            for name,t in tensors.items():
                g=grad(t);same=None if name not in previous or not g else g==previous[name]
                gradients[name]=dict(snapshot=snap(g),same_as_previous=same)
                if g:
                    if name not in held:held[name]=g
                    previous[name]=g
                need(bool(g)==spec[name]['requires'],'exact required leaf gradient roles')
            row['cycles'].append(dict(index=cycle['index'],gradients=gradients))
        drop(loss)
        if seed:drop(seed)
        row['inputs_after']={name:snap(t) for name,t in tensors.items()}
        row['held_gradients']={name:snap(t) for name,t in held.items()}
        need(n.snapshots==spec['expected_snapshot_count'] and len(row['cycles'])==spec['expected_cycles'],'complete frozen MSE snapshot population')
        for token in list(reversed(owned)):drop(token)
        audit=n.one((53,));need(audit['value']==1 and not audit['payload'],'ordinary audit after complete releases')
        row.update(status='PASS_PUBLIC_NATIVE_OBSERVATION',normal_public_releases_complete=True)
    except BaseException:row['error']=traceback.format_exc()
    finally:
        for token in list(reversed(owned)):
            try:drop(token)
            except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
        try:row['transport']=n.finish()
        except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
        if row.get('cleanup_errors'):row['status']='FAIL'
        row.update(snapshots=n.snapshots,snapshot_count=n.snapshots,frames=len(n.rows),only_public_protocol_used=True,process_memory_accessed=False)
        save(Path(out)/'report.json',row)
    return row

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--build-output',type=Path,required=True);p.add_argument('--cases',type=Path,required=True)
    p.add_argument('--cases-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked native observer')
    a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);actual=pin(raw)
        if want is not None:need(actual==want,'complete exact native admission '+str(path))
        inputs[str(Path(path).resolve())]=actual;return raw
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3692_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3692 and pair['units']==32 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    need(pin(pair_raw)=={'bytes': 119595, 'sha256': '911768b2174f03498a0f67b51f268e89ff859d91f806ba263ac8ca70f6ccb4e1'},'exact admitted paired report')
    proof=json.loads(admit(a.build_output/'build/source/source-admission.json',{'bytes': 691935, 'sha256': '4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870'}))
    helper_raw=admit(HERE/'common_source_admission.py',{"bytes":17601,"sha256":"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852"})
    helper_spec=importlib.util.spec_from_file_location('actual_common3692_mse_source',HERE/'common_source_admission.py')
    helper=importlib.util.module_from_spec(helper_spec);helper_spec.loader.exec_module(helper)
    need(helper.SOURCE==SOURCE and helper.PROOF=={"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"},'complete actual common3692 source helper')
    helper.validate(proof)
    rankproof=proof['complete_MSE_v5_source_proof']
    need(rankproof['schema']=='heptatorch.mse-native-node3619.source.v5' and
         rankproof['status']=='PASS_COMPLETE_MSE_DIRECT_RANK_SOURCE_ONLY' and
         rankproof['source']=={"bytes":11677464,"sha256":"5b59a4533856cb19be23f712406b87d8c45028aec45e3ae0cf0962bd15ca36ae"} and
         rankproof['previous_source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and
         rankproof['v4_source_proof_identity']=={"bytes":82538,"sha256":"b79ba11480e0fd3f44acd122fd07f093e027632325e5a33bccb3b549120427aa"} and
         rankproof['functions']==3619 and
         rankproof['changed_functions']==['gradient_direct'] and
         rankproof['added_functions']==[] and
         rankproof['unchanged_previous_functions']==3618 and
         rankproof['complete_original_v4_composer_executed'] and
         rankproof['whole_previous_v4_source_inverse'] and
         rankproof['whole_gradient_direct_body_inverse'] and
         len(rankproof['all_five_whole_source_inverses'])==5 and
         all(x['complete_byte_inverse'] for x in rankproof['all_five_whole_source_inverses']) and
         [x['name'] for x in rankproof['all_five_whole_source_inverses']]==['previous_v4','contribution_hooks3619','core3617','original3608','l1_3602'] and
         [x['functions'] for x in rankproof['all_five_whole_source_inverses']]==[3619,3619,3617,3608,3602] and
         rankproof['all_original_source_controls_reexecuted'] and
         rankproof['original_source_control_count']==18 and
         [(x['name'],x['count'],x['all_rejected']) for x in rankproof['original_source_control_groups']]==[('v4',3,True),('original3608',3,True),('core3617',3,True),('capacity',4,True),('contribution_hooks3619',5,True)] and
         rankproof['all_inputs_unchanged'] and
         rankproof['highest_SSA_slot']<=2047 and
         rankproof['original_SSA_ceiling']==2047 and
         rankproof['original_max_block_arguments']==16 and
         len(rankproof['negative_controls'])==4 and
         all(x['status']=='REJECTED' for x in rankproof['negative_controls']) and
         [x['name'] for x in rankproof['negative_controls']]==['removed_parent_rank_predicate','rank_branch_bypassed','parent_rank_read_wrong_ABI','duplicate_gradient_direct'] and
         rankproof['rank_guard']['function']=='gradient_direct' and
         rankproof['rank_guard']['previous_body']=={'bytes':2792,'sha256':'45ee76cbaa6a9a7f08d5cdc07f7b5ec9efee205010f1d183624897aa5420fe12'} and
         rankproof['rank_guard']['derived_body']=={'bytes':2920,'sha256':'f2c94049d2191f7b0c1aef947ca0df77cc6473d328ee09420fd1197ca65771cf'} and
         rankproof['rank_guard']['parent_rank_read']=='getw(count_s,mh28)' and
         rankproof['rank_guard']['comparison']=='parent_rank == count_rank' and
         rankproof['rank_guard']['conjunction']=='numel_equal AND rank_equal' and
         rankproof['rank_guard']['branch_predicate']=='mh42' and
         rankproof['rank_guard']['added_instructions']==3 and
         rankproof['rank_guard']['old_nonoverlap_and_ND_fallback_unchanged'] and
         rankproof['dense_envelope']['functions']==3619 and
         rankproof['public_opcode']==60121 and
         rankproof['graph_tags']==[63280,63281,63282] and
         rankproof['explicit_edge_slots']==[0,1] and
         rankproof['same_parent_edges_preserved'] and
         rankproof['actual_reduced_scalar_data_capacity'] and
         rankproof['original_public_wire_and_numeric_rules_unchanged'] and
         not rankproof['numerical_qualification_transferred'] and
         not rankproof['native_compilation_executed'] and
         not rankproof['fixed_torch_reference_executed'] and
         not rankproof['numerical_tests_executed'],
         'complete leading-rank source proof and original limits')
    proof=rankproof['complete_v4_source_proof']
    need(proof['status']=='PASS_COMPLETE_MSE_DEDICATED_GRAPH_SOURCE_ONLY' and proof['source']=={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"} and proof['functions']==3619 and
         proof['whole_source_chain_byte_inverses'] and proof['all_inputs_unchanged'] and proof['actual_reduced_scalar_data_capacity'] and
         proof['explicit_edge_slots']==[0,1] and proof['same_parent_edges_preserved'] and
         proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and proof['highest_SSA_slot']<=2047 and
         proof['public_opcode']==60121 and proof['reductions']==dict(none=0,mean=1,sum=2) and proof['graph_tags']==[63280,63281,63282] and
         proof['original_public_wire_and_numeric_rules_unchanged'] and len(proof['negative_controls'])==3 and
         all(c['status']=='REJECTED' for c in proof['negative_controls']) and not proof['numerical_qualification_transferred'],
         'complete dedicated MSE source proof and original source limits')
    chain=proof['source_chain'];previous=chain['original3608']
    need(previous['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY' and previous['source']=={'bytes':11638206,'sha256':'99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b'} and previous['functions']==3608 and
         previous['whole_parent_byte_inverse'] and previous['all_inputs_unchanged'] and
         previous['unchanged_parent_functions']==3601 and previous['all_prior_math_autograd_saved_and_lifetime_bodies_unchanged'] and
         previous['added_functions']==['mse3602_binary','mse3602_command','mse3602_emit','mse3602_previous_command','mse3602_scalar_binary','mse3602_tensor'] and
         len(previous['complete_helper_inverses'])==5 and
         all(v['complete_original_inverse'] for v in previous['complete_helper_inverses'].values()) and
         previous['whole_previous_command_inverse'] and previous['original_SSA_ceiling']==2047 and previous['original_max_block_arguments']==16 and
         previous['public_opcode']==60121 and previous['reductions']==dict(none=0,mean=1,sum=2) and
         len(previous['negative_controls'])==3 and all(c['status']=='REJECTED' for c in previous['negative_controls']) and
         not previous['numerical_qualification_transferred'],'complete full MSE source proof and original parent arithmetic preservation')
    core=chain['core3617'];hooks=chain['contribution_hooks3619'];edge=chain['explicit_two_edges'];capacity=core['capacity_source_proof']
    need(core['status']=='PASS_COMPLETE_MSE_GRAPH_CORE_SOURCE_ONLY' and core['functions']==3617 and core['whole_parent_byte_inverse'] and
         core['whole_producer_inverse'] and core['all_inputs_unchanged'] and len(core['negative_controls'])==3 and
         all(c['status']=='REJECTED' for c in core['negative_controls']), 'complete graph-core source proof')
    need(capacity['status']=='PASS_COMPLETE_SOURCE_ONLY' and capacity['functions']==3610 and capacity['all_inputs_unchanged'] and
         len(capacity['negative_controls'])==4 and all(c['status']=='REJECTED' for c in capacity['negative_controls']) and
         capacity['whole_constructor_inverse']['complete_forward_and_inverse'], 'complete scalar-capacity source proof')
    need(hooks['status']=='PASS_COMPLETE_SOURCE_ONLY' and hooks['functions']==3619 and hooks['whole_parent_byte_inverse'] and
         hooks['all_inputs_unchanged'] and len(hooks['negative_controls'])==5 and all(c['status']=='REJECTED' for c in hooks['negative_controls']) and
         all(v['whole_original_inverse'] for v in hooks['whole_original_hook_inverses'].values()), 'complete contribution hooks source proof')
    need(edge['functions']==3619 and edge['whole_parent_inverse'] and edge['whole_body_forward_inverse'] and edge['other_functions_unchanged']==3618 and
         edge['per_function_check'] and edge['strict_parser'], 'complete explicit two-edge source proof')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3692 and build['units_planned']==32 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==103 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 103 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    cases_raw=admit(a.cases);need(pin(cases_raw)['sha256']==a.cases_sha256,'whole frozen public plan')
    plan=json.loads(cases_raw);need(plan['expected_case_count']==192 and len(plan['cases'])==192 and plan['expected_cycle_count']==288 and plan['expected_snapshot_count']==1680,'all frozen public MSE cases')
    admit(HERE/'public_wire.py');admit(Path(__file__))
    rows=[];binary=a.build_output/'build/native-first/heptatorch'
    for index,spec in enumerate(plan['cases']):
        row=observe(binary,a.output/f'{index:02d}',spec);rows.append(row)
        print(json.dumps(dict(index=index,name=spec['name'],status=row['status'],snapshots=row['snapshots'],frames=row['frames'])),flush=True)
    for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    report=dict(schema='heptatorch.mse-loss3692.public192.native-observation.v1',
        status='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_NATIVE',cases=192,cycles=288,
        snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failures,
        inputs=inputs,cases_file=pin(cases_raw),source=SOURCE,native=NATIVE,paired_build_report=pin(pair_raw),resource_build_report=pin(resource_raw),
        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,
        HIA_native_executed=True,Torch_executed=False,independent_reference_join=False,original_fourteen_field_Owner_qualification_granted=False,
        independent_public_qualification=True,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
    return int(bool(failures))

if __name__=='__main__':raise SystemExit(main())
