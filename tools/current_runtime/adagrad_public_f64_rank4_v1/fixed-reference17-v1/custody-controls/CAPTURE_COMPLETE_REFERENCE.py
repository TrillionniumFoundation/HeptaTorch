#!/usr/bin/env python3
"""Capture only completed F64 Adagrad reference files and verify every ZIP byte/member without executing them."""
import argparse, base64, binascii, hashlib, json, os, pathlib, resource, signal, stat, struct, time, zipfile, zlib
def need(v,m):
    if not v: raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
    s=p.lstat();return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def read(p):
    need(p.is_file()and not p.is_symlink(),'regular capture file');a=physical(p);b=p.read_bytes();need(a==physical(p),'stable capture file');return b,a
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:need(f.write(b)==len(b),'complete output')
    need(p.read_bytes()==b,'complete output readback')
def main():
    a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument('--root',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);q=a.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(max(0,19-os.nice(0)));signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError('90s capture bound')));signal.setitimer(signal.ITIMER_REAL,90)
    start=time.monotonic();cpu=time.process_time();q.output.mkdir(parents=True,exist_ok=False)
    tr,tid=read(q.root/'process-v1/TERMINAL.json');t=json.loads(tr);rr,rid=read(q.root/'result-v1/REPORT.json');r=json.loads(rr)
    need(t['status']=='PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL'and t['exit_code']==0 and t['stdout_EOF']and t['stderr_EOF']and t['cleanup_complete']and t['retry_count']==0,'actual completed original reference')
    need(r['status']=='PASS_COMPLETE_FIXED_TORCH_ADAGRAD_F64_17_153'and r['completed_cases']==r['passed_cases']==17 and r['completed_stages']==153 and pin(rr)==t['worker_report'],'complete actual report and original terminal join')
    paths=[]
    for d in ('controls','basis','preflight-v1','process-v1','result-v1'):
        root=q.root/d;need(root.is_dir()and not root.is_symlink(),'fixed original role directory')
        for p in sorted(root.rglob('*')):
            need(not p.is_symlink(),'no original symlink')
            if p.is_file():paths.append((p.relative_to(q.root).as_posix(),p))
    request=json.loads((q.root/'controls/REQUEST_F64_ADAGRAD17.v1.json').read_bytes())
    paths.extend([('external/LOCALIZED_SITE_MANIFEST.json',pathlib.Path(request['site_manifest']['path'])),('external/fixed_torch_adagrad.py',pathlib.Path(request['site'])/'torch/optim/adagrad.py'),('external/PERSISTENT_REPORT.json',pathlib.Path(request['persistent_report']))])
    need(len({n for n,p in paths})==len(paths),'unique capture names')
    rows=[]
    for name,p in paths:
        b,phys=read(p);rows.append(dict(name=name,original_path=str(p),content=pin(b),physical_decimal_strings=phys,mode=stat.S_IMODE(p.lstat().st_mode),crc32=binascii.crc32(b)&0xffffffff))
    manifest=dict(schema='heptatorch.f64-adagrad17.complete-original-capture.v1',members=rows,files=len(rows),bytes=sum(x['content']['bytes']for x in rows),original_reference_report=pin(rr),original_reference_terminal=pin(tr),capture_does_not_execute_members=True,full_site_bodies_in_archive=False,full_site_manifest_in_archive=True,actual_whole_site_before_after_checked_by_original_reference=True)
    mb=enc(manifest);put(q.output/'MANIFEST.json',mb)
    archive=q.output/'complete.zip'
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
        for row in rows:
            b,phys=read(pathlib.Path(row['original_path']));need(pin(b)==row['content']and phys==row['physical_decimal_strings'],'original still exact while capturing')
            i=zipfile.ZipInfo(row['name'],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|row['mode'])<<16;i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
        i=zipfile.ZipInfo('MANIFEST.json',(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(i,mb,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    ab=archive.read_bytes();restored=q.output/'independent-restored';restored.mkdir();verified=[]
    expected={x['name']:x for x in rows};expected['MANIFEST.json']=dict(content=pin(mb),mode=0o644,crc32=binascii.crc32(mb)&0xffffffff)
    with zipfile.ZipFile(archive)as z:
        need(z.testzip()is None and len(z.infolist())==len(expected)and set(z.namelist())==set(expected),'complete central directory and all CRC')
        for info in z.infolist():
            name=info.filename;p=pathlib.PurePosixPath(name);want=expected[name]
            need(not p.is_absolute()and '..'not in p.parts and '\\'not in name and not info.is_dir(),'strict relative member path')
            off=info.header_offset;header=struct.unpack_from('<IHHHHHIIIHH',ab,off);need(header[0]==0x04034b50 and header[3]==8 and not header[2]&9,'complete unencrypted raw deflate local header')
            n,e=header[-2:];need(ab[off+30:off+30+n].decode()==name,'exact local name')
            compressed=ab[off+30+n+e:off+30+n+e+info.compress_size];d=zlib.decompressobj(-15);out=d.decompress(compressed,info.file_size+1);out+=d.flush()
            need(d.eof and not d.unused_data and not d.unconsumed_tail and len(out)==info.file_size,'exact standalone DEFLATE EOF and extent')
            need(out==z.read(info)and pin(out)==want['content']and binascii.crc32(out)&0xffffffff==info.CRC==want['crc32'],'whole two-decoder bytes SHA256 Git and CRC')
            need(stat.S_IMODE(info.external_attr>>16)==want['mode'],'complete stored original mode')
            target=restored/name;put(target,out);os.chmod(target,want['mode']);need(pin(target.read_bytes())==want['content']and stat.S_IMODE(target.stat().st_mode)==want['mode'],'full restored body and mode')
            verified.append(dict(name=name,content=want['content'],mode=want['mode'],independent_deflate_EOF=True,CRC32=info.CRC))
    for row in rows:
        b,phys=read(pathlib.Path(row['original_path']));need(pin(b)==row['content']and phys==row['physical_decimal_strings'],'all original capture inputs unchanged after complete restore')
    parts=[]
    for offset in range(0,len(ab),196608):
        chunk=ab[offset:offset+196608];name='part%04d.b64'%(offset//196608);content=base64.b64encode(chunk)+b'\n';put(q.output/'parts'/name,content);parts.append(dict(index=offset//196608,offset=offset,decoded=pin(chunk),encoded=pin(content),path='parts/'+name))
    index=dict(schema='heptatorch.complete-original-zip.canonical-base64-parts.v1',original_archive=pin(ab),parts=parts,manifest=pin(mb),members=len(expected),decoded_bytes=sum(x['content']['bytes']for x in expected.values()),complete_independent_restore=True)
    put(q.output/'INDEX.json',enc(index))
    report=dict(status='PASS_COMPLETE_REFERENCE17_ALL_ORIGINAL_FILES_ZIP_AND_INDEPENDENT_RESTORE',original_reference_status=r['status'],original_terminal_status=t['status'],archive=pin(ab),index=pin(enc(index)),manifest=pin(mb),members=verified,files=len(verified),complete_original_role_population=True,no_member_executed=True,source_VM_executed=False,native_executed=False,Torch_executed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'actual capture within original resource bound');put(q.output/'REPORT.json',enc(report))
    print(json.dumps(dict(status=report['status'],archive=report['archive'],files=len(verified),parts=len(parts),report=pin(enc(report)),CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'])),flush=True)
if __name__=='__main__':main()
