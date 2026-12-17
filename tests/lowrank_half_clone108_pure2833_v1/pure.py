#!/usr/bin/env python3
"""Replay all108 original strict Tensor comparisons, wires and complete Owners without a process."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('independent native replay cannot start a process')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):
        AUDIT['Torch_import_attempts']+=1;raise RuntimeError('independent native replay cannot import Torch')
sys.addaudithook(audit)

import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
raw=(HERE/'common.py').read_bytes()
need(pin(raw)==dict(bytes=4977,sha256='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471'),'whole original common')
spec=importlib.util.spec_from_file_location('halfclone4_pure_common',HERE/'common.py')
common=importlib.util.module_from_spec(spec);spec.loader.exec_module(common)
DRIVER=dict(bytes=15523,sha256='83fce2b670029b0670f0667f7d0be3b3a13e8847f3c7b34811376be461433940')
def make_session(original_root,original_report,image_sha,inputs,counters):
    class ReplaySession:
        """Exact original wire/Owner source; recorded PID is never a new process."""
        def __init__(self,executable,*,directory=None,**kwargs):
            need(not kwargs and directory is not None,'only original normal Session constructor')
            need(common.simple(common.identity(executable))['sha256']==image_sha,'entire exact original ELF')
            case=Path(directory).parent.name
            self.original=original_root/case
            self.frames=json.loads(common.read(self.original/'frames.json'))
            self.transport=json.loads(common.read(self.original/'raw/transport.json'))
            self.pid=self.transport['pid'];self.exit_code=None
            need(self.transport['executable_sha256']==image_sha and self.transport['exit_code']==0
                 and self.transport['frames']==len(self.frames) and self.transport['responses_before_stdin_eof'] is True
                 and len(self.transport['rows'])==len(self.frames),'complete original real native session')
            self.requests=(self.original/'raw/requests.frames.bin').open('rb')
            self.responses=(self.original/'raw/responses.frames.bin').open('rb')
            self.index=0;self.phase='before';self.owner_bytes=0
            self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=False)
            expected=next(r for r in original_report['rows'] if Path(r['path']).parent.name==case)
            need(expected['pid']==self.pid and expected['exit_code']==0 and expected['frames']==len(self.frames)
                 and expected['owners']==2*len(self.frames),'same actual recorded child in complete native producer')
            self.closed=False
            for i,frame in enumerate(self.frames):
                need(frame['frame']==i+1 and self.transport['rows'][i]==dict(frame=i+1,pid=self.pid,response_bytes=frame['response']['bytes'],stdin_open=True),
                     'entire original per-frame transport receipt')
                if i:
                    need({k:frame['before'][k] for k in ('pointer','length','live','raw')}==
                         {k:self.frames[i-1]['after'][k] for k in ('pointer','length','live','raw')},
                         'every actual owner transition connects to the next exact before image')
        def owner(self):
            need(self.index<len(self.frames) and self.phase in ('before','after'),'exact Owner call order')
            frame=self.frames[self.index];which=self.phase
            row=frame[which];archive=row['archive'];path=Path(archive['path']).resolve(strict=True)
            need(path==self.original/'owners'/(row['raw']['sha256']+'.gz') and str(path) in inputs,'whole bound original Owner archive path')
            compressed=common.read(path,{k:archive[k] for k in ('bytes','sha256')})
            raw=gzip.decompress(compressed)
            need(pin(raw)==row['raw'] and len(raw)==row['length'] and row['live']==1 and (row['pointer']==0)==(row['length']==0),
                 'all complete actual Owner bytes, mapping metadata and gzip EOF')
            value=dict(pointer=row['pointer'],length=row['length'],live=row['live'],bytes=raw)
            self.owner_bytes+=len(raw);counters['Owner_endpoints']+=1;counters['logical_Owner_bytes']+=len(raw)
            if which=='before':self.phase='exchange'
            else:self.index+=1;self.phase='before'
            return value
        def exchange(self,body):
            need(self.phase=='exchange' and self.index<len(self.frames),'exact original exchange order')
            frame=self.frames[self.index]
            head=self.requests.read(16);need(len(head)==16,'complete recorded request header')
            magic,size=struct.unpack('<8sQ',head)
            need(magic==b'HTOWNR01' and size==len(body) and 32<=size<=1<<20,'whole original request envelope')
            original=self.requests.read(size)
            need(original==body and pin(original)==frame['request'],'unchanged original driver regenerates every actual request byte')
            head=self.responses.read(16);need(len(head)==16,'complete actual response header')
            magic,size=struct.unpack('<8sQ',head)
            need(magic==b'HTOWNS01' and 32<=size<=1<<20,'whole actual response envelope')
            response=self.responses.read(size);need(len(response)==size and pin(response)==frame['response'],'all original response bytes')
            self.phase='after';counters['frames']+=1
            return response
        def finish(self,expected=0):
            need(not self.closed and expected==0 and self.phase=='before' and self.index==len(self.frames)
                 and not self.requests.read(1) and not self.responses.read(1),'all original requests, responses and Owner endpoints consumed through EOF')
            self.requests.close();self.responses.close();self.closed=True;self.exit_code=self.transport['exit_code']
            counters['sessions']+=1
            common.save(self.directory/'recorded-transport-replayed.json',dict(recorded_original=self.transport,
                new_child_started=False,complete_original_wire_and_Owners_read=True,logical_Owner_bytes=self.owner_bytes))
    return ReplaySession

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--source-manifest-sha256',required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real independent pure -I -S -B')
    root=a.input.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    sources=common.source_manifest(HERE,a.source_manifest_sha256)
    inputs={str(path):common.identity(path) for path in common.physical_files(root).values()}
    original_inputs=common.source_manifest(root/'source',common.identity(root/'source/source-manifest.json')['sha256'])
    for name in ('driver.py','common.py','cases.json','reference-pins.json','probe.py','protocol.py','memory.py','lifetime.py','literal_encoding.py','owner_client.py','basis-half-native.py','process.py'):
        need(common.read(HERE/name)==common.read(root/'source'/name),'every whole original numeric/14field/alias/Owner/lifetime/reference source unchanged')
    outcome=json.loads(common.read(root/'outcome.json'));receipt=outcome['receipt'];summary=outcome['summary']
    need(outcome['status']=='PASS_HALFCLONE2833_NORMAL108_COMPLETE' and common.complete_receipt(receipt,receipt['argv'])
         and summary['cases']==108 and summary['failed']==[] and summary['differences_by_field']=={}
         and summary['frames']==21060 and summary['owners']==42120,'whole original native108 strict success and process receipt')
    argv=receipt['argv']
    def argument(name):
        need(argv.count(name)==1 and argv.index(name)+1<len(argv),'one real original named argument')
        return argv[argv.index(name)+1]
    profile=dict(build=argument('--build'),source=argument('--source'),native=argument('--native'),
                 functions=int(argument('--functions')),reference=argument('--reference'))
    need(profile['functions']==2833 and profile['source']=='ca86627659a2c36802e6a163635e74c3cf6ddcbaeeb4057262376588c161a820'
         and profile['native']=='a3d3de65a0f3b092b297a998f2ecfc02f2fcc8a3fb6da99542561576e13f13ec',
         'exact whole same2833 source/image and no former numerical qualification transfer')
    original_root=root/'native108';report_path=original_root/'report.json'
    need(Path(argument('--output'))==original_root,'actual complete native108 output')
    raw_report=common.read(report_path,outcome['complete_report']);original_report=json.loads(raw_report)
    need(original_report['status']=='PASS_ALL_HALFCLONE108_NATIVE_STRICT14_AND_FULL_OWNER'
         and original_report['failed']==[] and original_report['differences_by_field']=={}
         and original_report['cases']==108 and len(original_report['rows'])==108
         and original_report['native']['sha256']==profile['native'] and original_report['source']['sha256']==profile['source']
         and original_report['all14_metadata_and_signed_raw_bytes_compared']
         and original_report['TensorImpl_and_Storage_alias_relations_compared'],'complete actual strict comparison report')
    for stream in ('stdout','stderr'):
        need(common.simple(common.identity(root/'native-process'/('runner.'+stream)))==
             dict(bytes=receipt[stream+'_bytes'],sha256=receipt[stream+'_sha256']),'whole original native108 supervising stdout/stderr')
    need(json.loads(common.read(root/'native-process/runner.json'))==receipt,'same actual supervisor report')
    counters=dict(frames=0,Owner_endpoints=0,logical_Owner_bytes=0,sessions=0)
    replay=make_session(original_root,original_report,profile['native'],inputs,counters)
    driver=common.module(HERE/'driver.py','halfclone108_entire_original_driver',DRIVER)
    old_load=driver.load
    def load(name):
        module=old_load(name)
        if name=='protocol':module.Session=replay
        return module
    driver.load=load
    original_argv=list(sys.argv)
    command=[str(HERE/'driver.py'),'--build',profile['build'],'--source',profile['source'],'--native',profile['native'],
             '--functions',str(profile['functions']),'--reference',profile['reference'],
             '--source-manifest-sha256',a.source_manifest_sha256,'--output',str(out/'replayed')]
    try:
        sys.argv=command
        code=driver.main()
    finally:sys.argv=original_argv
    need(code==0,'entire original108 program regenerated all normal requests and strict actualTorch comparisons without a child')
    replayed=json.loads(common.read(out/'replayed/report.json'))
    top=('status','cases','failed','differences_by_field','frames','owners','source','native','build',
         'all14_metadata_and_signed_raw_bytes_compared','TensorImpl_and_Storage_alias_relations_compared',
         'Python_wrapper_weakrefs_not_claimed_as_native_heap_identity')
    need({k:replayed[k] for k in top}=={k:original_report[k] for k in top},'all exact same original top-level numeric and lifetime outcomes')
    need(len(replayed['rows'])==108 and replayed['complete_reference_inputs']==original_report['complete_reference_inputs'],
         'whole unchanged reference tree and entire108 population')
    case_readback=[]
    for index,(observed,expected) in enumerate(zip(replayed['rows'],original_report['rows'])):
        fields=('index','spec','status','frames','owners','pid','exit_code','differences')
        need({k:observed[k] for k in fields}=={k:expected[k] for k in fields} and expected['index']==index,
             'same complete native case and original actual PID')
        left=Path(observed['path']);right=Path(expected['path'])
        need(left==out/'replayed'/right.parent.name/'report.json'
             and right==original_root/right.parent.name/'report.json' and str(right) in inputs,'entire original and explicit new replay case paths')
        actual=common.read(right,expected['report']);again=common.read(left,observed['report'])
        need(again==actual,'every original per-case JSON byte,84words,all8tables,Tensor/Storage alias and held gradient observation reproduced')
        case_readback.append(dict(index=index,original_path=str(right),replayed_path=str(left),complete_report=pin(actual)))
    need(counters['sessions']==108 and counters['frames']==21060 and counters['Owner_endpoints']==42120,
         'all108 original transports and every original Owner endpoint through EOF')
    common.unchanged(inputs);common.unchanged(original_inputs);common.unchanged(sources)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0) and not any(x=='torch' or x.startswith('torch.') for x in sys.modules),'earliest process/import audits stay zero')
    report=dict(schema='heptatorch.halfclone2833.normal108.complete-independent-pure.v1',
        status='PASS_COMPLETE_HALFCLONE2833_NORMAL108_INDEPENDENT_PURE',cases=108,**counters,
        original_files=len(inputs),original_logical_bytes=sum(x['bytes'] for x in inputs.values()),
        all_complete_original_inputs_unchanged=True,whole_original_driver_unchanged=DRIVER,
        original_native_report=pin(raw_report),replayed_report=common.simple(common.identity(out/'replayed/report.json')),
        source=original_report['source'],native=original_report['native'],original_recorded_native_PIDs_only=True,
        replayed_driver_literal_native_child_count_refers_only_to_original_producer=True,
        complete_case_reports=case_readback,children_started=0,Torch_executed=False,audit=AUDIT)
    common.save(out/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','frames','Owner_endpoints','logical_Owner_bytes','sessions','original_files','original_logical_bytes','children_started','Torch_executed','audit')}),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
