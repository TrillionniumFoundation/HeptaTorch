import hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-adam-addcdiv-order-common3700-public16-H-v3')
SOURCE=ROOT/'source'
INDEX={'bytes':19054,'sha256':'8322e1f5b08a3c1526ca9e2bc827891346f4ee3ae0477113372835c4b030beb5'}
NATIVE_INDEX={'bytes':6402,'sha256':'ae95447b9dd451ce68b19bfc92e206ad1289ba6247196c179304fcb665caf95f'}
GATE={'bytes':37583,'sha256':'b9ddab07f96d06d1c4899016a8f8bb4bf8ed782a4587e11bc9f00ff96df54532'}
BUILD=Path('/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/native-sampled-v1')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path,wanted=None):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary complete immutable input')
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete input')
 if wanted is not None:need(pin(raw)==wanted,'whole frozen input '+str(path))
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated native execution')
os.umask(0o022)
index=read(SOURCE/'source-manifest.json',INDEX);manifest=json.loads(index)
expected={**manifest['files'],'source-manifest.json':INDEX};paths=list(SOURCE.rglob('*'))
need(len(expected)==123 and all(not p.is_symlink() for p in paths) and {p.relative_to(SOURCE).as_posix() for p in paths if p.is_file()}==set(expected),'all123 immutable source files and closed tree')
for name,wanted in expected.items():
 path=SOURCE/name;read(path,wanted);need(stat.S_IMODE(path.stat().st_mode)==0o644,'every original source permission')
native=json.loads(read(SOURCE/'native/native-source-manifest.json',NATIVE_INDEX))
need(len(native['files'])+1==42 and native['source']==manifest['source'] and native['native']==manifest['native'],'whole42 current native manifest and actual7313 image')
gate=json.loads(read(ROOT/'source-preflight-v3/report.json',GATE))
need(gate['status']=='PASS_COMPLETE_PURE_READER_SOURCE_AND_PACKET_CONTROLS' and gate['source_files']==123 and
 gate['cases']==16 and gate['cycles']==128 and gate['snapshots']==3104 and gate['fixtures']['checks_count']==64 and
 not gate['native_executed'] and not gate['Torch_executed'] and not gate['numerical_qualification_granted'] and gate['all_inputs_unchanged'],
 'entire actual H source gate before first native observation')
config=json.loads(read(SOURCE/'binding.json'))
need(config==json.loads(read(SOURCE/'native/production-binding.json')) and config['build_root']==str(BUILD) and
 config['native_binding_pending'] is False,'same actual complete cold binding')
output=ROOT/'native-sampled-v2';need(not output.exists(),'unique fresh native observer output')
argv=[sys.executable,'-I','-S','-B',str(SOURCE/'native/run_native.py'),'--build-output',str(BUILD),
 '--supervisor',str(SOURCE/'native/basis-process.py'),'--repository','/tmp/HeptaTorch-joint-training3471-H-v1/repository',
 '--manifest-sha256',NATIVE_INDEX['sha256'],'--output',str(output)]
os.execv(sys.executable,argv)
