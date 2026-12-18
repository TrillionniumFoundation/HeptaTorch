#!/usr/bin/env python3
"""Restore a whole exact CPython core into an independent H prefix; no site packages."""
import hashlib,io,json,lzma,os,posixpath,shutil,stat,subprocess,sys,tarfile,time
from pathlib import Path,PurePosixPath
ARCHIVE=Path('/tmp/HeptaTorch-cpython31216-core-transfer-v1.tar.xz')
ROOT=Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1')
PREFIX=ROOT/'runtime'
ARCHIVE_PIN=(20137412,'181cfdc58179ceca36cef4f67024b634a3b384b322435c67da9aea157600b194')
TAR_PIN=(84541440,'0c44767588610c3af54156671e19614e07072f4b43ff9c9353efe5dfc5a611c7')
MANIFEST_PIN=(981554,'daf98909d663f62ece7c428903bf8400a0b9829d9ce6f4a1b12725b5d7557d2a')
KEYS=('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')

def need(v,m):
    if not v:raise ValueError('complete CPython runtime copy: '+m)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return (len(raw),digest(raw))
def encoded(obj):return(json.dumps(obj,sort_keys=True,indent=2)+'\n').encode()
def physical(path):
    a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and path.resolve(strict=True)==path,'ordinary complete file '+str(path))
    raw=path.read_bytes();z=path.lstat();need(all(getattr(a,k)==getattr(z,k)for k in KEYS),'stable file')
    return raw,dict(bytes=len(raw),sha256=digest(raw),mode=stat.S_IMODE(z.st_mode),physical={k:getattr(z,k)for k in KEYS})
