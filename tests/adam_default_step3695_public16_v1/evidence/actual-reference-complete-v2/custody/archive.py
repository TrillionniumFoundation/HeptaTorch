import gzip,hashlib,json,os,stat
from pathlib import Path
SOURCE=Path('/tmp/HeptaTorch-adam-default-step3695-public16-H-v2/reference-observed-v2')
OUT=Path('/tmp/HeptaTorch-adam16-reference-complete-readback-H-v2')
EXPECTED={'bytes':12793915,'sha256':'8b2bd029ee375d5f916a118fed2ee74b9b013433216cc327682c9bd086ba64fd'}
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def read(p):
    a=p.lstat()
    assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
    b=p.read_bytes();z=p.lstat()
    assert tuple(getattr(a,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))==tuple(getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'))
    return b,{'path':str(p),'mode':stat.S_IMODE(a.st_mode),'nlink':a.st_nlink,'identity':[a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns],**pin(b)}
assert not OUT.exists()
before,bi=read(SOURCE/'complete-private-before.json')
after,ai=read(SOURCE/'complete-private-after.json')
assert pin(before)==pin(after)==EXPECTED and before==after
compressed=gzip.compress(before,compresslevel=9,mtime=0)
assert gzip.decompress(compressed)==before
OUT.mkdir(mode=0o755)
with (OUT/'complete-private-before-and-after.json.gz').open('xb') as f:f.write(compressed)
assert (OUT/'complete-private-before-and-after.json.gz').read_bytes()==compressed
for p,i in ((SOURCE/'complete-private-before.json',bi),(SOURCE/'complete-private-after.json',ai)):
    b,z=read(p)
    assert z==i and b==before
report={'schema':'heptatorch.complete-original-reference-custody-archive.v1','status':'PASS_COMPLETE_ORIGINAL_BYTES_ARCHIVED','before':bi,'after':ai,'complete_bytes_equal':True,'compressed':pin(compressed),'decompression_matches_complete_original':True,'archive':str(OUT/'complete-private-before-and-after.json.gz'),'Torch_executed':False,'native_executed':False,'old_reference_or_environment_modified':False,'full_pytorch_rewrite_complete':False}
with (OUT/'report.json').open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps(report),flush=True)
