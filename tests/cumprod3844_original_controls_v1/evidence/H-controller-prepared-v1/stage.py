#!/usr/bin/env python3
"""Install a frozen closed source package and run its source-only gate once."""
import hashlib,importlib.util,json,os,sys,traceback
from pathlib import Path
R=Path("/tmp/HeptaTorch-cumprod3844-original-controls-H-v1")
REFERENCE=Path("/tmp/HeptaTorch-cumprod3844-legacy156-reference-restoration-H-v1/restored/reference")
INDEX=dict(bytes=4640,sha256="aa0196d0f83ff9f7bfcade4ae59005dbd669c2473cbb1ccedc95cd71b03495b1")
SUPERVISOR=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
GATE=dict(bytes=3792,sha256="41ebf139bb0476323b4ff2df664afa5466ad787b4ee055ea0a952a9ce82a2a38")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole own installation")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated producer")
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded immutable source input")
cfg=json.loads(raw);os.umask(0o022);R.mkdir(exist_ok=False);save(R/"request-inputs.json",raw);receipt=None
try:
 files=cfg["files"];index_raw=files["source-index.json"].encode();need(pin(index_raw)==INDEX,"whole frozen source index")
 index=json.loads(index_raw);need(set(files)==set(index["files"])|{"source-index.json"},"all31 closed source files")
 for name,content in files.items():
  rel=Path(name);need(not rel.is_absolute()and".."not in rel.parts,"ordinary closed path");b=content.encode()
  need(pin(b)==(INDEX if name=="source-index.json"else index["files"][name]),"whole immutable source "+name)
  save(R/"source-package"/rel,b)
 supervisor=cfg["supervisor"].encode();need(pin(supervisor)==SUPERVISOR,"complete original supervisor");save(R/"control-package/basis-process.py",supervisor)
 guard=cfg["guard"].encode();need(pin(guard)==cfg["guard_pin"],"whole immutable public control guard");save(R/"control-package/guard.py",guard)
 Pspec=importlib.util.spec_from_file_location("source_only_original_supervisor",R/"control-package/basis-process.py");P=importlib.util.module_from_spec(Pspec);Pspec.loader.exec_module(P)
 control=R/"source-control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(R/"source-package/source_check.py"),"--reference",str(REFERENCE),"--output",str(R/"source-gate.json")]
 save(R/"source-request.json",dict(argv=argv,cwd=str(R),timeout_seconds=1200,original_supervisor=SUPERVISOR))
 receipt=P.execute(argv,control,1200,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0
      and not receipt.get("timed_out",False)and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]
      and not receipt["running_descendants_after_cleanup"],"actual source gate and complete cleanup")
 result=(R/"source-gate.json").read_bytes();need(pin(result)==GATE,"whole source gate byte-for-byte with Primary")
 output=dict(status="PASS_FROZEN31_ORIGINAL_CONTROL_SOURCES_AND_ACTUAL_H_SOURCE_GATE",
  source_files=len(files),source_index=INDEX,source_gate=GATE,guard=pin(guard),original_supervisor=SUPERVISOR,
  receipt=receipt,native_executed=False,Torch_executed=False,whole_PyTorch_rewrite_complete=False)
 save(R/"report.json",output);print(json.dumps({k:v for k,v in output.items()if k!="receipt"},sort_keys=True),flush=True)
except BaseException:
 save(R/"failure.json",dict(status="FAIL",receipt=receipt,traceback=traceback.format_exc()));raise
