#!/usr/bin/env python3
"""Restore the complete2721 source, cold products and original failure evidence."""
import argparse
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path
import stat
import tarfile


def need(value, rule):
    if not value:
        raise ValueError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def restore(package, output):
    index_raw=(package/'archive-index.json').read_bytes();index=json.loads(index_raw)
    need(index['schema']=='heptatorch.typed-clone2721.source-cold-failure-archive.v1','exact archive schema')
    chunks=[]
    for record in index['parts']:
        need(Path(record['name']).name==record['name'],'bounded complete archive part')
        raw=(package/record['name']).read_bytes()
        need(pin(raw)=={k:record[k] for k in ('bytes','sha256')},'entire ordered part bytes')
        chunks.append(raw)
    compressed=base64.b64decode(b''.join(chunks),validate=True)
    need(pin(compressed)==index['archive'],'entire compressed archive')
    decoder=lzma.LZMADecompressor();raw_tar=decoder.decompress(compressed)
    need(decoder.eof and not decoder.unused_data,'single complete XZ stream to EOF')
    output.mkdir(parents=True,exist_ok=False);(output/'originals').mkdir()
    originals={}
    with tarfile.open(fileobj=io.BytesIO(raw_tar),mode='r:') as archive:
        members=archive.getmembers();rows=index['originals']
        need([m.name for m in members]==['manifest.json']+[r['member'] for r in rows]
            and len({m.name for m in members})==len(members) and all(m.isfile() for m in members),
            'complete bounded member population and original order')
        manifest=archive.extractfile(members[0]).read()
        need(pin(manifest)==index['manifest'] and json.loads(manifest)==rows,'whole original manifest')
        for number,(member,row) in enumerate(zip(members[1:],rows)):
            need(row['member']=='originals/%06d.bin'%number and row['mode']==member.mode,
                 'bounded output path and preserved original mode')
            raw=archive.extractfile(member).read()
            need(len(raw)==member.size and pin(raw)=={k:row[k] for k in ('bytes','sha256')},'every full original extent and SHA')
            path=output/row['member'];path.write_bytes(raw);path.chmod(row['mode'])
            need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==row['mode'],'whole restored bytes and mode')
            originals[row['original_path']]=dict(path=str(path),mode=row['mode'],**pin(raw))
    def read(path):
        need(path in originals,'complete original named evidence present')
        return Path(originals[path]['path']).read_bytes()
    roles=index['roles'];build=json.loads(read(roles['build']));reader=json.loads(read(roles['reader']))
    need(build['functions']==2721 and build['source']['sha256']==index['source_sha256']
        and build['native_sha256']==index['native_sha256'] and build['complete_products_identical']
        and build['paired_artifacts']==166,'exact actual2721 paired cold build')
    need(reader['source_inverse_regenerated'] and reader['source_sha256']==index['source_sha256']
        and reader['native_sha256']==index['native_sha256']
        and reader['counts']==dict(native_products=332,native_processes=108,coordinator_processes=4),
        'complete independent2721 source and cold-product reader original')
    for role,expected in [('source',index['source_sha256']),('binary',index['native_sha256'])]:
        need(pin(read(roles[role]))['sha256']==expected,'every original source or executable byte restored')
    for result in build['builds'].values():
        folder=Path(result['path'])
        for relative,expected in result['artifacts'].items():
            need(pin(read(str(folder/relative)))==expected,'all166 products from each actual cold build restored')
    failed=json.loads(read(roles['failed_native']))
    need(failed['status']=='FAIL_TYPED_CLONE2721_NORMAL4_NATIVE' and len(failed['failures'])==len(failed['sessions'])==4
        and not failed['rows'] and failed['source']==index['source_sha256'] and failed['native']==index['native_sha256'],
        'all four original2721 native failures preserved without relabeling')
    for failure,session in zip(failed['failures'],failed['sessions']):
        need(len(failure['observed'])==3 and not failure['differences']
            and all(not row['differences'] for row in failure['observed'])
            and session['exit_code']==0 and session['frames']==6 and session['owner_observations']==3,
            'all actual forward agreements and failed backward terminals remain intact')
    actual=json.loads(read(roles['actual']))
    need(actual['status']=='PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_CLONE_LIFECYCLE'
        and actual['private_before']==actual['private_after']
        and actual['actual_reference']['counts']['cases']==4,'all four complete fixed actual references')
    for root,expected in index['trees'].items():
        actual_tree={path[len(root)+1:]:{k:row[k] for k in ('bytes','sha256','mode')}
                     for path,row in originals.items() if path.startswith(root+'/')}
        need(actual_tree==expected,'every original source/capture tree restored completely')
    need(len(originals)==index['complete_original_files']
        and sum(row['bytes'] for row in originals.values())==index['complete_original_bytes'],'entire restored original census')
    result=dict(status='PASS_COMPLETE_TYPED_CLONE2721_SOURCE_COLD_AND_FAILURE_BYTES_RESTORED',
        originals=originals,complete_original_files=len(originals),complete_original_bytes=index['complete_original_bytes'],
        archive=index['archive'],index=pin(index_raw),source_sha256=index['source_sha256'],native_sha256=index['native_sha256'],
        complete_mode_restoration=True,actual_cases=4,native_failures=4,native_numeric_qualified=False,
        current_native_executed=False,current_torch_executed=False,parent_qualification_transferred=False)
    (output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    return result


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--package',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();result=restore(args.package,args.output)
    print(json.dumps({k:result[k] for k in ('status','complete_original_files','complete_original_bytes')},sort_keys=True))


if __name__=='__main__':
    main()
