#!/usr/bin/env python3
"""Recover all original source/review bodies; preserve historical reports as immutable text."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path,PurePosixPath
INDEX_PIN={"bytes": 88429, "git_blob_sha1": "10a8fe4bc9d00af38d26f538137869fc14902bc5", "sha256": "f92da070e0b857b45f8e35f78ea905b21f6ca6fb99ea2b2d378dfb2571bdbdd7"}
def need(ok,message):
    if not ok:raise AssertionError(message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
        git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def unique(pairs):
    r={}
    for k,v in pairs:
        need(k not in r,('duplicate key',k));r[k]=v
    return r
def whole(path,expected):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),('ordinary original carrier',str(path)))
    sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    with path.open('rb') as f:
        need(sig(os.fstat(f.fileno()))==sig(a),'same descriptor');b=f.read()
        need(sig(os.fstat(f.fileno()))==sig(a),'full descriptor stable')
    need(sig(path.lstat())==sig(a) and pin(b)==expected,('whole original carrier',str(path)))
    return b
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--parts',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    directory=args.parts.resolve(strict=True)
    raw_index=whole(directory/'index.json',INDEX_PIN);index=json.loads(raw_index,object_pairs_hook=unique)
    need(index['schema']=='heptatorch.main2352.native20.complete-source-carriers.v1'
         and index['codec']=='base64-of-zlib' and index['file_count']==268,'fixed complete package')
    parts=[];offset=0
    for row in index['parts']:
        name=row['path'];need(PurePosixPath(name).name==name and row['offset']==offset,'exact ordered carrier offset')
        b=whole(directory/name,{k:row[k] for k in ('bytes','sha256','git_blob_sha1')})
        parts.append(b);offset+=len(b)
    encoded=b''.join(parts);need(pin(encoded)==index['encoded'],'whole encoded payload')
    compressed=base64.b64decode(encoded,validate=True);need(pin(compressed)==index['compressed'],'whole compressed payload')
    decoder=zlib.decompressobj()
    payload=decoder.decompress(compressed,index['payload']['bytes']+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
         and pin(payload)==index['payload'],'whole bounded original payload through EOF')
    obj=json.loads(payload.decode('utf-8'),object_pairs_hook=unique)
    need(obj['schema']=='heptatorch.main2352.native20.complete-review-recovery.v1'
         and obj['original_physical_records_are_historical_and_not_rebound_by_restore'] is True
         and set(obj['files'])==set(index['files']) and len(obj['files'])==268,'whole original file population')
    output=Path(os.path.abspath(args.output))
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True)==output.parent,'fresh canonical destination')
    output.mkdir(mode=0o700,exist_ok=False);records={};total=0
    for name,item in sorted(obj['files'].items()):
        relative=PurePosixPath(name)
        need(not relative.is_absolute() and '..' not in relative.parts and str(relative)==name,'safe exact source member')
        b=item['text'].encode('utf-8');expected=index['files'][name]
        need(set(item)=={'text','pin','mode'} and pin(b)==item['pin']==expected['pin']
             and item['mode']==expected['mode'] and item['mode'] in (0o600,0o644),'entire member identity and mode')
        path=output.joinpath(*relative.parts);path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        need(path.parent.resolve(strict=True)==path.parent and path.is_relative_to(output),'contained canonical output')
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_CLOEXEC|os.O_NOFOLLOW,item['mode'])
        with os.fdopen(fd,'wb') as f:os.fchmod(f.fileno(),item['mode']);f.write(b);f.flush()
        need(whole(path,item['pin'])==b and stat.S_IMODE(path.stat().st_mode)==item['mode'],'full exclusive restored member readback')
        records[name]=expected;total+=len(b)
    need(total==index['file_payload_bytes'],'complete original member byte sum')
    result=dict(schema='heptatorch.main2352.native20.complete-source-assembly-result.v1',
        status='PASS_ALL268_COMPLETE_ORIGINAL_BODIES',index=INDEX_PIN,payload=index['payload'],
        restored_files=268,restored_payload_bytes=total,all_records=records,
        historical_metadata_text_preserved=True,new_physical_identity_not_historical=True,
        no_original_product_rerun=True,no_native_Torch_or_compiler_executed=True)
    result_raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with (output/'assembly-result.json').open('xb') as f:f.write(result_raw)
    print(json.dumps(dict(status=result['status'],result=pin(result_raw),files=268,payload_bytes=total),sort_keys=True))
if __name__=='__main__':main()
