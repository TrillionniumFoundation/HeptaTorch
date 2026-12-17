#!/usr/bin/env python3
"""Independent no-process/no-Torch whole readback of a new fixed Half matmul192 reference."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('pure reference reader cannot create a process')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts']+=1;raise RuntimeError('pure reference reader cannot import Torch')
sys.addaudithook(audit)
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
COMMON=dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471')
def need(v,m):
    if not v:raise AssertionError(m)
raw=(HERE/'common.py').read_bytes()
need(dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==COMMON,'whole original common')
s=importlib.util.spec_from_file_location('half108_pure_common',HERE/'common.py');common=importlib.util.module_from_spec(s);s.loader.exec_module(common)

def tensor(value,recipe,gradient=False):
    if value is None:return
    need(value['dtype']==recipe['dtype'] and value['element_size']==2 and value['shape']==recipe['shape']
         and value['numel']==math.prod(recipe['shape']) and len(value['strides'])==len(recipe['shape'])
         and isinstance(value['version'],int) and value['version']>=0,'complete actual tensor metadata')
    logical=bytes.fromhex(value['logical_hex']);physical=bytes.fromhex(value['storage_hex'])
    need(len(physical)==value['storage_bytes'] and len(logical)==value['numel']*2,
         'all logical and physical bytes read')
    recovered=bytearray()
    for index in range(value['numel']):
        remainder=index;offset=value['storage_offset']
        for shape,stride in reversed(list(zip(value['shape'],value['strides']))):
            offset+=(remainder%shape)*stride;remainder//=shape
        need(0<=offset*2 and offset*2+2<=len(physical),'every logical element inside actual whole Storage')
        recovered.extend(physical[offset*2:offset*2+2])
    need(bytes(recovered)==logical,'whole actual logical bytes match physical storage and geometry')
    need(value['tensor_impl'].isdigit() and value['storage_impl'].isdigit(),'actual captured native identity representation')
    if gradient:need(not value['requires_grad'] and value['is_leaf'] and not value['is_view'],'ordinary captured gradient metadata')

def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-manifest-sha256',required=True)
    p.add_argument('--input',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual pure flags')
    root=a.input.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    sources=common.source_manifest(HERE,a.source_manifest_sha256)
    parent_raw=common.read(root/'report.json');parent=json.loads(parent_raw)
    need(parent['status']=='PASS_COMPLETE_FIXED_HALF_MATMUL192_BEFORE_ACTUAL_AFTER'
         and parent['complete17467_and_official12567'] is True,'complete original actual supervisor outcome')
    original_raw=common.read(root/'reference/report.json',parent['original_eleven']);original=json.loads(original_raw)
    report_raw=common.read(root/'reference/matmul192-report.json',parent['actual_reference']);report=json.loads(report_raw)
    need(report['status']=='PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192' and report['errors']==[]
         and report['original_eleven']==common.bytes_pin(original_raw)
         and original['status']=='PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
         and len(original['oracle_provenance']['checks'])==11 and all(original['oracle_provenance']['checks'].values()),
         'all exact unchanged original provenance checks plus original numerical report')
    receipt=parent['processes']['actual']
    need(common.complete_receipt(receipt,report['actual_argv']) and receipt['pid']==report['actual_pid']==original['actual_process']['pid']
         and report['actual_argv']==original['actual_process']['argv']
         and report['actual_flags']==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),
         'full original real process identity and complete dual-EOF termination')
    with (root/'custody-before.json').open('rb') as before,(root/'custody-after.json').open('rb') as after:
        while True:
            x,y=before.read(common.CHUNK),after.read(common.CHUNK);need(x==y,'full actual before/after custody bytes identical')
            if not x:break
    need(common.simple(common.identity(root/'custody-before.json'))==parent['custody_before']
         and common.simple(common.identity(root/'custody-after.json'))==parent['custody_after'],'whole original custody files')
    custody=json.loads(common.read(root/'custody-before.json',parent['custody_before']))
    need(custody['status']=='PASS_COMPLETE17467_AND_OFFICIAL12567_NEW_CI_PREFIX'
         and custody['files']==len(custody['whole_private_installation'])==17467
         and custody['official_members']==len(custody['whole_official_member_comparisons'])==12567,
         'complete original installation and official member census')
    common.unchanged(report['source_inputs']);common.unchanged(report['original_eleven_inputs']);common.unchanged(parent['source_inputs'])
    plan=json.loads(common.read(HERE/'cases.json'))['cases']
    need(len(report['rows'])==len(plan)==192,'exact all192 population')
    selected=sorted((root/'reference/matmul192').glob('*.json.gz'))
    need({str(p) for p in selected}=={r['path'] for r in report['rows']},'all and only192 complete actual case files')
    snapshots=0
    for index,(binding,recipe) in enumerate(zip(report['rows'],plan)):
        need(binding['index']==index and binding['name']==recipe['name'],'whole ordered population')
        raw=common.read(binding['path'],binding['compressed']);decoded=gzip.decompress(raw)
        need(common.bytes_pin(decoded)==binding['decoded'],'whole gzip through complete EOF')
        row=json.loads(decoded)
        need(row['recipe']==recipe and row['status']=='PASS_NORMAL_ACTUAL_TORCH_HALF_MATMUL'
             and binding['status']==row['status'],'same actual normal matmul recipe and outcome')
        roles=['shared','output'] if recipe['shared'] else ['a','b','output']
        shapes=[recipe['a']['shape'],recipe['output_shape']] if recipe['shared'] else [recipe['a']['shape'],recipe['b']['shape'],recipe['output_shape']]
        flags=[True,True] if recipe['shared'] else [bool(recipe['a']['requires']),bool(recipe['b']['requires']),True]
        need(row['roles']==roles and len(row['forward'])==len(roles)
             and len(row['inputs'])==2 and len(row['seeds'])==len(row['rounds'])==3 and len(row['after_clear'])==1,'whole requested forward/backward/clear population')
        for position,value in enumerate(row['inputs']):
            tensor(value,dict(dtype=recipe['dtype'],shape=recipe['a' if position==0 else 'b']['shape']));snapshots+=1
            need(value['is_leaf'] and not value['is_view'] and not value['retains_grad']
                 and value['requires_grad']==bool(recipe['a' if position==0 else 'b']['requires']),'actual owned leaf input metadata')
        if recipe['shared']:need(row['inputs'][0]==row['inputs'][1],'both actual operands are the same complete TensorImpl')
        else:need(row['inputs'][0]['tensor_impl']!=row['inputs'][1]['tensor_impl']
                  and row['inputs'][0]['storage_impl']!=row['inputs'][1]['storage_impl'],'independent ordinary input TensorImpl and Storage')
        for position,value in enumerate(row['forward']):
            tensor(value,dict(dtype=recipe['dtype'],shape=shapes[position]));snapshots+=1
            need(value['requires_grad']==flags[position] and value['is_leaf']==(position<len(roles)-1)
                 and value['retains_grad']==bool(position==len(roles)-1 and recipe['retain']),'actual leaf/matmul-output gradient metadata')
        need(row['forward'][0]==row['inputs'][0] and (recipe['shared'] or row['forward'][1]==row['inputs'][1]),'same complete actual operand snapshots')
        for value in row['seeds']:
            tensor(value,dict(dtype=recipe['dtype'],shape=recipe['output_shape']));snapshots+=1
            need(not value['requires_grad'] and value['is_leaf'] and not value['is_view'],'ordinary actual explicit seed')
        positions=[i for i in range(len(roles)-1) if flags[i]]+([len(roles)-1] if recipe['retain'] else [])
        grad_shapes={}
        for round_index,step in enumerate(row['rounds']):
            need(step['index']==round_index and step['retain_graph']==(round_index<2)
                 and [g['position'] for g in step['gradients']]==positions
                 and len(step['nodes'])==len(roles),'all exact repeated normal backward options')
            for position,value in enumerate(step['nodes']):
                tensor(value,dict(dtype=recipe['dtype'],shape=shapes[position]));snapshots+=1
                need(value==row['forward'][position],'all actual forward Tensor metadata/storage remain unchanged through backward')
            for item in step['gradients']:
                need(item['role']==roles[item['position']] and item['tensor'] is not None,'same selected actual leaf or retained output gradient')
                shape=shapes[item['position']];tensor(item['tensor'],dict(dtype=recipe['dtype'],shape=shape),True);snapshots+=1
                grad_shapes[item['tensor']['tensor_impl']]=shape
            for item in step['held']:
                need(item['identity']==item['tensor']['tensor_impl'] and item['identity'] in grad_shapes,'held gradients derive from real previously observed selected bindings')
                tensor(item['tensor'],dict(dtype=recipe['dtype'],shape=grad_shapes[item['identity']]),True);snapshots+=1
        clear=row['after_clear'][0]
        need(clear['after_round']==1 and [g['position'] for g in clear['gradients']]==positions
             and all(g['tensor'] is None for g in clear['gradients']),'actual clear removes every selected binding')
        for item in clear['held']+row['final']['held_before_public_release']:
            need(item['identity']==item['tensor']['tensor_impl'] and item['identity'] in grad_shapes,'all old actual held gradient identities')
            tensor(item['tensor'],dict(dtype=recipe['dtype'],shape=grad_shapes[item['identity']]),True);snapshots+=1
        order=list(range(len(roles))) if recipe['dtype']==5 else list(reversed(range(len(roles))))
        need(row['final']['release_order']==order and [e['position'] for e in row['final']['public_releases']]==order,'all explicit public release order')
        for release in row['final']['public_releases']:
            for item in release['held']:
                need(item['identity']==item['tensor']['tensor_impl'] and item['identity'] in grad_shapes,'entire actual held population survives until explicit final release')
                tensor(item['tensor'],dict(dtype=recipe['dtype'],shape=grad_shapes[item['identity']]),True);snapshots+=1
        need(not any(row['final']['public_releases'][-1]['python_wrappers_alive'])
             and not any(row['final']['held_wrappers_alive']),'all real public and held wrapper lifetimes complete')
    common.unchanged(sources)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0) and not any(x=='torch' or x.startswith('torch.') for x in sys.modules),'earliest independent pure audit zero')
    result=dict(status='PASS_COMPLETE_FIXED_HALF_MATMUL192_INDEPENDENT_PURE',cases=192,tensor_snapshots=snapshots,
        all_original_bytes_and_recipe_metadata_checked=True,original_actual_source_inputs_unchanged=True,
        children_started=0,Torch_executed=False,audit=AUDIT,actual_supervisor=common.bytes_pin(parent_raw),
        actual_reference=common.bytes_pin(report_raw),original_eleven=common.bytes_pin(original_raw))
    common.save(out/'report.json',result);print(json.dumps(result),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
