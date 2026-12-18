"""Preserve complete immutable E48 source reports by streaming; no gate is reexecuted."""
import gzip,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/heptatorch-final3485-noalias-source-reports-preservation-c10d-v1')
SPECS=json.loads("[{\"name\":\"complete-source-report\",\"path\":\"/tmp/heptatorch-final3485-noalias-python31216-complete-source-c10d-v3/report.json\",\"bytes\":105196887,\"sha256\":\"3e4a46ededd9b43ceab2f25e400983d6e336a7e6ba7dd0208240f775f0992533\"},{\"name\":\"independent-source-replay\",\"path\":\"/tmp/heptatorch-final3485-noalias-python31216-independent-verify-c10d-v1.json\",\"bytes\":136588656,\"sha256\":\"4218e3969fb5dd299990167719ec6a3f2fa8c567ae7a1da102b5680277f2756f\"}]")
FIELDS=('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
def need(x,m):
    if not x:raise AssertionError(m)
def meta(p):return{k:getattr(p.lstat(),k)for k in FIELDS}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def digest(p):
    h=hashlib.sha256();size=0
    with p.open('rb')as f:
        while True:
            b=f.read(1<<20)
            if not b:break
            h.update(b);size+=len(b)
    return dict(bytes=size,sha256=h.hexdigest())
def save(p,b):
    with p.open('xb')as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,'whole saved evidence')
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated preservation')
need(not ROOT.exists() and not ROOT.is_symlink(),'new preservation root')
old=os.umask(0o022)
try:
    ROOT.mkdir();save(ROOT/'executed.py',Path(__file__).read_bytes())
    result=[]
    for spec in SPECS:
        p=Path(spec['path']);before=meta(p)
        need(p.resolve(strict=True)==p and stat.S_ISREG(before['st_mode']) and before['st_nlink']==1 and stat.S_IMODE(before['st_mode'])==0o644,'original complete regular report')
        out=ROOT/(spec['name']+'.json.gz');h=hashlib.sha256();size=0
        with p.open('rb')as f,out.open('xb')as dst,gzip.GzipFile(filename='',mode='wb',fileobj=dst,compresslevel=6,mtime=0)as g:
            need({k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==before,'same opened original')
            while True:
                b=f.read(1<<20)
                if not b:break
                h.update(b);size+=len(b);g.write(b)
            need({k:getattr(os.fstat(f.fileno()),k)for k in FIELDS}==before,'same completed original')
        want={k:spec[k]for k in('bytes','sha256')}
        need(dict(bytes=size,sha256=h.hexdigest())==want,'every actual report byte')
        out.chmod(0o644);h=hashlib.sha256();size=0
        with gzip.open(out,'rb')as g:
            while True:
                b=g.read(1<<20)
                if not b:break
                h.update(b);size+=len(b);need(size<=want['bytes'],'bounded complete gzip')
        need(dict(bytes=size,sha256=h.hexdigest())==want,'complete gzip CRC EOF and entire original SHA')
        need(meta(p)==before and digest(p)==want,'entire original report and physical identity unchanged')
        result.append(dict(name=spec['name'],source_path=str(p),raw=want,before=before,after=meta(p),gzip=dict(path=str(out),**digest(out)),compressed_physical=meta(out)))
    report=dict(schema='noalias3485.complete-source-reports-preservation.v1',status='PASS_TWO_COMPLETE_ACTUAL_SOURCE_REPORTS_PRESERVATION_ONLY',reports=result,all_original_bytes_and_physical_metadata_unchanged=True,all_gzip_full_CRC_EOF_SHA_verified=True,native_or_compiler_or_Torch_executed=False,source_gates_reexecuted=False,source_tree_archived=False,cold_or_numerical_qualification_transferred=False)
    raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode();save(ROOT/'report.json',raw)
    print(json.dumps(dict(status=report['status'],report=pin(raw),reports=[dict(name=x['name'],raw=x['raw'],gzip=x['gzip'])for x in result]),sort_keys=True),flush=True)
finally:os.umask(old)
