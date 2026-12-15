#!/usr/bin/env python3
"""Restore complete immutable inputs for source-only checks, using normal public Git blob GETs."""
from pathlib import Path
import argparse, base64, concurrent.futures, hashlib, json, urllib.request

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def need(ok,message):
    if not ok: raise AssertionError(message)

def main():
    p=argparse.ArgumentParser()
    for n in ('inputs','generated','formal-repository','output','evidence'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();need(not a.output.exists() and not a.evidence.exists(),'fresh complete source restore')
    a.output.mkdir();a.evidence.mkdir()
    data=json.loads(a.inputs.read_bytes());production=json.loads((a.generated/'complete-source-files.json').read_bytes())
    lock=json.loads(production['tools/ci/typed_saved_adleaf60001_main2296_native_v1/source-lock.json'])
    expected=dict(lock['files'])
    for path,text in production.items():
        if path in expected:need(expected[path]==pin(text.encode()),('same new source',path))
        expected[path]=pin(text.encode())
    official={('.github/workflows/typed-saved-adleaf228-reference.yml' if k=='workflow.yml' else 'tools/ci/typed_saved_adleaf228_reference_v1/'+k):v['text'] for k,v in data['official'].items()}
    rows={};missing=[]
    def write(relative,raw,origin):
        need(pin(raw)==expected[relative],('whole immutable source',relative))
        dst=a.output/relative;dst.parent.mkdir(parents=True,exist_ok=True)
        with dst.open('xb')as f:f.write(raw)
        dst.chmod(0o644);need(dst.read_bytes()==raw and dst.stat().st_nlink==1,'exact independent restored source')
        return dict(path=relative,**pin(raw),origin=origin)
    for path in sorted(expected):
        if path in production:rows[path]=write(path,production[path].encode(),'complete generated source')
        elif (a.formal_repository/path).is_file():rows[path]=write(path,(a.formal_repository/path).read_bytes(),'frozen formal source-only checkout')
        elif path in official:rows[path]=write(path,official[path].encode(),'complete unchanged official9 source')
        else:missing.append(path)
    def fetch(relative):
        sha=expected[relative]['git_blob_sha1']
        url='https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs/'+sha+'?readback=main2296-native20-source-'+sha
        request=urllib.request.Request(url,headers={'Accept':'application/vnd.github+json','User-Agent':'HeptaTorch-source-readback'})
        try:
            with urllib.request.urlopen(request,timeout=90)as r:
                raw=r.read(8*1024*1024+1);status=r.status;headers=dict(r.headers)
            need(len(raw)<=8*1024*1024,'bounded public blob JSON')
            (a.evidence/(sha+'.response.json')).write_bytes(raw)
            (a.evidence/(sha+'.request.json')).write_text(json.dumps(dict(method='GET',url=url,status=status,headers=headers,authorization_used=False),sort_keys=True,indent=2)+'\n')
            obj=json.loads(raw);need(obj['sha']==sha and obj['encoding']=='base64','actual full Git blob response')
            body=base64.b64decode(obj['content'],validate=False)
            need(obj['size']==len(body),'complete Git body')
            return relative,write(relative,body,'public immutable Git blob GET')
        except BaseException as error:
            (a.evidence/(sha+'.error.json')).write_text(json.dumps(dict(method='GET',url=url,type=type(error).__name__,message=str(error),not_retried=True),sort_keys=True,indent=2)+'\n')
            raise
    with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
        for path,row in pool.map(fetch,missing):rows[path]=row
    need(set(rows)==set(expected),'all complete required inputs restored')
    result=dict(status='PASS_COMPLETE_SOURCE_ONLY_RESTORATION',files=rows,count=len(rows),bytes=sum(v['bytes']for v in rows.values()),public_GET_count=len(missing),native_executed=False,Torch_executed=False)
    (a.evidence/'result.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k!='files'},sort_keys=True))

if __name__=='__main__':main()
