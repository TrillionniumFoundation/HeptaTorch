#!/usr/bin/env python3
"""Replay every normal Half clone4 original request, response and complete Owner without a process."""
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
DRIVER=dict(bytes=6556,sha256='09862f2bd24f2eae53a2b01461e58b0363e3fd7b0d2521e58bfa4717bab7ee20')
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
            expected=next(r for r in original_report['rows'] if r['spec']['name']==case)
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
    original_manifest=json.loads(common.read(root/'source/source-manifest.json'))
    original_inputs=common.source_manifest(root/'source',common.identity(root/'source/source-manifest.json')['sha256'])
    for name in ('driver.py','probe.py','protocol.py','memory.py','lifetime.py','literal_encoding.py','owner_client.py','basis-half-native.py'):
        need(common.read(HERE/name)==common.read(root/'source'/name),'every full original numeric, protocol and complete Owner source identical')
    outcome=json.loads(common.read(root/'outcome.json'))
    need(outcome['status']=='PASS_NEW_NORMAL_HALF_CLONE4' and len(outcome['rows'])==1 and outcome['error'] is None,'original actual four-case producer complete success')
    result=outcome['rows'][0];profile=result['profile'];receipt=result['receipt']
    need(common.complete_receipt(receipt,receipt['argv']) and result['summary']==dict(status='PASS_NORMAL_HALF_CLONE4',cases=4,failed=[],frames=436,owners=872),
         'complete original actual native4 receipt and population')
    original_root=root/profile['name'];report_path=original_root/'report.json'
    original_report=json.loads(common.read(report_path,{k:result['complete_report'][k] for k in ('bytes','sha256')}))
    need(original_report['status']=='PASS_NORMAL_HALF_CLONE4' and original_report['failed']==[]
         and original_report['native']['sha256']==profile['native'] and original_report['source']['sha256']==profile['source'],
         'entire original numerical report bound to its actual source and ELF')
    counters=dict(frames=0,Owner_endpoints=0,logical_Owner_bytes=0,sessions=0)
    replay=make_session(original_root,original_report,profile['native'],inputs,counters)
    driver=common.module(HERE/'driver.py','halfclone4_entire_original_driver',DRIVER)
    old_load=driver.load
    def load(name):
        module=old_load(name)
        if name=='protocol':module.Session=replay
        return module
    driver.load=load
    original_argv=list(sys.argv)
    command=[str(HERE/'driver.py'),'--build',profile['build'],'--source',profile['source'],'--native',profile['native'],
             '--functions',str(profile['functions']),'--output',str(out/'replayed')]
    try:
        sys.argv=command
        code=driver.main()
    finally:sys.argv=original_argv
    need(code==0,'whole original four-case numerical/Owner/lifetime program replays without a child')
    replayed=json.loads(common.read(out/'replayed/report.json'))
    need(replayed['rows']==original_report['rows']
         and {k:replayed[k] for k in ('status','cases','failed','frames','owners','source','native','build')}==
             {k:original_report[k] for k in ('status','cases','failed','frames','owners','source','native','build')},
         'every original tensor byte,84-word snapshot,all-table lifetime,row and recorded PID reproduced exactly')
    need(counters['sessions']==4 and counters['frames']==436 and counters['Owner_endpoints']==872,
         'complete all4/436/872 original replay population')
    common.unchanged(inputs);common.unchanged(original_inputs);common.unchanged(sources)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0) and not any(x=='torch' or x.startswith('torch.') for x in sys.modules),'earliest independent audit zero')
    report=dict(schema='heptatorch.halfclone2832.normal4.complete-pure.v1',
        status='PASS_COMPLETE_HALF_CLONE2832_NORMAL4_INDEPENDENT_PURE',cases=4,**counters,
        original_files=len(inputs),original_logical_bytes=sum(x['bytes'] for x in inputs.values()),
        all_complete_original_inputs_unchanged=True,whole_original_driver_unchanged=DRIVER,
        original_native_report=common.simple(common.identity(report_path)),replayed_report=common.simple(common.identity(out/'replayed/report.json')),
        source=original_report['source'],native=original_report['native'],original_recorded_native_PIDs_only=True,
        children_started=0,Torch_executed=False,audit=AUDIT)
    common.save(out/'report.json',report);print(json.dumps(report),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
