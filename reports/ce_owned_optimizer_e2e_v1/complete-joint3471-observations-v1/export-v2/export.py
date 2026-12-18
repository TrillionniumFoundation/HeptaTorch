from pathlib import Path
import base64,hashlib,json,lzma,stat
ROOT=Path("/tmp/HeptaTorch-ce-owned-optimizer-e2e12-joint3471-H-v1")
OUT=Path("/tmp/HeptaTorch-ce-owned-optimizer-e2e12-joint3471-evidence-H-v2");OUT.mkdir(exist_ok=False)
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"ordinary complete evidence")
    raw=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete evidence");return raw
def obj(p):return json.loads(read(p))
def save(p,d):p.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
native=obj(ROOT/"native-supervised-v1/report.json");comparison=obj(ROOT/"comparison-supervised-v1/report.json")
need(native["status"]=="PASS_ORIGINAL_TWELVE_NATIVE_CASES_OBSERVATION_ONLY" and comparison["status"]=="PASS_ORIGINAL_E2E12_NUMERICAL_COMPARISON","both original successful runs")
nr=read(ROOT/"native-observed-v1/report.json");cr=read(ROOT/"comparison-v1/report.json")
need(pin(nr)==native["complete_original_report"] and pin(cr)==comparison["comparison"],"whole original aggregate reports")
N=json.loads(nr);C=json.loads(cr)
need(N["cases"]==12 and N["cycles"]==96 and N["snapshots"]==1044 and N["frames"]==4770 and not N["failed"],"whole original twelve cases")
need(C["status"]=="PASS_E2E_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY" and C["counters"]==dict(bit_exact=8486,field_comparisons=14616,finite_within_tolerance=1402,tensor_snapshots=1044,value_words=9888) and not C["differences"],"complete original finite comparison")
need(C["policy"]==dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),"unchanged original tolerance")
for rel,want in N["artifact_manifest"].items():need(pin(read(ROOT/"native-observed-v1"/rel))==want,"whole original observation artifact")
external={}
for path,want in C["inputs"].items():
    need(pin(read(path))==want,"all original comparison inputs")
    if not Path(path).is_relative_to(ROOT):external[path]=want
paths=[p for p in sorted(ROOT.rglob("*")) if not p.is_dir()];need(len(paths)<10000,"bounded complete task output tree")
files={};blobs={}
for p in paths:
    raw=read(p);meta=pin(raw);name=str(p.relative_to(ROOT));files[name]={**meta,"mode":stat.S_IMODE(p.stat().st_mode),"original_path":str(p)}
    if meta["sha256"] not in blobs:blobs[meta["sha256"]]=base64.b64encode(raw).decode()
for name,meta in files.items():need(pin(read(ROOT/name))=={k:meta[k] for k in ("bytes","sha256")},"whole outputs unchanged after export")
payload=(json.dumps(dict(schema="heptatorch.ce-optimizer12.complete-observations-archive.v1",files=files,blobs=blobs,external_inputs=external),sort_keys=True,separators=(",",":"))+"\n").encode()
packed=lzma.compress(payload,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);need(lzma.decompress(packed)==payload,"whole archive roundtrip")
(OUT/"complete-observations.json.xz").write_bytes(packed)
result=dict(schema="heptatorch.ce-optimizer12.complete-observations-export.v1",status="PASS_COMPLETE_ORIGINAL_E2E12_OBSERVATIONS_EXPORT",files=len(files),unique_blobs=len(blobs),bundle=pin(payload),xz=pin(packed),native_report=pin(nr),comparison_report=pin(cr),cases=12,cycles=96,snapshots=1044,frames=4770,counters=C["counters"],policy=C["policy"],external_input_count=len(external),external_inputs_verified=True,external_input_bytes_included=False,complete_reference_published_separately=True,complete_runtime_image_published_separately=True,native_executed_here=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
save(OUT/"report.json",result);save(OUT/"manifest.json",dict(files=files,external_inputs=external,bundle=pin(payload),xz=pin(packed)))
print(json.dumps(result,sort_keys=True),flush=True)
