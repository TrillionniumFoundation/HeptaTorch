from pathlib import Path
import base64,gzip,hashlib,json,os,stat,sys
ROOTS=[Path("/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2"),Path("/tmp/HeptaTorch-common3700-mse-public192-preparation-H-v1"),Path("/tmp/HeptaTorch-common3700-mse-public192-native-H-v1")]
OUT=Path("/tmp/HeptaTorch-common3700-mse-public192-native-complete-archive-H-v1")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat()
 assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input"
 assert a.st_size<=33554432,"archive input size ceiling"
 b=p.read_bytes();z=p.lstat()
 assert tuple(getattr(a,k) for k in FIELDS)==tuple(getattr(z,k) for k in FIELDS) and len(b)==a.st_size,"stable complete input"
 return b,tuple(getattr(a,k) for k in FIELDS),stat.S_IMODE(a.st_mode)
def population(root):
 assert root.is_dir() and not root.is_symlink(),"ordinary output directory"
 files=[]
 for dp,dn,fn in os.walk(root,followlinks=False):
  for name in dn:assert not (Path(dp)/name).is_symlink(),"no directory aliases"
  files.extend(Path(dp)/name for name in fn)
 return sorted(files,key=str)
native=ROOTS[-1]
outer=json.loads(read(native/"report.json")[0])
assert outer["status"]=="PASS_MSE_PUBLIC192_NATIVE_OBSERVATIONS_ONLY"
assert (outer["cases"],outer["cycles"],outer["snapshots"],outer["frames"])==(192,288,1680,6624)
assert not outer["independent_reference_join"] and not outer["numerical_qualification"] and not outer["full_PyTorch_rewrite_complete"]
sampled=read(native/"sampled/report.json")[0]
assert pin(sampled)==outer["actual_report"],"complete original sampled report"
OUT.mkdir(exist_ok=False)
members=[];states=[];populations={};total=0
for root in ROOTS:
 paths=population(root);populations[str(root)]=[str(p) for p in paths]
 for path in paths:
  raw,state,mode=read(path);total+=len(raw);assert total<=67108864,"complete archive byte ceiling"
  members.append(dict(path=str(path),mode=mode,**pin(raw),content_base64=base64.b64encode(raw).decode("ascii")))
  states.append((path,state))
for root in ROOTS:assert [str(p) for p in population(root)]==populations[str(root)],"entire completed directory unchanged"
for path,state in states:
 z=path.lstat();assert tuple(getattr(z,k) for k in FIELDS)==state,"all original files unchanged after read"
archive=dict(schema="heptatorch.complete-original-evidence-archive.v1",producer_scope="Immutable complete source, preparation, and native observation artifacts; no native or reference rerun",roots=list(map(str,ROOTS)),files=members)
raw=(json.dumps(archive,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
compressed=gzip.compress(raw,mtime=0)
with (OUT/"complete-native-evidence.json.gz").open("xb") as f:f.write(compressed)
manifest=dict(schema="heptatorch.complete-original-archive-manifest.v1",archive=pin(raw),compressed=pin(compressed),members=[{k:v for k,v in x.items() if k!="content_base64"} for x in members],original_inputs_unchanged=True,native_observations_only=True,numerical_reference_comparison_executed=False)
with (OUT/"manifest.json").open("x") as f:json.dump(manifest,f,sort_keys=True,indent=2);f.write("\n")
assert gzip.decompress((OUT/"complete-native-evidence.json.gz").read_bytes())==raw
print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_ARTIFACT_ARCHIVE_ONLY",output=str(OUT),files=len(members),original_bytes=total,archive=pin(raw),compressed=pin(compressed),manifest=pin((OUT/"manifest.json").read_bytes())),sort_keys=True))
