import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-storage-growth3845-fixed21422-pure-H-v1")
INDEX={"bytes":11960,"sha256":"2fde524797dd6635610e7aceadc38bba77b2872c4898d4cc27f1764d225d9a33"}
PARTS=[{"path":"/tmp/HeptaTorch-storage-growth3845-official-anchor-part-0.jsonpart","offset":0,"bytes":900000,"sha256":"b95053e40826d7a6df17edf499cbb4b82086f7e49936054e945329160594623c"},{"path":"/tmp/HeptaTorch-storage-growth3845-official-anchor-part-1.jsonpart","offset":900000,"bytes":900000,"sha256":"b2bf24532358e9fe72ac696816a69a27d8f595c0ebce644f6bbb65108bd12a54"},{"path":"/tmp/HeptaTorch-storage-growth3845-official-anchor-part-2.jsonpart","offset":1800000,"bytes":427036,"sha256":"ffca021e7071bcadbe4ae8f3742cba547efbd5e4e7ecb478cc704fa3ef22ef08"}]
ANCHOR=dict(bytes=2227036,sha256="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0")
SUPERVISOR=Path("/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1/control-package/basis-process.py")
SP=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(x,m):
    if not x:raise AssertionError(m)
def ident(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def js(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644);need(p.read_bytes()==b,"complete immutable write")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.version_info[:2]==(3,12),"isolated original source coordinator")
os.umask(0o022);raw=sys.stdin.buffer.read();supplied=json.loads(raw)
need(set(supplied)=={"files"},"one bounded exact source payload")
files=supplied["files"];index_raw=files["source-index.json"].encode();need(pin(index_raw)==INDEX,"whole frozen source index")
index=json.loads(index_raw);need(len(index["files"])==71 and set(files)==set(index["files"])|{"source-index.json"},"complete72 source closure")
need(pin(SUPERVISOR.read_bytes())==SP,"whole9586 original supervisor")
ROOT.mkdir(parents=True,exist_ok=False)
for name,body in sorted(files.items()):
    rel=PurePosixPath(name);need(not rel.is_absolute()and".."not in rel.parts and str(rel)==name,"closed source path")
    b=body.encode();need(pin(b)==(INDEX if name=="source-index.json"else index["files"][name]),"whole file source pin")
    save(ROOT/"package"/name,b)
chunks=[];ledger=[];position=0
for row in PARTS:
    p=Path(row["path"]);s=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary official anchor part")
    b=p.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and ident(p.lstat())==ident(s)and row["offset"]==position,"entire contiguous independent Git anchor part")
    chunks.append(b);position+=len(b);ledger.append(dict(path=str(p),**pin(b),mode=stat.S_IMODE(s.st_mode),physical=ident(s)))
anchor=b"".join(chunks);need(pin(anchor)==ANCHOR,"entire original fixed Git official wheel anchor")
save(ROOT/"official-wheel-members.json",anchor)
save(ROOT/"official-anchor-transport.json",js(dict(status="PASS_COMPLETE_FIXED_GIT_OFFICIAL_WHEEL_ANCHOR",parts=ledger,whole=ANCHOR,
    fixed_commit="a344a305da3480344ab3e10adb5d436da65cc476",path="compatibility/pytorch-official-wheel-members.json",
    git_blob="6f9073c409a3d7abcbe2475635a7c4f4254ef1f9",installed_payloads_transferred=False)))
spec=importlib.util.spec_from_file_location("fixed21422_original_source_supervisor",SUPERVISOR)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=ROOT/"source-control";control.mkdir()
argv=[sys.executable,"-I","-S","-B",str(ROOT/"package/source_check.py"),"--source-index-sha256",INDEX["sha256"],
 "--official-anchor",str(ROOT/"official-wheel-members.json"),"--reference-root",
 "/tmp/HeptaTorch-storage-growth3845-fixed-reference-restoration-H-v1/restored-v1/originals/reference",
 "--reference-transfer","/tmp/HeptaTorch-storage-growth3845-fixed-reference-restoration-H-v1/restored-v1/binding.json",
 "--reference-transfer-sha256","f60d25a895209c79f541708965863ed32a0f8f8329fbfab51dbe03d0789d5879",
 "--output",str(ROOT/"source-actual")]
save(ROOT/"source-request.json",js(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,original_supervisor=SP,source_index=INDEX)))
report=dict(status="FAIL_FIXED21422_SOURCE_PREPARATION",source_index=INDEX,original_phase_timeout_seconds=1200,source_files=72,
 native_reexecuted=False,Torch_executed=False)
try:
    receipt=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);report["receipt"]=receipt
    need(receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0
         and not any(receipt.get(k)for k in("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup")),"whole original pure source terminal")
    result=(ROOT/"source-actual/report.json").read_bytes();r=json.loads(result)
    need(r["status"]=="PASS_COMPLETE_SOURCE_AND80_REFERENCE_CAPTURE_WITH8_ROW_CONTROLS"
         and r["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"complete source and fresh reference predicates")
    for row in ledger:
        p=Path(row["path"]);need(pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}and ident(p.lstat())==row["physical"],"all complete anchor original parts unchanged")
    report.update(status="PASS_COMPLETE_FIXED21422_SOURCE_AND_REFERENCE_CAPTURE_ONLY",actual_report=pin(result))
except BaseException:report["traceback"]=traceback.format_exc()
save(ROOT/"source-report.json",js(report));print(json.dumps({k:v for k,v in report.items()if k not in("receipt","traceback")},sort_keys=True),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_")else 1)
