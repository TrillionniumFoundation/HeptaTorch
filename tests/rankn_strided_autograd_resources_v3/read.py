#!/usr/bin/env python3
"""Replay every actual resource frame, complete Owner and own-child kernel limit record."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import struct
import sys
import importlib.util

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen_strided_resource_execution',HERE/'run.py')
execution=importlib.util.module_from_spec(spec);spec.loader.exec_module(execution)
cases,native,s,need=execution.cases,execution.native,execution.s,execution.need
ORIGINAL=HERE.parent/'rankn_triangle_autograd_v1/replay.py'
raw=ORIGINAL.read_bytes()
need(hashlib.sha256(raw).hexdigest()=='8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945',
     'whole immutable original raw transport and complete Owner reader')
selected={node.name:ast.get_source_segment(raw.decode(),node) for node in ast.parse(raw).body
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ('Replay','inventory','json_lines')}
need(set(selected)=={'Replay','inventory','json_lines'},'all three complete original raw-reader definitions')
scope=dict(native=native,s=s,struct=struct,json=json,Path=Path,
    cas=native.load(HERE.parent/'rankn_views/owner_cas.py','resource_complete_cas_reader'))
exec(compile('\n\n'.join(selected.values())+'\n',str(HERE/'unchanged-original-reader.py'),'exec'),scope)
OriginalReplay,inventory=(scope[name] for name in ('Replay','inventory'))
TRANSPORT=dict(original=native.reader.identity(ORIGINAL),
    unchanged_definitions={name:execution.limits.identity(body.encode()) for name,body in selected.items()},
    complete_original_definitions_unchanged=True)
need(ORIGINAL.read_bytes()==raw,'original reader remains byte-identical')


def limits_values(raw):
    rows=[line.split() for line in raw.decode().splitlines() if line.startswith('Max address space')]
    need(len(rows)==1 and len(rows[0])==6 and rows[0][5]=='bytes','complete actual Linux address-space limit row')
    return [-1 if value=='unlimited' else int(value) for value in rows[0][3:5]]


def process_stat(raw):
    pid=int(raw.split(b' ',1)[0]);fields=raw.decode().rsplit(')',1)[1].split()
    need(len(fields)>=21,'complete retained Linux process stat')
    return dict(pid=pid,ppid=int(fields[1]),start_ticks=int(fields[19]),vm_size=int(fields[20]))


class Replay(OriginalReplay):
    def __init__(self,directory,build):
        self.limit_events=json.loads((directory/'process-limits.json').read_bytes())
        self.limit_cursor=0;self.active_limit=None;self.limit_files=set()
        super().__init__(directory,build)

    def kernel_files(self,rows):
        need(set(rows)=={'status','maps','limits','stat'},'all four complete original kernel process files')
        values={}
        for kind,pin in rows.items():
            relative=Path(pin['path'])
            need(relative.parts[0]=='process-limits' and len(relative.parts)==2 and '..' not in relative.parts,
                 'explicit original child record path')
            path=self.output/relative;raw=path.read_bytes()
            need(execution.limits.identity(raw)=={k:pin[k] for k in ('bytes','sha256')},
                 'every complete original kernel record byte')
            need(relative.as_posix() not in self.limit_files,'each original process file consumed once')
            self.limit_files.add(relative.as_posix());values[kind]=raw
        stat=process_stat(values['stat'])
        need(stat['pid']==self.transport['pid'],'kernel process incarnation belongs to the original native child')
        pids=[line.split()[1] for line in values['status'].decode().splitlines() if line.startswith('Pid:')]
        need(pids==[str(stat['pid'])] and stat['vm_size']==execution.limits.vm_size(values['status']),
             'independent complete proc stat/status PID and address-space observations agree')
        return values,stat

    def event(self,kind,label):
        need(self.limit_cursor<len(self.limit_events),'required original kernel limit event')
        event=self.limit_events[self.limit_cursor];self.limit_cursor+=1
        need(event['kind']==kind and event['label']==label and event['pid']==self.transport['pid']
             and event['actual_prlimit_call'] is True,'exact original limit event and child')
        return event

    def limit_address_space(self,label):
        need(self.active_limit is None,'one original active native limit')
        event=self.event('apply',label)
        before,first=self.kernel_files(event['complete_process_files_before'])
        after,second=self.kernel_files(event['complete_process_files_after'])
        need(first==second and before['maps']==after['maps'],'limit applies to the same unchanged native process mappings')
        need(limits_values(before['limits'])==event['original_limits']
             and limits_values(after['limits'])==event['applied_limits'],
             'both actual kernel limit records agree with the retained syscall observations')
        need(event['hard_limit_unchanged'] is True and event['original_limits'][1]==event['applied_limits'][1],
             'original hard limit unchanged')
        need(self.owners>0,'original full pressured Owner already observed')
        witness=self.witnesses[self.owners-1]
        need(witness['length']==event['observed_owner_bytes'],'bound allocation uses the actual complete pressured Owner length')
        mapping=(witness['length']+4095)//4096*4096
        need(event['owner_mapping_bytes']==mapping and event['additional_mapping_allowance']==8192
             and event['observed_vm_size']==first['vm_size']
             and event['applied_limits'][0]==first['vm_size']+mapping+8192,
             'exact predeclared actual address-space budget reconstructed')
        for old in event['original_limits']:
            need(old==-1 or old>=event['applied_limits'][0],'original limit permits the narrower bound')
        self.active_limit=(event,first)
        return event

    def restore_address_space(self,label):
        need(self.active_limit is not None,'original child limit is active before restoration')
        applied,incarnation=self.active_limit
        event=self.event('restore',label)
        values,stat=self.kernel_files(event['complete_process_files'])
        need((stat['pid'],stat['ppid'],stat['start_ticks'])==
             (incarnation['pid'],incarnation['ppid'],incarnation['start_ticks']),
             'same actual child and start time after allocation refusal')
        need(event['previous_limits']==applied['applied_limits']
             and event['restored_limits']==applied['original_limits']==limits_values(values['limits']),
             'actual original address-space limits fully restored before recovery')
        self.active_limit=None
        return event

    def finish(self,expected):
        need(self.active_limit is None and self.limit_cursor==len(self.limit_events)
             and self.limit_events==expected['address_space_events'],'all original limit events fully consumed')
        actual={path.relative_to(self.output).as_posix() for path in (self.output/'process-limits').glob('*') if path.is_file()}
        need(actual==self.limit_files,'every original complete process-limit file consumed')
        value=super().finish(expected)
        value.update(address_space_events=len(self.limit_events),complete_process_files=len(actual))
        return value


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('native','runtime','build-report','reference','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    execution.admission.arguments(parser);options=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated assertion-enabled pure reader')
    reader_sources={str(path):native.reader.identity(path) for path in
        (Path(__file__).resolve(),ORIGINAL,HERE.parent/'rankn_views/owner_cas.py')}
    root=options.native.resolve(strict=True);originals=inventory(root.parent)
    report=json.loads((root/'report.json').read_bytes())
    need(report['schema']=='heptatorch.strided-autograd2394.resources.v3'
         and report['status']=='PASS_NATIVE_STRIDED_AD_RESOURCE_AND_VERSION_BOUNDARIES'
         and report['native_executed'] is True and report['fresh_Torch_executed'] is False
         and report['upstream_mutation_refusal_equivalence_claimed'] is False
         and report['noncanonical_contiguous_leaf_qualified'] is False,
         'exact finite resource and native Version boundaries')
    execution.admission.configure(options)
    build=execution.admission.bind(options.runtime,options.build_report)
    need(build==report['build']==report['post_execution_build'],'entire original source and both native builds unchanged')
    need(execution.DERIVATION==report['resource_derivation']
         and execution.PREVIOUS_DERIVATION==report['previous_derivation']
         and execution.error_contract.verify(options.build_report)==report['allocation_contract'],
         'all complete original harness inverses and actual HIA error contract')
    recipes=native.cases.cases();observed,reference=native.reader.read(options.reference,recipes)
    row,actual=recipes[0],observed[0]
    need(report['reference']==reference and report['reference_case_id']==row['id']
         and report['reference_case_sha256']==native.cases.digest(actual),'entire original actual reference')
    required={path.relative_to(execution.ROOT).as_posix() for path in execution.producer_paths()}
    need(set(report['sources'])==required,'every complete original native harness source declared')
    for relative,pin in report['sources'].items():
        saved=root/'producers'/relative;current=execution.ROOT/relative
        need(native.reader.identity(saved)==native.reader.identity(current)==pin and saved.read_bytes()==current.read_bytes(),
             'whole original source bytes preserved in the original snapshot and current producer')
    supervisor=json.loads((root.parent/'supervisor-report.json').read_bytes())
    receipt=json.loads((root.parent/'process/runner.json').read_bytes())
    need(supervisor['status']=='PASS_ACTUAL_NATIVE_RESOURCE_EXECUTION' and supervisor['process']==receipt
         and receipt['exit_code']==0 and receipt['stdout_EOF'] and receipt['stderr_EOF']
         and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
         and not receipt['running_descendants_after_cleanup'],'original successful execution and both terminal streams')
    for channel in ('stdout','stderr'):
        need(native.reader.identity(root.parent/'process'/('runner.'+channel))==
             dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
             'entire original actual execution stream')
    need(receipt['stderr_bytes']==0 and supervisor['native_result']==native.reader.identity(root/'report.json'),
         'original successful outer producer binds this exact native report')
    need(supervisor['sources_before']==supervisor['sources_after'],'original outer sources unchanged')
    workspace=execution.ROOT.parent
    for name,pin in supervisor['sources_before'].items():
        current=Path(name);saved=root.parent/'supervisor-producers'/current.relative_to(workspace)
        need(native.reader.identity(current)==native.reader.identity(saved)==pin and current.read_bytes()==saved.read_bytes(),
             'all full original supervisor sources')
    names=[kind+'-free-'+str(free) for kind,free in execution.PLAN]+['changed-version']
    need([item['directory'] for item in report['sessions']]==names and len(report['cases'])==5,
         'exact original five-child population')
    sessions=[];results=[]
    for (kind,free),expected,saved in zip(execution.PLAN,report['sessions'][:4],report['cases'][:4]):
        replay=Replay(root/expected['directory'],build)
        result=cases.resource_case(replay,row,actual,kind,free)
        need(result==saved and result['actual_error']==3,'all original recovery bytes, gradients and kernel records replay exactly')
        results.append(result);sessions.append(replay.finish(expected))
    replay=Replay(root/'changed-version',build)
    result=cases.version_case(replay,row,actual)
    need(result==report['cases'][4] and result['actual_error']==7,'all original changed-Version graph and rollback predicates')
    results.append(result);sessions.append(replay.finish(report['sessions'][4]))
    for key in ('frames','owner_observations','rollback_frames'):
        need(sum(item[key] for item in sessions)==report[key],'all original '+key)
    need(report['actual_oom_refusals']==report['identical_request_recoveries']==len(results)-1==4
         and report['native_version_refusals']==report['version_reconstruction_recoveries']==1,
         'all case counts reconstructed from original actual frames')
    need(execution.admission.bind(options.runtime,options.build_report)==build
         and native.reader.read(options.reference,recipes)[1]==reference,'entire build and reference unchanged after replay')
    need(inventory(root.parent)==originals,'whole original files and exact census unchanged after complete replay')
    need(all(native.reader.identity(path)==pin for path,pin in reader_sources.items()),
         'every complete reader source unchanged during replay')
    result=dict(schema='heptatorch.strided-autograd.resources.raw-readback.v3',
        status='PASS_COMPLETE_NATIVE_RESOURCE_VERSION_AND_KERNEL_LIMIT_READBACK',
        original_report=native.reader.identity(root/'report.json'),original_inventory=originals,
        complete_original_files=len(originals),complete_original_bytes=sum(v['bytes'] for v in originals.values()),
        build=build,reference=reference,sessions=sessions,transport_derivation=TRANSPORT,reader_sources=reader_sources,
        frames=sum(v['frames'] for v in sessions),owner_observations=sum(v['owner_observations'] for v in sessions),
        rollback_frames=sum(v['rollback_frames'] for v in sessions),
        complete_owner_bytes_read=sum(v['complete_owner_bytes_read'] for v in sessions),
        actual_oom_refusals=4,identical_request_recoveries=4,native_version_refusals=1,
        version_reconstruction_recoveries=1,complete_process_files=sum(v['complete_process_files'] for v in sessions),
        native_executed_by_reader=False,Torch_executed_by_reader=False,prlimit_executed_by_reader=False,
        original_evidence_modified=False,upstream_mutation_refusal_equivalence_claimed=False,
        full_pytorch_rewrite_complete=False)
    options.output.parent.mkdir(parents=True,exist_ok=True)
    with options.output.open('x') as stream:json.dump(result,stream,sort_keys=True,indent=2);stream.write('\n')
    print(json.dumps({key:result[key] for key in ('status','complete_original_files','frames','owner_observations',
        'rollback_frames','complete_owner_bytes_read','complete_process_files')}))


if __name__=='__main__':main()