def write(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
    path.chmod(mode);b,row=physical(path);need(b==raw and row['mode']==mode,'complete new-file readback');return row
def process(label,argv,seconds):
    started=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=PREFIX,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONNOUSERSITE='1'))
    timed_out=False
    try:out,err=p.communicate(timeout=seconds)
    except subprocess.TimeoutExpired:
        timed_out=True;p.kill();out,err=p.communicate()
    write(ROOT/(label+'.stdout'),out);write(ROOT/(label+'.stderr'),err)
    row=dict(argv=argv,pid=p.pid,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,timed_out=timed_out,elapsed_seconds=time.monotonic()-started,stdout=dict(bytes=len(out),sha256=digest(out)),stderr=dict(bytes=len(err),sha256=digest(err)))
    write(ROOT/(label+'.process.json'),encoded(row));need(p.returncode==0 and not timed_out and not err,'complete runtime diagnostic process '+label)
    return out,row

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete restore')
    mem=[r.split()for r in Path('/proc/meminfo').read_text().splitlines()if r.startswith('MemAvailable:')]
    need(len(mem)==1 and mem[0][2]=='kB' and int(mem[0][1])*1024>=1<<30 and shutil.disk_usage('/tmp').free>=2<<30,'runtime-copy reserves')
    need(not ROOT.exists(),'independent create-only runtime prefix');os.umask(0o022);ROOT.mkdir();PREFIX.mkdir()
    packed,archive_row=physical(ARCHIVE);need(pin(packed)==ARCHIVE_PIN,'whole archive pin')
    decoder=lzma.LZMADecompressor();raw=decoder.decompress(packed);need(decoder.eof and decoder.unused_data==b'' and pin(raw)==TAR_PIN,'entire xz stream EOF/CRC/tar hash')
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
        members=archive.getmembers();names=[m.name for m in members]
        need(len(names)==len(set(names)),'unique complete member names')
        for name in names:
            p=PurePosixPath(name);need(not p.is_absolute() and '..'not in p.parts and str(p)==name,'safe normalized relative member')
        by_name={m.name:m for m in members}
        m=by_name['archive-manifest.json'];need(m.isfile() and m.mode==0o644,'original manifest member')
        manifest_raw=archive.extractfile(m).read();need(pin(manifest_raw)==MANIFEST_PIN,'entire original manifest')
        manifest=json.loads(manifest_raw)
        expected=set(manifest['directories'])|set(manifest['files'])|set(manifest['symlinks'])|{'archive-manifest.json'}
        need(set(names)==expected and len(manifest['files'])==1012 and len(manifest['symlinks'])==3,'all original members and exact type census')
        for name,mode in sorted(manifest['directories'].items(),key=lambda x:(len(PurePosixPath(x[0]).parts),x[0])):
            m=by_name[name];need(m.isdir() and m.mode==mode,'directory type/mode')
            p=PREFIX/name;p.mkdir(parents=False,exist_ok=False);p.chmod(mode)
        restored={}
        for name,row in sorted(manifest['files'].items()):
            m=by_name[name];need(m.isfile() and m.mode==row['mode'] and m.size==row['bytes'],'regular member original bytes/mode')
            body=archive.extractfile(m).read();need(pin(body)==(row['bytes'],row['sha256']),'whole member hash')
            restored[name]=write(PREFIX/name,body,row['mode'])
        for name,row in sorted(manifest['symlinks'].items()):
            m=by_name[name];need(m.issym() and m.linkname==row['target'] and m.mode==row['mode'],'exact original internal symlink')
            target=posixpath.normpath(posixpath.join(str(PurePosixPath(name).parent),row['target']))
            need(not row['target'].startswith('/') and target in manifest['files'],'internal target is a complete fixed member')
            p=PREFIX/name;p.symlink_to(row['target']);need(p.resolve(strict=True)==(PREFIX/target).resolve(strict=True),'actual internal link resolution')
    write(ROOT/'original-primary-manifest.json',manifest_raw)
    exe=PREFIX/'bin/python3.12'
    smoke='''import ast,bz2,ctypes,hashlib,json,lzma,math,os,pathlib,platform,re,resource,sqlite3,ssl,struct,subprocess,sys,tarfile,urllib.request,zlib
assert sys.version_info[:3]==(3,12,16) and sys.implementation.name=="cpython"
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__
assert sys.platform=="linux" and platform.machine()=="x86_64"
root=pathlib.Path(sys.executable).resolve().parents[1]
assert pathlib.Path(sys.prefix)==root and pathlib.Path(sys.base_prefix)==root
assert "avx2" in pathlib.Path("/proc/cpuinfo").read_text().lower()
assert not any(k=="torch" or k.startswith("torch.") for k in sys.modules)
assert bz2.decompress(bz2.compress(b"complete-runtime"))==b"complete-runtime"
assert lzma.decompress(lzma.compress(b"complete-runtime"))==b"complete-runtime"
assert zlib.decompress(zlib.compress(b"complete-runtime"))==b"complete-runtime"
conn=sqlite3.connect(":memory:");assert conn.execute("select 3+9").fetchone()==(12,);conn.close()
maps=pathlib.Path("/proc/self/maps").read_bytes()
loaded={}
for name,module in sorted(sys.modules.items()):
 p=getattr(module,"__file__",None)
 if p and pathlib.Path(p).is_file():
  p=pathlib.Path(p).resolve();b=p.read_bytes();s=p.stat();loaded[str(p)]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),mode=s.st_mode&0o777)
print(json.dumps(dict(version=sys.version,version_info=list(sys.version_info),executable=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,implementation=sys.implementation.name,machine=platform.machine(),platform=sys.platform,AVX2=True,loaded_files=loaded,maps=maps.decode(),sys_path=sys.path,Torch_executed=False,native_application_executed=False),sort_keys=True))
'''
    smoke_raw,smoke_process=process('exact-runtime-smoke',[str(exe),'-I','-S','-B','-c',smoke],120)
    smoke_result=json.loads(smoke_raw);need(smoke_result['version']==manifest['actual_version'],'exact copied build/version')
    external={};loaded={}
    for line in smoke_result['maps'].splitlines():
        parts=line.split(None,5)
        if len(parts)!=6 or not parts[5].startswith('/'):continue
        path=Path(parts[5]);need(not str(path).endswith(' (deleted)'),'all loaded files present')
        resolved=path.resolve(strict=True)
        body,row=physical(resolved)
        (loaded if resolved.is_relative_to(PREFIX) else external)[str(resolved)]=row
    for path in smoke_result['loaded_files']:
        need(Path(path).is_relative_to(PREFIX),'every imported Python/extension file is in the exact new runtime')
    for name,row in restored.items():need(physical(PREFIX/name)[1]==row,'all 1012 copied physical identities unchanged after execution')
    need(physical(ARCHIVE)[1]==archive_row,'original immutable archive unchanged')
    report=dict(schema='heptatorch.complete-cpython31216-independent-runtime.v1',status='PASS_COMPLETE_RUNTIME_COPY_AND_ACTUAL_VERSION_ONLY',
                original_primary_manifest_sha256=MANIFEST_PIN[1],archive=archive_row,tar=dict(bytes=TAR_PIN[0],sha256=TAR_PIN[1]),
                prefix=str(PREFIX),executable=str(exe),executable_pin=restored['bin/python3.12'],files=restored,
                directories=manifest['directories'],symlinks=manifest['symlinks'],smoke_process=smoke_process,
                actual_runtime=smoke_result,actual_loaded_runtime_elf_files=loaded,actual_H_system_dependencies=external,
                original_system_and_fixed215_files_modified=False,original_reference_qualification_transferred=False,
                application_native_executed=False,Torch_executed=False)
    rr=encoded(report);write(ROOT/'report.json',rr)
    print(json.dumps(dict(status=report['status'],report=dict(bytes=len(rr),sha256=digest(rr)),executable=str(exe),version=smoke_result['version'],files=len(restored),system_dependencies=len(external)),sort_keys=True))

if __name__=='__main__':main()
