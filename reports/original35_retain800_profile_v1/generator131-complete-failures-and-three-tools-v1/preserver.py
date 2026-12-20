#!/usr/bin/env python3
"""Retain complete failed source assemblies without running either original job."""
import hashlib,io,json,os,pathlib,stat,tarfile,types
P=pathlib.Path
OUTPUT=P('/var/tmp/HeptaTorch-original-generator131-preserved-failures-and-tools-v2')
VERSIONS=(('v1','1a290fb62f4-774e-a696',457705,'54be1a9cfe147a6a14dbccd32592ec1947cc5bea45dbd1bc79ed5850b3003a7f'),('v2','1a2910238c7-774e-a6d1',500156,'b125547cc15b93364dab8135e85d10b67d39340081eaa13952376bda90113f8d'))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def stable(path):
    assert path.resolve(strict=True)==path and not path.is_symlink()
    before=path.stat();raw=path.read_bytes();after=path.stat()
    keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    assert stat.S_ISREG(before.st_mode) and all(getattr(before,k)==getattr(after,k)for k in keys)
    return raw,dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode),physical={k:getattr(before,k)for k in keys})
def main():
    assert __debug__ and not OUTPUT.exists();OUTPUT.mkdir()
    records=[];sources={};metadata={}
    def member(name,path):
        raw,row=stable(path);assert name not in sources
        sources[name]=raw;records.append(dict(path=name,original_path=str(path),**row));return raw
    tool_root=P('/var/tmp/HeptaTorch-original-generator131-current3632-separate-tools-v1')
    helper_path=tool_root/'repository/tools/current_runtime/generator131_full35_tools_v1/common.py'
    helper_raw=helper_path.read_bytes()
    assert sha(helper_raw)=='5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4'
    helper=types.ModuleType('independent_current3632_tool_readback');helper.__file__=str(helper_path)
    exec(compile(helper_raw,str(helper_path),'exec',dont_inherit=True,optimize=0),helper.__dict__)
    tool_check=helper.readback(tool_root/'build-v1','0aa76551646122a3a9cdf46e8cc66cf794a24e0fa3f0f093b54299c1dabb699b')
    assert tool_check['status']=='PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES'
    (OUTPUT/'tool-readback.json').write_text(json.dumps(tool_check,sort_keys=True,indent=2)+'\n')
    member('independent-tool-readback.json',OUTPUT/'tool-readback.json')
    for version,job,size,digest in VERSIONS:
        root=P('/var/tmp/HeptaTorch-original-generator131-owner-source-restoration-'+version)
        m=member(version+'/publication-manifest.json',root/'publication-manifest.json')
        manifest=json.loads(m)
        for row in manifest['files']:
            path=P(row['path']);assert not path.is_absolute() and '..'not in path.parts
            raw=member(version+'/package/'+row['path'],root/'package'/row['path'])
            assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
        report=member(version+'/assembly/report.json',root/'assembly-v1/report.json')
        assert len(report)==size and sha(report)==digest and json.loads(report)['status']=='FAIL'
        for leaf in ('source-check.json','copy-index.json'):
            member(version+'/assembly/'+leaf,root/'assembly-v1'/leaf)
        if version=='v2':member(version+'/assembly/qualifier-source-proof.json',root/'assembly-v1/qualifier-source-proof.json')
        member(version+'/launch-input.json',root/'launch-input.json')
        jd=P.home()/'.local/state/hepta-runtime-mac-worker/jobs'/job
        for leaf in ('request.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','stdin.bin'):
            member(version+'/job/'+leaf,jd/leaf)
        request=json.loads(sources[version+'/job/request.json']);exit_record=json.loads(sources[version+'/job/exit.json'])
        assert request['job_id']==job and exit_record['exit_code']==1 and exit_record['timed_out']is False
        metadata[version]=dict(job_id=job,report_sha256=digest,report_bytes=size,request_digest=request['request_digest'])
    reference_root=P('/var/tmp/HeptaTorch-original-generator131-owner-source-restoration-v2/assembly-v1/references')
    for path in sorted(reference_root.rglob('*')):
        assert not path.is_symlink()
        if path.is_file():member('v2/references/'+path.relative_to(reference_root).as_posix(),path)
    for path in sorted(tool_root.rglob('*')):
        assert not path.is_symlink()
        if path.is_file():member('new-tools/'+path.relative_to(tool_root).as_posix(),path)
    tool_job=P.home()/'.local/state/hepta-runtime-mac-worker/jobs/1a291117738-774e-a77e'
    for leaf in ('request.json','started.json','child.json','exit.json','exit.witness.json','stdout.log','stderr.log','stdin.bin'):
        member('new-tool-job/'+leaf,tool_job/leaf)
    archive=OUTPUT/'complete-failures.tar.xz'
    with tarfile.open(archive,'w:xz',format=tarfile.PAX_FORMAT,preset=6)as tar:
        for row in records:
            item=tarfile.TarInfo(row['path']);item.size=row['bytes'];item.mode=row['mode'];item.mtime=0
            tar.addfile(item,io.BytesIO(sources[row['path']]))
    with tarfile.open(archive,'r:xz')as tar:
        members=tar.getmembers();assert len(members)==len(records)
        for item,row in zip(members,records):
            assert item.name==row['path']and item.isfile()and item.size==row['bytes']and item.mode==row['mode']
            assert tar.extractfile(item).read()==sources[row['path']]
    for row in records:
        raw,now=stable(P(row['original_path']));assert now=={k:row[k]for k in ('bytes','sha256','mode','physical')}
    packed=archive.read_bytes()
    result=dict(schema='heptatorch.generator131.original-failures-preservation.v1',status='PASS_COMPLETE_ORIGINAL_FAILURES_PRESERVED',host='ai395',original_jobs=metadata,archive=dict(path=str(archive),bytes=len(packed),sha256=sha(packed)),member_count=len(records),original_bytes=sum(r['bytes']for r in records),members=records,all_originals_unchanged=True,original_jobs_replayed=False,original131_executed=False,full_pytorch_rewrite_complete=False)
    (OUTPUT/'manifest.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:result[k]for k in ('status','archive','member_count','original_bytes','original_jobs')},sort_keys=True),flush=True)
if __name__=='__main__':main()
