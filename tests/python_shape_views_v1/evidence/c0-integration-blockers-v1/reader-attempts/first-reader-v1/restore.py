"""Restore every original and validate every recorded native frame; execute no native code."""
from pathlib import Path, PurePosixPath
import argparse, base64, gzip, hashlib, io, json, os, struct, tarfile
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--index-sha256',required=True)
    args=parser.parse_args();root=Path(__file__).resolve().parent
    raw=(root/'originals-index.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==args.index_sha256
    index=json.loads(raw);parts=[]
    for part in index['parts']:
        raw=(root/part['path']).read_bytes();assert pin(raw)=={k:part[k]for k in('bytes','sha256')}and raw.endswith(b'\n')
        parts.append(base64.b64decode(raw[:-1],validate=True))
    archive=b''.join(parts);assert pin(archive)==index['archive']
    expanded=gzip.decompress(archive)
    args.output.mkdir(parents=True,exist_ok=False)
    expected={r['path']:r for r in index['files']};assert len(expected)==index['file_count']
    seen=set()
    with tarfile.open(fileobj=io.BytesIO(expanded),mode='r:')as tar:
        for member in tar:
            name=PurePosixPath(member.name)
            assert not name.is_absolute()and'..'not in name.parts and member.isfile()
            assert member.name in expected and member.name not in seen
            r=expected[member.name];assert member.mode==r['mode']and member.size==r['bytes']
            raw=tar.extractfile(member).read();assert pin(raw)=={k:r[k]for k in('bytes','sha256')}
            target=args.output/member.name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb')as stream:stream.write(raw)
            os.chmod(target,r['mode']);assert pin(target.read_bytes())=={k:r[k]for k in('bytes','sha256')}
            assert target.stat().st_mode&0o7777==r['mode'];seen.add(member.name)
    assert seen==set(expected)
    frames=processes=refusals=0
    for name in sorted(expected):
        if not name.endswith('/transport.json'):continue
        directory=(args.output/name).parent;terminal=json.loads((args.output/name).read_text())
        assert terminal['clean_eof']and terminal['process_stopped']and terminal['exit_code']==0 and not terminal['cleanup_errors']
        assert terminal['binary_before']==terminal['binary_after']
        assert terminal['binary_before']['sha256']=='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'
        assert not(directory/'stderr.bin').read_bytes()and not(directory/'stdout-after-responses.bin').read_bytes()
        records=[json.loads(s)for s in(directory/'frames.jsonl').read_text().splitlines()]
        assert len(records)==terminal['completed_frames']
        requests=(directory/'requests.frames.bin').read_bytes();responses=(directory/'responses.frames.bin').read_bytes();rat=sat=0
        for i,record in enumerate(records,1):
            assert record['frame']==i
            rn,sn=record['request']['bytes'],record['response']['bytes'];request=requests[rat:rat+rn];response=responses[sat:sat+sn];rat+=rn;sat+=sn
            assert pin(request)==record['request']and pin(response)==record['response']
            for item in(request,response):
                assert len(item)>=48 and item[:8]==b'HTOWNS01'and struct.unpack_from('<Q',item,8)[0]+16==len(item)
            request=request[16:];response=response[16:]
            magic,count,size,flags=struct.unpack_from('<8s3Q',request)
            assert magic in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066')and size==len(request)
            assert 32+64*count<=len(request)
            magic,version,returned,status=struct.unpack_from('<8s3Q',response)
            assert magic==b'HTORSP03'and version==3 and status==record['status']
            if status:
                assert returned==0 and len(response)==32;refusals+=1
            else:
                assert returned==count;at=32
                for j in range(returned):
                    assert at+32<=len(response)
                    opcode,error,value,length=struct.unpack_from('<4Q',response,at);at+=32
                    assert error==0 and opcode==struct.unpack_from('<Q',request,32+64*j)[0]and length<=len(response)-at
                    at+=length
                assert at==len(response)
            frames+=1
        assert rat==len(requests)and sat==len(responses);processes+=1
    observed=[]
    for version in(1,2):
        report=json.loads((args.output/'shape-views'/('public-actual-v'+str(version))/'actual/report.json').read_text())
        assert report['status']=='FAIL'and report['total']==68 and report['passed']==(47 if version==1 else 53)
        observed.append(dict(version=version,status=report['status'],passed=report['passed'],total=report['total']))
    result=dict(status='PASS_COMPLETE_ORIGINAL_CUSTODY_AND_FRAME_READBACK',original_files=len(seen),
                original_bytes=index['original_bytes'],frames=frames,processes=processes,refusals=refusals,
                feature_results=observed,no_native_or_Torch_executed=True,full_pytorch_rewrite_complete=False)
    (args.output.parent/(args.output.name+'-readback.json')).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps(result,sort_keys=True))
if __name__=='__main__':main()
