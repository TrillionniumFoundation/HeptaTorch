import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3')
SOURCE=ROOT/'source'
NATIVE=ROOT/'native-sampled-v2'
REFERENCE=Path('/tmp/HeptaTorch-adam-default-step3695-public16-H-v2/reference-observed-v2')
INDEX={'bytes':19054,'sha256':'8322e1f5b08a3c1526ca9e2bc827891346f4ee3ae0477113372835c4b030beb5'}
NATIVE_OUTER={"bytes":13869,"sha256":"d875b38f1db5d1fa829346db266da7e98b4a36bd5ad8a38c69a8f57e408ffff4"}
REFERENCE_OUTER={'bytes':21790,'sha256':'6ce158446c010a693278f85c88697ee989d89cef228d9f3bcae8696a77aabcbe'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path,wanted=None):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete immutable input')
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input')
 if wanted is not None:need(pin(raw)==wanted,'whole frozen input '+str(path))
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated strict execution')
index=read(SOURCE/'source-manifest.json',INDEX);manifest=json.loads(index)
expected={**manifest['files'],'source-manifest.json':INDEX};paths=list(SOURCE.rglob('*'))
need(len(expected)==123 and all(not p.is_symlink() for p in paths) and {p.relative_to(SOURCE).as_posix() for p in paths if p.is_file()}==set(expected),'entire123 immutable reader source population')
for name,wanted in expected.items():
 path=SOURCE/name;read(path,wanted);need(stat.S_IMODE(path.stat().st_mode)==0o644,'all original source permissions')
native=json.loads(read(NATIVE/'report.json',NATIVE_OUTER))
need(native['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY' and native['source']==manifest['source'] and native['native']==manifest['native'] and
 native['cases']==16 and native['cycles']==128 and native['snapshots']==3104 and
 native['original_resource_limits_unchanged'] and native['whole_original_supervisor_preserved'],
 'complete actual native observations and all original resource gates')
read(REFERENCE/'report.json',REFERENCE_OUTER)
output=ROOT/'strict-comparison-v1';need(not output.exists(),'unique fresh complete strict comparison output')
os.execv(sys.executable,[sys.executable,'-I','-S','-B',str(SOURCE/'compare.py'),'--source',str(SOURCE),'--native',str(NATIVE),
 '--reference',str(REFERENCE),'--manifest-sha256',INDEX['sha256'],'--output',str(output)])
