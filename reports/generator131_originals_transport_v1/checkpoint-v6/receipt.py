"""Losslessly retain a complete H tool result before accepting fixed text shards."""
import argparse, base64, gzip, hashlib, json, os, subprocess, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def git(b): return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def write(p,b):
    with p.open('xb') as f: f.write(b); f.flush(); os.fsync(f.fileno())
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--envelope',type=Path,required=True);p.add_argument('--ordinal',type=int,required=True);p.add_argument('--tag',required=True);p.add_argument('--index',type=int,required=True)
    a=p.parse_args();r=a.root.resolve(strict=True)
    assert a.tag in ('original96','remaining35') and a.ordinal>=0 and a.index>=0
    encoded=a.envelope.read_bytes();raw=base64.b64decode(b''.join(encoded.split()),validate=True)
    result=json.loads(raw);packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw
    name='receipt-%06d-%s-%06d.json.gz'%(a.ordinal,a.tag,a.index);path=r/'durable-receipts'/name;write(path,packed)
    metadata=dict(path='reports/generator131_originals_transport_v1/checkpoint-v6/receipts/'+name,
                  bytes=len(packed),sha256=sha(packed),git_sha=git(packed),base64=base64.b64encode(packed).decode(),
                  returned_tool_json_bytes=len(raw),returned_tool_json_sha256=sha(raw),tag=a.tag,index=a.index,
                  tool_error=result.get('isError',False),qualified=False)
    if result.get('isError',False):
        metadata['acceptance']='TOOL_ERROR_NO_PREFIX_ADVANCE'
    else:
        texts=[v['text'] for v in result['content'] if v['type']=='text']
        assert len(texts)==1
        data=texts[0].encode();parsed=json.loads(data)
        assert parsed['files'] and all('/'+a.tag+'/' in row['path'] for row in parsed['files'])
        response=r/'responses'/('receipt-%06d.json'%a.ordinal);write(response,data)
        command=[sys.executable,'-I','-S','-B',str(r/'accept_text_batch.py'),'--root',str(r),'--response',str(response)]
        process=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
        write(r/'durable-receipts'/(name+'.accept.stdout'),process.stdout)
        write(r/'durable-receipts'/(name+'.accept.stderr'),process.stderr)
        metadata['accept_exit_code']=process.returncode
        metadata['accept_stdout_sha256']=sha(process.stdout);metadata['accept_stderr_sha256']=sha(process.stderr)
        if process.returncode==0:
            value=json.loads(process.stdout)
            assert value['tag']==a.tag and value['next_text_shard']==a.index+len(parsed['files'])
            metadata['acceptance']='PASS_FIXED_COMPLETE_SHARDS'
            metadata['accepted']=value
        else:
            metadata['acceptance']='FAIL_FIXED_SHARD_ADMISSION'
    print(json.dumps(metadata))
if __name__=='__main__':main()

