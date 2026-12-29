#!/usr/bin/env python3
"""Preserve complete supplement frames and actual aborted-session failures."""
from pathlib import Path
import argparse
import gzip
import importlib.util
import json
import struct


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def failed_trace(page,trace,native):
    terminal=json.loads((trace/'transport.json').read_bytes())
    assert terminal['process_stopped'] and terminal['exit_code']==-15
    assert terminal['clean_eof'] is False and terminal['binary_after'] is None
    assert terminal['binary_before']==native
    assert terminal['attempted_frames']==terminal['completed_frames']
    raw=(trace/'frames.jsonl').read_bytes()
    assert page.pin(raw)==terminal['frames.jsonl']
    events=[json.loads(line) for line in raw.splitlines()]
    assert len(events)==terminal['completed_frames']
    for label,magic in [('request',b'HTOWNR01'),('response',b'HTOWNS01')]:
        raw=(trace/(label+'s.frames.bin')).read_bytes()
        assert page.pin(raw)==terminal[label+'s.frames.bin']
        offset=0
        for ordinal,event in enumerate(events,1):
            assert event['frame']==ordinal
            envelope,size=struct.unpack_from('<8sQ',raw,offset)
            assert envelope==magic and 32<=size<=1048576
            end=offset+16+size
            assert end<=len(raw) and page.pin(raw[offset:end])==event[label]
            if label=='response':
                assert struct.unpack_from('<Q',raw,offset+40)[0]==event['status']
            offset=end
        assert offset==len(raw)
    return terminal


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('repo','root','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args()
    repo,root,out=args.repo,args.root,args.output
    out.mkdir(parents=True,exist_ok=True)
    page=load('supplement_page',repo/'tests/page_cursor_native_r53_v1/run.py')
    archive=load('supplement_archive',repo/'tests/page_cursor_native_r53_v1/evidence/ARCHIVE_CONTROLLER.py')
    runs,terminals=[],[]
    frames=0
    for kind in ['shared','grad-clear']:
        for role in ['canonical-client14','client14']:
            directory=root/(kind+'-'+role)
            report_name='report.json' if kind=='shared' else 'REPORT.json'
            report=json.loads((directory/report_name).read_bytes())
            assert report['passed']==4 and report['total']==(4 if kind=='shared' else 6)
            failed=[]
            for row in report['cases']:
                case=row['case']['name'] if kind=='shared' else row['case']
                trace=directory/case if kind=='shared' else directory/case/'capture'
                terminal=json.loads((trace/'transport.json').read_bytes())
                if row['status']=='PASS':
                    streams=page.frames(trace,report['native'])
                    frames+=streams['frame_count']
                    if kind=='grad-clear':
                        assert row['native_audit'] and row['gradient_is_None']
                        assert row['clear_error'] is None
                else:
                    assert row['error']['type']=='TypeError'
                    assert row['error']['message']=='only floating-point tensors can require gradients'
                    failed_trace(page,trace,report['native'])
                    frames+=terminal['completed_frames']
                    failed.append({'case':case,'error':row['error'],'exit_code':-15,'clean_eof':False})
                terminals.append({'kind':kind,'role':role,'case':case,
                    'exit_code':terminal['exit_code'],'clean_eof':terminal['clean_eof'],
                    'completed_frames':terminal['completed_frames'],
                    'transport':page.pin((trace/'transport.json').read_bytes())})
            runs.append({'kind':kind,'role':role,'passed':report['passed'],
                         'total':report['total'],'failed':failed})
    bundle=archive.pack(root.parent,[root.name],out/'GRADIENT_SUPPLEMENTS.tar.xz')
    raw=json.dumps(bundle,sort_keys=True,indent=2).encode()+b'\n'
    compressed=gzip.compress(raw,compresslevel=9,mtime=0)
    assert gzip.decompress(compressed)==raw
    (out/'ARCHIVE_INDEX.json.gz').write_bytes(compressed)
    result={'schema':'heptatorch.integrated-gradient-supplements.readback.r53.v1',
        'status':'PASS_ARCHIVE_READBACK_WITH_RECORDED_FAILURES',
        'native_sha256':report['native']['sha256'],'case_processes':len(terminals),
        'successful_processes':16,'aborted_processes':4,'frame_pairs':frames,
        'runs':runs,'terminals':terminals,'raw_files':len(bundle['members']),
        'archive':bundle['archive'],'archive_index_json':page.pin(raw),
        'archive_index_gzip':page.pin(compressed),'remaining_failures':4,
        'full_behavior_pass':False,'full_pytorch_rewrite_complete':False}
    (out/'READBACK.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:value for key,value in result.items() if key not in ['runs','terminals']}))


if __name__=='__main__':
    main()
