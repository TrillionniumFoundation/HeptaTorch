#!/usr/bin/env python3
"""Independent no-process/no-Torch whole readback of a new fixed Half clone108 reference."""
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
    need(parent['status']=='PASS_COMPLETE_FIXED_HALF_CLONE108_BEFORE_ACTUAL_AFTER'
         and parent['complete17467_and_official12567'] is True,'complete original actual supervisor outcome')
    original_raw=common.read(root/'reference/report.json',parent['original_eleven']);original=json.loads(original_raw)
    report_raw=common.read(root/'reference/clone108-report.json',parent['actual_reference']);report=json.loads(report_raw)
    need(report['status']=='PASS_ACTUAL_FIXED_TORCH_HALF_CLONE108' and report['errors']==[]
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
    need(len(report['rows'])==len(plan)==108,'exact all108 population')
    selected=sorted((root/'reference/clone108').glob('*.json.gz'))
    need({str(p) for p in selected}=={r['path'] for r in report['rows']},'all and only108 complete actual case files')
    snapshots=0
    for index,(binding,recipe) in enumerate(zip(report['rows'],plan)):
        need(binding['index']==index and binding['name']==recipe['name'],'whole ordered population')
        raw=common.read(binding['path'],binding['compressed']);decoded=gzip.decompress(raw)
        need(common.bytes_pin(decoded)==binding['decoded'],'whole gzip through complete EOF')
        row=json.loads(decoded)
        need(row['recipe']==recipe and row['status']=='PASS_NORMAL_ACTUAL_TORCH_HALF_CLONE'
             and binding['status']==row['status'],'exact actual normal recipe and outcome')
        need(len(row['forward'])==recipe['depth']+1 and len(row['rounds'])==4
             and len(row['after_clear'])==1,'whole forward/backward/clear count')
        for position,value in enumerate(row['forward']):
            tensor(value,recipe);snapshots+=1
            need(value['requires_grad'] and value['is_leaf']==(position==0) and not value['is_view']
                 and value['retains_grad']==bool(position and recipe['retain']),'actual forward clone AD metadata')
            need(value['logical_hex']==row['forward'][0]['logical_hex'],'clone forwards actual identity values')
        tensor(row['seed'],recipe);snapshots+=1
        positions=[0]+(list(range(1,recipe['depth']+1)) if recipe['retain'] else [])
        for round_index,step in enumerate(row['rounds']):
            need(step['index']==round_index and step['retain_graph']==(recipe['retain'] and round_index<3)
                 and [g['position'] for g in step['gradients']]==positions,'all exact repeated normal backward options')
            for value in step['nodes']:
                tensor(value,recipe);snapshots+=1
            for item in step['gradients']+step['held']:
                need(item['tensor'] is not None,'leaf/retained grad actual exists')
                tensor(item['tensor'],recipe,True);snapshots+=1
        clear=row['after_clear'][0]
        need(clear['after_round']==1 and [g['position'] for g in clear['gradients']]==positions
             and all(g['tensor'] is None for g in clear['gradients']),'actual clear removes all selected bindings')
        for item in clear['held']+row['final']['held_before_public_release']:
            tensor(item['tensor'],recipe,True);snapshots+=1
        order=list(range(recipe['depth']+1)) if recipe['dtype']==5 else list(reversed(range(recipe['depth']+1)))
        need(row['final']['release_order']==order
             and [e['position'] for e in row['final']['public_releases']]==order,'all explicit public release order')
        for release in row['final']['public_releases']:
            for item in release['held']:
                tensor(item['tensor'],recipe,True);snapshots+=1
        need(not any(row['final']['public_releases'][-1]['python_wrappers_alive'])
             and not any(row['final']['held_wrappers_alive']),'actual public and held wrapper lifetime completion')
    common.unchanged(sources)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0) and not any(x=='torch' or x.startswith('torch.') for x in sys.modules),'earliest independent pure audit zero')
    result=dict(status='PASS_COMPLETE_FIXED_HALF_CLONE108_INDEPENDENT_PURE',cases=108,tensor_snapshots=snapshots,
        all_original_bytes_and_recipe_metadata_checked=True,original_actual_source_inputs_unchanged=True,
        children_started=0,Torch_executed=False,audit=AUDIT,actual_supervisor=common.bytes_pin(parent_raw),
        actual_reference=common.bytes_pin(report_raw),original_eleven=common.bytes_pin(original_raw))
    common.save(out/'report.json',result);print(json.dumps(result),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
