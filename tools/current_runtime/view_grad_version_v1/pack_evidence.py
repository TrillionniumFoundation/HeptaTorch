#!/usr/bin/env python3
"""Freeze complete native transport records and independently verify the archive."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile


def sha(raw):return hashlib.sha256(raw).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('first-cold','replay','matrix','protocol','softmax','bindings','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=False)
    records={}
    def add(name,path):
        assert path.is_file() and not path.is_symlink(),path
        raw=path.read_bytes();assert name not in records,name
        records[name]=(raw,{'bytes':len(raw),'sha256':sha(raw)})
    reports={name:json.loads(getattr(args,name).joinpath('report.json').read_bytes()) for name in ('matrix','protocol','softmax')}
    expected=(140,36,12)
    for (name,report),count in zip(reports.items(),expected):
        assert report['status']=='PASS' and report['passed']==count
        for path in sorted(getattr(args,name).rglob('*')):
            if path.is_file():add(name+'/'+str(path.relative_to(getattr(args,name))),path)
    home=Path(__file__).resolve().parent
    first=json.loads((args.first_cold/'build.json').read_bytes())
    replay=json.loads((args.replay/'cold/build.json').read_bytes())
    wrapper=json.loads((args.replay/'report.json').read_bytes())
    assert wrapper['status']=='PASS_VIEW_FAMILY_COLD_BUILD'
    assert first['status']==replay['status']=='PASS_NATIVE_BUILD_ONLY'
    assert all(report['binary_sha256']==first['native_sha256'] for report in reports.values())
    assert first['native_sha256']==replay['native_sha256']==sha((args.first_cold/'heptatorch').read_bytes())
    assert first['units']==replay['units'] and first['limits']==replay['limits'] and len(first['limits'])==14
    for key in ('source_sha256','manifest_sha256','compiler_sha256','linker_sha256','stack'):
        assert first[key]==replay[key]
    assert not first['objects_reused'] and not replay['objects_reused']
    for label,directory in [('first-cold',args.first_cold),('replay-cold',args.replay/'cold')]:
        for path in sorted(directory.iterdir()):
            if path.suffix in ('.json','.stderr'):add('build/'+label+'/'+path.name,path)
    for path in sorted(args.replay.iterdir()):
        if path.is_file() and path.suffix in ('.json','.stdout','.stderr'):
            add('build/replay/'+path.name,path)
    for directory in ('candidate','relocations'):
        for path in sorted((args.replay/directory).glob('*.json')):
            add('build/'+directory+'/'+path.name,path)
    for path in sorted(args.bindings.rglob('*.py')):
        add('client/'+str(path.relative_to(args.bindings)),path)
    for path in sorted(home.glob('*.py')):add('capsule/'+path.name,path)
    for name in ('bindings.patch','expected-products.json'):add('capsule/'+name,home/name)
    for path in sorted((home/'functions').glob('*.hepta')):add('capsule/functions/'+path.name,path)
    for path,expected_hash in reports['matrix']['pins'].items():
        assert sha(Path(path).read_bytes())==expected_hash,path
    assert reports['protocol']['runner_sha256']==sha((home/'test_protocol.py').read_bytes())
    assert reports['softmax']['adapter_sha256']==sha((home/'test_softmax.py').read_bytes())
    archive=args.output/'execution-records.tar.gz'
    with archive.open('wb') as out:
        with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0) as zipped:
            with tarfile.open(fileobj=zipped,mode='w') as tar:
                for name,(raw,_) in sorted(records.items()):
                    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.mtime=0
                    tar.addfile(info,io.BytesIO(raw))
    seen={}
    with tarfile.open(archive,'r:gz') as tar:
        for member in tar:
            assert member.isfile() and member.name not in seen
            raw=tar.extractfile(member).read();seen[member.name]={'bytes':len(raw),'sha256':sha(raw)}
    index={name:record for name,(_,record) in records.items()};assert seen==index
    manifest={'schema':'heptatorch.view-family-records.v1','archive_sha256':sha(archive.read_bytes()),
              'archive_bytes':archive.stat().st_size,'files':len(index),
              'logical_bytes':sum(value['bytes'] for value in index.values()),'entries':index,
              'independent_readback_verified':True}
    (args.output/'records.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    for name,report in reports.items():
        (args.output/(name+'.json')).write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    qualification={'schema':'heptatorch.view-family-qualification.v1','status':'PASS',
                   'native_sha256':first['native_sha256'],'source_sha256':first['source_sha256'],
                   'functions':first['functions'],'units':len(first['units']),
                   'independent_cold_builds':2,'identical_objects':len(first['units']),
                   'limits':first['limits'],'actual_external_calls':wrapper['actual_elf_external_calls'],
                   'external_call_headroom':wrapper['external_call_headroom'],
                   'matrix_cases':reports['matrix']['passed'],'protocol_controls':reports['protocol']['passed'],
                   'original_softmax_cases':reports['softmax']['passed'],
                   'complete_frames':sum(report['frames'] for report in reports.values()),
                   'all_inputs_unchanged':True,'archive_readback_verified':True,
                   'full_pytorch_rewrite_complete':False,'default_runtime_changed':False}
    (args.output/'qualification.json').write_text(json.dumps(qualification,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:qualification[key] for key in ('status','native_sha256','complete_frames')}
                     | {key:manifest[key] for key in ('files','logical_bytes','archive_bytes')}))


if __name__=='__main__':main()
