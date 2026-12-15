#!/usr/bin/env python3
"""Exact original Git-carrier restoration; stdlib data reader only."""
import argparse, base64, hashlib, io, json, os, stat, sys, tarfile, traceback, urllib.request, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
parser=argparse.ArgumentParser(description="Restore only exact retained original official bytes; never execute Torch or native")
parser.add_argument("--output",type=Path,required=True)
ARGS=parser.parse_args()
ROOT=ARGS.output.absolute()
MANIFEST_RAW=(Path(__file__).resolve().parent/"original-zip-carriers.json").read_bytes().decode("utf-8")
EXPECTED_MANIFEST="61c3602e60c8ce9ae8f7038575493c4b10df34e51bb6c522624a82eadad6ce16"
def fact(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def save(path,value):
    with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def fetch_part(index,item):
    directory=ROOT/"http"/("%03d"%index);directory.mkdir(parents=True,exist_ok=False)
    save(directory/"expected.json",item)
    url="https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/blobs/"+item["git_blob_sha1"]
    request=urllib.request.Request(url,headers={"Accept":"application/vnd.github+json","User-Agent":"HeptaTorch-original-carriers-explicit-json","X-GitHub-Api-Version":"2022-11-28"})
    try:
        try:response=urllib.request.urlopen(request,timeout=90)
        except urllib.error.HTTPError as response:
            save(directory/"headers.json",dict(status=response.code,headers=list(response.headers.items()),url=url))
            (directory/"response.body").write_bytes(response.read(item["bytes"]*2+65537))
            raise
        with response:
            save(directory/"headers.json",dict(status=response.status,headers=list(response.headers.items()),url=url))
            count=0
            with (directory/"response.body").open("xb") as stream:
                while True:
                    block=response.read(min(65536,item["bytes"]*2+65537-count))
                    if not block:break
                    stream.write(block);count+=len(block)
                    if count>=item["bytes"]*2+65537:raise AssertionError("bounded JSON body exceeded")
                stream.flush();os.fsync(stream.fileno())
            status=response.status
        body=(directory/"response.body").read_bytes()
        save(directory/"body-identity.json",fact(body))
        document=json.loads(body)
        save(directory/"json-metadata.json",{k:v for k,v in document.items() if k!="content"})
        assert isinstance(document,dict) and document["encoding"]=="base64" and isinstance(document["content"],str)
        compact="".join(document["content"].split());data=base64.b64decode(compact,validate=True)
        with (directory/"decoded.bin").open("xb") as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
        actual=fact(data)
        comparison={k:dict(expected=item[k],actual=actual[k],equal=item[k]==actual[k]) for k in ("bytes","sha256","git_blob_sha1")}
        save(directory/"actual-identities.json",dict(actual=actual,comparison=comparison,http_status=status,response=fact(body),json_sha=document.get("sha"),json_size=document.get("size")))
        assert status==200 and document["sha"]==item["git_blob_sha1"] and type(document["size"]) is int and document["size"]==item["bytes"]
        assert base64.b64encode(data).decode()==compact and all(x["equal"] for x in comparison.values())
        assert (directory/"decoded.bin").read_bytes()==data
        print(json.dumps(dict(stage="retained-carrier",index=index,**actual),sort_keys=True),flush=True)
        return data,dict(path=item["path"],offset=item["offset"],http_directory=str(directory),request_count=1,**actual)
    except BaseException:
        save(directory/"failure.json",dict(traceback=traceback.format_exc(),original_response_saved=(directory/"response.body").exists()))
        raise
ROOT.mkdir(mode=0o700,exist_ok=False)
progress=[]
try:
    assert hashlib.sha256(MANIFEST_RAW.encode()).hexdigest()==EXPECTED_MANIFEST
    (ROOT/"original-zip-carriers.json").write_bytes(MANIFEST_RAW.encode())
    manifest=json.loads(MANIFEST_RAW)
    parts=[None]*7
    errors=[]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(fetch_part,index,item):index for index,item in enumerate(manifest["parts"])}
        for future in as_completed(futures):
            index=futures[future]
            try:
                parts[index],entry=future.result();progress.append(entry)
            except BaseException:
                errors.append(dict(index=index,traceback=traceback.format_exc()))
    save(ROOT/"request-completion.json",dict(requested_indices=list(range(7)),completed=progress,errors=errors,original_capture_rerun=False))
    assert not errors and all(isinstance(x,bytes) for x in parts)
    progress.sort(key=lambda x:x["offset"])
    whole=b''.join(parts);del parts
    assert all(fact(whole)[k]==manifest['original_zip'][k] for k in ('bytes','sha256','git_blob_sha1'))
    with (ROOT/'original.zip').open('xb') as f:f.write(whole)
    zipped={}
    with zipfile.ZipFile(io.BytesIO(whole)) as z:
        assert set(z.namelist())=={'compact-reference.tar.gz','archive-report.json'} and len(z.infolist())==2
        for member in z.infolist():
            raw=z.read(member);zipped[member.filename]=raw
            target=ROOT/'zip'/member.filename;target.parent.mkdir(exist_ok=True)
            with target.open('xb') as f:f.write(raw)
    entries=[];files={};seen=set();regular=total=0
    destination=ROOT/'compact';destination.mkdir()
    with tarfile.open(fileobj=io.BytesIO(zipped['compact-reference.tar.gz']),mode='r:gz') as archive:
        for member in archive:
            path=Path(member.name)
            assert not path.is_absolute() and '..' not in path.parts and 'fault_fixture' not in member.name and member.name not in seen
            seen.add(member.name)
            target=destination/path;target.parent.mkdir(parents=True,exist_ok=True)
            entry=dict(name=member.name,type=member.type.decode(),mode=member.mode,size=member.size,linkname=member.linkname)
            if member.isdir():target.mkdir(exist_ok=True)
            elif member.isfile():
                raw=archive.extractfile(member).read();assert len(raw)==member.size
                with target.open('xb') as f:f.write(raw)
                target.chmod(member.mode)
                assert target.read_bytes()==raw and target.stat().st_nlink==1
                entry.update(fact(raw));files[member.name]=dict(**fact(raw),mode=member.mode)
                regular+=1;total+=len(raw)
            elif member.issym():entry['recorded_not_created']=True
            else:raise AssertionError(('unsupported original archive member',member.name))
            entries.append(entry)
    census=json.loads((destination/'input-census.json').read_bytes());declared=census['entries']
    assert seen=={'input-census.json'}|{'payload/'+name for name in declared}
    assert (len(entries),regular,total)==(218,167,82108616)
    assert (len(declared),sum(x['kind']=='file' for x in declared.values()),sum(x['bytes'] for x in declared.values() if x['kind']=='file'))==(217,166,60183691)
    for name,item in declared.items():
        if item['kind']=='file':
            got=files['payload/'+name]
            assert all(got[k]==item[k] for k in ('bytes','sha256','mode'))
    comparison=destination/'payload/reference-comparison.json'
    assert fact(comparison.read_bytes())['sha256']=='fd52e56d0618f0f392156112c62b3944dcc2f7af51a2b26066cb6721e65d8538'
    assert json.loads(comparison.read_bytes())['status']=='FAIL_STRICT_REFERENCE_COMPARISON'
    report=dict(schema='heptatorch.select60003.immutable-original-archive-restoration.v1',status='PASS_EXACT_ORIGINAL_ZIP_AND_EVERY_REGULAR_MEMBER_RESTORED',root=str(ROOT),
        original_zip=fact(whole),carrier_manifest_sha256=EXPECTED_MANIFEST,carriers=progress,zip_members={k:fact(v) for k,v in zipped.items()},
        entries=entries,regular_files=regular,regular_bytes=total,all_original_regular_bytes_verified=True,
        input_census_delta_bytes=21924925,symlinks_recorded_not_created=True,native_executed=False,Torch_executed=False,old_pure_executed=False,
        strict_comparison_started=False,strict_comparison=None,original_failure_unchanged=True)
    save(ROOT/'recovery-report.json',report)
    print(json.dumps({k:report[k] for k in ('status','regular_files','regular_bytes','strict_comparison_started')},sort_keys=True),flush=True)
except BaseException:
    save(ROOT/'recovery-failure.json',dict(progress=progress,traceback=traceback.format_exc(),strict_comparison_started=False,native_executed=False,Torch_executed=False))
    raise
