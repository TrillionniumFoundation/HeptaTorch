#!/usr/bin/env python3
"""Observe the separate same-parent MSE supplement through public responses only."""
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
CANDIDATE_READY=False  # A full new production admission must be frozen before execution.
SOURCE={'bytes':11638206,'sha256':'99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b'}
NATIVE={'bytes':13152256,'sha256':'ed72b41935e06babeafbc6594120d3b6cf77396711bb5754bd3b78a246441a22'}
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
        need(spec['same_parent'] is True and spec['input']==spec['target'],'declared one shared public Tensor')
        x=make(spec['input']);target=x;tensors=dict(input=x,target=target)
        row['same_parent']=x==target;row['input_handles']=dict(input=x,target=target)
        need(row['same_parent'],'actual identical public handle in both arguments')
        row['inputs']={name:snap(t) for name,t in tensors.items()}
        response=n.one((60121,1,1,x,target,spec['reduction'],0,0))
        need(not response['payload'],'whole public MSE response');loss=keep(response['value'])
        row['loss']=snap(loss);row['gradients_before']={name:snap(grad(t)) for name,t in tensors.items()}
        need(all(v is None for v in row['gradients_before'].values()),'new literal gradients absent')
        seed=make(spec['seed']) if spec['seed'] else None;row['seed']=snap(seed)
        for cycle in spec['cycles']:
            r=n.one((57,loss,seed,int(cycle['retain_graph'])))
            need(r['value']==1 and not r['payload'],'whole ordinary backward response')
            gradients={};gradient_handles={}
            for name,t in tensors.items():
                g=grad(t);gradient_handles[name]=g;same=None if name not in previous or not g else g==previous[name]
                gradients[name]=dict(snapshot=snap(g),same_as_previous=same)
                if g:
                    if name not in held:held[name]=g
                    previous[name]=g
                need(bool(g)==spec[name]['requires'],'exact required leaf gradient roles')
            shared_gradient=gradient_handles['input']==gradient_handles['target'] and gradient_handles['input']>0
            need(shared_gradient,'one actual public gradient for shared input')
            row['cycles'].append(dict(index=cycle['index'],gradients=gradients,same_gradient=shared_gradient))
        drop(loss)
        if seed:drop(seed)
        row['inputs_after']={name:snap(t) for name,t in tensors.items()}
        row['held_gradients']={name:snap(t) for name,t in held.items()}
        row['held_same_gradient']=held['input']==held['target'];need(row['held_same_gradient'],'same retained public gradient handle')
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
    need(CANDIDATE_READY,'new MSE image and full production admission are pending; historical pins are not executable qualification')
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked native observer')
    a.output.mkdir(parents=True,exist_ok=False);inputs={}
    def admit(path,want=None):
        raw=read(path);actual=pin(raw)
        if want is not None:need(actual==want,'complete exact native admission '+str(path))
        inputs[str(Path(path).resolve())]=actual;return raw
    resource_raw=admit(a.build_output/'report.json');resource=json.loads(resource_raw)
    pair_raw=admit(a.build_output/'build/report.json',resource['paired_report']);pair=json.loads(pair_raw)
    need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and
         resource['native']==NATIVE and resource['whole_3608_runtime_built'] and resource['all_original_resource_limits_preserved'] and
         resource['all_inputs_unchanged'],'exact complete production resource build')
    need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['functions']==3608 and pair['units']==31 and
         pair['source']==SOURCE and pair['native']==NATIVE and pair['complete_products_identical'] and pair['inputs_unchanged'] and
         pair['native_limits_unchanged'],'whole paired production evidence')
    need(pin(pair_raw)==dict(bytes=36583,sha256='da1cc29a48df46fb988eac54b4219be9d624eb491e0a0d763ebc3e6f4376f6b2'),'exact admitted paired report')
    proof=json.loads(admit(a.build_output/'build/source/source-admission.json',dict(bytes=6225,sha256='9efbe626ee226a5210a685cd135345e9e3033289beb57686e390b88c545d7b23')))
    need(proof['status']=='PASS_COMPLETE_MSE_SOURCE_ONLY' and proof['source']==SOURCE and proof['functions']==3608 and
         proof['whole_parent_byte_inverse'] and proof['all_inputs_unchanged'] and
         proof['unchanged_parent_functions']==3601 and proof['all_prior_math_autograd_saved_and_lifetime_bodies_unchanged'] and
         proof['added_functions']==['mse3602_binary','mse3602_command','mse3602_emit','mse3602_previous_command','mse3602_scalar_binary','mse3602_tensor'] and
         len(proof['complete_helper_inverses'])==5 and
         all(v['complete_original_inverse'] for v in proof['complete_helper_inverses'].values()) and
         proof['whole_previous_command_inverse'] and proof['original_SSA_ceiling']==2047 and proof['original_max_block_arguments']==16 and
         proof['public_opcode']==60121 and proof['reductions']==dict(none=0,mean=1,sum=2) and
         len(proof['negative_controls'])==3 and all(c['status']=='REJECTED' for c in proof['negative_controls']) and
         not proof['numerical_qualification_transferred'],'complete full MSE source proof and original parent arithmetic preservation')
    maps=[]
    for name in ('native-first','native-second'):
        directory=a.build_output/'build'/name
        build_raw=admit(directory/'build.json',pair['builds'][name]['report']);build=json.loads(build_raw)
        admit(directory/'runtime.hepta',SOURCE);admit(directory/'heptatorch',NATIVE)
        need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['source_sha256']==SOURCE['sha256'] and build['native_sha256']==NATIVE['sha256'] and
             build['functions']==3608 and build['units_planned']==31 and not build['objects_reused'] and build['all_inputs_unchanged'],
             'complete independently fresh native build')
        need(build['limits']['image_bytes']==16777216 and build['limits']['objects']==64 and build['limits']['instructions']==8192 and
             build['limits']['functions']==256 and build['limits']['stack_bytes']==8388608,'unchanged native source and image budgets')
        maps.append(json.loads(admit(a.build_output/'build'/(name+'-products.json'))))
    need(maps[0]==maps[1] and len(maps[0])==100 and maps[0]['heptatorch']['sha256']==NATIVE['sha256'],'all 100 paired product identities')
    for phase in pair['processes']:
        terminal=phase['terminal']
        need(terminal['started'] and terminal['exit_code']==0 and terminal['stdout_EOF'] and terminal['stderr_EOF'] and
             terminal['stderr_bytes']==0 and terminal['timeout_seconds']==1200 and not any(terminal.get(k) for k in BAD),
             'all unchanged build phase terminal predicates')
    cases_raw=admit(a.cases);need(pin(cases_raw)['sha256']==a.cases_sha256,'whole frozen public plan')
    plan=json.loads(cases_raw);need(plan['expected_case_count']==63 and len(plan['cases'])==63 and plan['expected_cycle_count']==126 and plan['expected_snapshot_count']==756,'all frozen public MSE cases')
    admit(HERE/'public_wire.py');admit(Path(__file__))
    rows=[];binary=a.build_output/'build/native-first/heptatorch'
    for index,spec in enumerate(plan['cases']):
        row=observe(binary,a.output/f'{index:02d}',spec);rows.append(row)
        print(json.dumps(dict(index=index,name=spec['name'],status=row['status'],snapshots=row['snapshots'],frames=row['frames'])),flush=True)
    for path,want in inputs.items():need(pin(read(path))==want,'all complete production and observer inputs unchanged')
    failures=[r['name'] for r in rows if r['status']!='PASS_PUBLIC_NATIVE_OBSERVATION']
    report=dict(schema='heptatorch.mse-loss3608.same-parent63.native-observation.v1',
        status='PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS' if not failures else 'FAIL_PUBLIC_NATIVE',cases=63,cycles=126,
        snapshots=sum(r['snapshots'] for r in rows),frames=sum(r['frames'] for r in rows),rows=rows,failed_cases=failures,
        inputs=inputs,cases_file=pin(cases_raw),source=SOURCE,native=NATIVE,paired_build_report=pin(pair_raw),resource_build_report=pin(resource_raw),
        only_public_protocol_used=True,process_memory_accessed=False,host_expected_numeric_values_computed=False,
        HIA_native_executed=True,Torch_executed=False,independent_reference_join=False,original_fourteen_field_Owner_qualification_granted=False,
        independent_public_qualification=True,whole_PyTorch_rewrite_complete=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','cycles','snapshots','frames','failed_cases')}),flush=True)
    return int(bool(failures))

if __name__=='__main__':raise SystemExit(main())
