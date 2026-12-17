"""Zero-process complete byte replay of exact native eight; no Torch or numerical evaluator."""
import sys
PROCESS_ATTEMPTS=[]
def reject(event,args):
    if event in ('subprocess.Popen','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','os.system') or event.startswith(('os.exec','os.spawn')) or (
        event=='import' and args and (args[0]=='torch' or str(args[0]).startswith('torch.'))):
        PROCESS_ATTEMPTS.append(event)
        raise RuntimeError('pure replay forbids process creation and Torch import')
sys.addaudithook(reject)

import argparse
import gzip
import importlib.util
import io
import json
from pathlib import Path
import struct

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('half47_lowrank_loader_pure_v5',HERE/'loader.py')
L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)

def frames(c,raw,magic):
    at=0;rows=[]
    while at<len(raw):
        c.need(at+16<=len(raw),'complete original outer frame header')
        tag,size=struct.unpack_from('<8sQ',raw,at);at+=16
        c.need(tag==magic and 32<=size<=1<<20 and at+size<=len(raw),'complete original outer frame extent')
        rows.append(raw[at:at+size]);at+=size
    c.need(at==len(raw),'entire original framed stream consumed')
    return rows

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source-manifest-sha256',required=True)
    parser.add_argument('--capsule',required=True)
    parser.add_argument('--capsule-manifest',required=True)
    parser.add_argument('--native',required=True)
    parser.add_argument('--native-report-sha256',required=True)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    bound=L.setup(args.source_manifest_sha256);c=bound.c
    c.need(sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
           'actual independent pure process uses real I S B flags')
    cap=L.capsule(bound,args.capsule,args.capsule_manifest)
    root=Path(args.native).resolve(strict=True)
    report_raw=c.read(root/'report.json')
    c.need(c.bytes_pin(report_raw)['sha256']==args.native_report_sha256,'whole caller-fixed original native report')
    original=json.loads(report_raw)
    c.need(original['status']=='PASS_EIGHT_REAL_NATIVE_PROCESSES_COMPLETE_OWNER_AND_LIFETIME'
           and original['native_cases']==8 and len(original['cases'])==8
           and original['source_manifest_sha256']==args.source_manifest_sha256,
           'entire exact native population and source identity')
    all_inputs={str(path):c.identity(path) for path in c.physical_files(root).values()}
    scenario=L.physical('scenario.py','half47_lowrank_replayed_scenario_v5')
    results=[]
    class ReplaySession:
        def __init__(self,requests,responses):
            self.requests,self.responses,self.at=requests,responses,0
        def exchange(self,body):
            c.need(self.at<len(self.requests) and self.requests[self.at]==body,
                   'whole replayed command equals whole actually sent original request')
            value=self.responses[self.at];self.at+=1
            return value
    class ReplayNative(bound.native.Native):
        def __init__(self,directory):
            self.directory=directory;self.owner=bound.owner
            self.boundaries=[];self.journal=io.StringIO();self.capture_at=0
            self.events=[json.loads(line) for line in c.read(directory/'owner-captures.jsonl').splitlines()]
            self.actual_journal=[json.loads(line) for line in c.read(directory/'owner-frames.jsonl').splitlines()]
            self.manifest=json.loads(c.read(directory/'owner-blob-manifest.json'))
            request_raw=c.read(directory/'raw/requests.frames.bin')
            response_raw=c.read(directory/'raw/responses.frames.bin')
            self.s=ReplaySession(frames(c,request_raw,b'HTOWNR01'),frames(c,response_raw,b'HTOWNS01'))
            c.need(len(self.s.requests)==len(self.s.responses)==len(self.actual_journal),'all actual requests responses and journal rows')
            self.intents=[json.loads(line) for line in c.read(directory/'raw/request-intents.jsonl').splitlines()]
            c.need(len(self.intents)==len(self.s.requests),'all original actual write intents')
            for i,body in enumerate(self.s.requests):
                wire=b'HTOWNR01'+struct.pack('<Q',len(body))+body
                c.need(self.intents[i]==dict(frame=i+1,intended_bytes=len(wire),
                    intended_sha256=c.bytes_pin(wire)['sha256']),'each complete actual request intent')
            self.terminal=json.loads(c.read(directory/'raw/transport.json'))
            t=self.terminal
            c.need(t['status']=='PASS' and t['exit_code']==0 and t['stdout_EOF'] is True
                   and t['stderr_EOF'] is True and not t['forced_cleanup'] and not t['errors']
                   and t['selected_image_unchanged'] is True and t['actual_proc_exe_sha256']==L.IMAGE
                   and t['selected_native_sha256']==L.IMAGE
                   and t['frames']==len(self.s.requests)
                   and t['request_stream_sha256']==c.bytes_pin(request_raw)['sha256']
                   and t['response_stream_sha256']==c.bytes_pin(response_raw)['sha256'],
                   'complete actual original transport successful terminal and stream identities')
            for filename,sizekey,hashkey in (('stderr.bin','stderr_bytes','stderr_sha256'),
                    ('extra-stdout-after-frames.bin','extra_stdout_bytes','extra_stdout_sha256')):
                raw=c.read(directory/'raw'/filename)
                c.need(raw==b'' and t[sizekey]==0 and t[hashkey]==c.bytes_pin(raw)['sha256'],
                       'both complete actual empty error streams')
            self.proc=json.loads(c.read(directory/'actual-process.json'))
            c.need(self.proc['pid']==t['pid'] and self.proc['start_ticks']==t['start_ticks']
                   and self.proc['actual_exe_sha256']==L.IMAGE
                   and self.proc['actual_argv']==[self.proc['selected_executable']]
                   and bytes.fromhex(self.proc['actual_cmdline_hex'])==
                       (self.proc['selected_executable']+'\0').encode(),
                   'whole actual native child identity and argv')
            self.used=set()
        def capture(self,label):
            c.need(self.capture_at<len(self.events),'each complete original actual capture exists')
            event=self.events[self.capture_at]
            c.need(event['index']==self.capture_at and event['endpoint']['label']==label,
                   'actual original capture ordering and exact label')
            self.capture_at+=1;endpoint=event['endpoint'];digest=endpoint['sha256']
            row=self.manifest[digest]
            c.need(row['sha256']==digest and row['path']=='complete-owner/'+digest+'.bin.gz',
                   'complete owner content-addressed original file')
            path=self.directory/row['path']
            compressed=c.read(path,dict(bytes=row['compressed_bytes'],sha256=row['compressed_sha256']))
            c.need(c.identity(path)['mode']==row['mode'],'original compressed Owner file mode')
            raw=gzip.decompress(compressed)
            c.need(c.bytes_pin(raw)==dict(bytes=row['bytes'],sha256=digest)
                   and len(raw)==endpoint['length'],'all original actual decoded Owner bytes')
            snapshot=self.owner.decode_owner(raw,endpoint['pointer'])
            checks=self.owner.verify_snapshot(snapshot)
            c.need(checks==endpoint['checks'],'all original84-word and complete ownership predicates independently replay')
            self.used.add(digest)
            return snapshot,endpoint,raw
        def exchange(self,body,label):
            index=len(self.boundaries)
            value=super().exchange(body,label)
            c.need(self.boundaries[index]==self.actual_journal[index],
                   'every complete before/after Owner boundary and full wire record independently rederived')
            return value
        def finish(self):
            c.need(self.capture_at==len(self.events) and self.s.at==len(self.s.requests)
                   and len(self.boundaries)==len(self.actual_journal) and self.used==set(self.manifest),
                   'all actual Owner endpoints, complete raw frames and all unique Owner archives consumed')
            c.need({p.name for p in (self.directory/'complete-owner').iterdir()}==
                   {row['path'].split('/')[-1] for row in self.manifest.values()},
                   'no omitted or extra original Owner archive')
            return self.terminal
    for case,row in zip(bound.population,original['cases']):
        directory=root/('case-%02d'%case['index'])
        actual_raw=c.read(directory/'report.json',c.simple(row['report']))
        actual=json.loads(actual_raw)
        c.need(actual['status']=='PASS_EXACT_NATIVE_ALIAS_VIEW_AND_LIFETIME'
               and row['index']==case['index'] and row['label']==case['label'] and actual['case']==case,
               'exact complete original case identities')
        native=ReplayNative(directory);blobs=scenario.Tensors(c,directory,replay=True)
        value=scenario.execute_case(bound,native,case,blobs)
        for key,item in value.items():
            c.need(actual[key]==item,'independently reconstructed complete native observation: '+key)
        terminal=native.finish()
        c.need(actual['transport']==terminal and actual['actual_process']==native.proc
               and actual['frames']==len(native.boundaries)
               and actual['complete_owner_captures']==len(native.events)
               and actual['tensor_blobs']==blobs.files,'entire native result, frames, captures, process and raw Tensor blobs')
        c.need({p.name for p in (directory/'tensor-blobs').iterdir()}==
               {name.split('/')[-1] for name in blobs.files},'no omitted or extra actual Tensor bytes')
        results.append(dict(index=case['index'],label=case['label'],frames=len(native.boundaries),
            complete_owner_captures=len(native.events),complete_owner_unique_blobs=len(native.manifest),
            all_original84_word_fields_checked=True,all_original_full_graph_counts_and_pool_partition_checked=True,
            actual_full_storage_bytes_and_public_reads_replayed=True,final_release=value['after_last_release']['release']))
    c.unchanged(all_inputs);c.unchanged(bound.inputs);c.unchanged(cap['inputs'])
    c.need(not PROCESS_ATTEMPTS,'no process launch or Torch import attempted')
    out=Path(args.output).absolute();out.mkdir(parents=True,exist_ok=False)
    result=dict(schema='heptatorch.Half47.exact-lowrank-native8-pure.v5',
        status='PASS_ALL_EIGHT_FULL_NATIVE_OWNER_AND_RAW_FRAME_REPLAY',cases=results,
        complete_original_native_files=all_inputs,source_inputs=bound.inputs,capsule=cap,
        process_attempts=PROCESS_ATTEMPTS,original47_qualified=False,original239_qualified=False,
        actual_Torch_compared=False,full_transition_recomputed=False,full_process_heap_coverage_claimed=False)
    c.save(out/'report.json',result)
    print(json.dumps(dict(status=result['status'],cases=len(results),
        frames=sum(r['frames'] for r in results),complete_owner_captures=sum(r['complete_owner_captures'] for r in results),
        process_attempts=0)),flush=True)
    return 0
if __name__=='__main__':
    raise SystemExit(main())
