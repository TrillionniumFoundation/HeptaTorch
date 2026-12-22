#!/usr/bin/env python3
"""Rebuild the fixed F64 no_grad/view source delta; no native or Torch execution."""
import argparse,base64,hashlib,io,json,os,stat,sys,gzip
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
 raise SystemExit("use python3 -I -S -B without -O")
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
PACKAGE_PINS={'functions.json.gz.b64': {'bytes': 23657, 'sha256': '2b83cb4f4038342a8469c742bbb913cdf803b3a8d14e9063ae994a6c3a916fb6'}, 'synthesize.py': {'bytes': 11404, 'sha256': '0ebf888e3c886f8edfb03a288f6d26be970f9033658c146cd3de0671f84832dd'}, 'contract.json': {'bytes': 8926, 'sha256': 'b75ed795e1f9bc3de97647f3fdd22524bc3b3f3398760aa7023387f203e176d9'}}
watched={}
def need(value,message):
 if not value:raise ValueError(message)
def pin(data):return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected=None,watch=True):
 path=Path(path);need(path.is_absolute()and not any(x.is_symlink()for x in(path,*path.parents)),"absolute non-symlink input")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as stream:
  st=os.fstat(stream.fileno());before={k:str(getattr(st,k))for k in P};need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single-link regular file")
  if expected is not None:need(st.st_size==expected["bytes"],"input length differs: "+str(path))
  data=stream.read();need(before=={k:str(getattr(os.fstat(stream.fileno()),k))for k in P},"open file changed")
 need(before=={k:str(getattr(path.lstat(),k))for k in P},"input path changed")
 state={**pin(data),"physical":before}
 if expected is not None:need(pin(data)==expected,"input pin differs: "+str(path))
 if watch:
  need(str(path)not in watched or watched[str(path)]==state,"accepted input changed")
  watched[str(path)]=state
 return data,state
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--basis",required=True,type=Path,help="fixed parent source directory containing manifest.json");ap.add_argument("--output",required=True,type=Path,help="fresh output directory; candidate/ contains the rebuilt repository");args=ap.parse_args()
 basis=args.basis.absolute();output=args.output.absolute();home=Path(__file__).absolute().parent
 need(not output.exists()and not output.is_symlink(),"fresh output required")
 need(not any(p.is_symlink()for p in(output,*output.parents)),"output symlink")
 read(Path(__file__).absolute())
 files={name:read(home/name,expected)[0]for name,expected in PACKAGE_PINS.items()}
 contract=json.loads(files["contract.json"]);need(contract["schema"]=="heptatorch.f64-no-grad-view-source-contract.r39.v1","contract schema")
 encoded=files["functions.json.gz.b64"];compressed=base64.b64decode(encoded.rstrip(b"\n"),validate=True)
 need(pin(compressed)==contract["compressed_payload"],"compressed payload differs")
 decoded=gzip.decompress(compressed);need(pin(decoded)==contract["decoded_payload"],"decoded payload differs")
 payload=json.loads(decoded);need(payload["schema"]=="heptatorch.f64-no-grad-view-function-payload.r39.v1","payload schema")
 parent=read(basis/"manifest.json",contract["basis_manifest"])[0];manifest=json.loads(parent)
 read(basis/"runtime.hepta",contract["basis_runtime"])
 read(basis.parent/"build.py",contract["builder"])
 read(basis.parents[2]/"tools/stack_budget/inspect_stack.py",contract["inspector"])
 for unit in manifest["units"]:
  path=Path(unit["path"]);need(not path.is_absolute()and ".."not in path.parts,"unit path")
  data,state=read(basis/path);need(state["sha256"]==unit["sha256"],"whole parent unit differs")
 q=payload["request"];need(set(q)=={"builder_sha256","manifest_sha256","runtime_sha256","limits","changes"},"fixed source request fields")
 need(len(q["changes"])==10,"exact ten function replacements")
 q={**q,"basis":str(basis),"root":str(output),"script":files["synthesize.py"].decode("utf-8")}
 old_stdin=sys.stdin
 try:
  sys.stdin=io.StringIO(json.dumps(q))
  exec(compile(files["synthesize.py"],str(home/"synthesize.py"),"exec"),{"__name__":"__main__","__file__":str(home/"synthesize.py")})
 finally:sys.stdin=old_stdin
 candidate=output/"candidate";actual={}
 for directory,dirs,names in os.walk(candidate,followlinks=False):
  for name in dirs:need(not(Path(directory)/name).is_symlink(),"candidate symlink")
  for name in names:
   path=Path(directory)/name;rel=path.relative_to(candidate).as_posix();need(rel in contract["target_files"],"unexpected candidate file")
   _,state=read(path,contract["target_files"][rel]);actual[rel]=state
 need(set(actual)==set(contract["target_files"])and len(actual)==39,"complete 39-file candidate required")
 sr,srs=read(output/"source-report.json");source=json.loads(sr)
 need(source["status"]=="PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE"and source["full_runtime_inverse"]and source["all_changed_unit_inverse_saved"]and source["limits_unchanged"],"source or inverse failed")
 need(source["target_call_census"]["external_calls"]==32707 and source["target"]["functions"]==3889 and source["target"]["units_planned"]==35,"fixed source census")
 for path,state in list(watched.items()):need(read(Path(path),watch=False)[1]==state,"final identity differs")
 report={"schema":"heptatorch.f64-no-grad-view-public-source-replay.r39.v1","status":"PASS_EXACT_39_FILES_AND_COMPLETE_INVERSE","source_report":{"path":str(output/"source-report.json"),**pin(sr)},"candidate":str(candidate),"target_files":actual,"inputs":watched,"changed_functions":10,"unchanged_functions":3879,"unchanged_complete_function_moves":2,"all_input_output_bytes_and_nine_physical_fields_unchanged":True,"all17_full_rewrite_gates":"HOLD","native_executed":False,"Torch_executed":False,"native_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
 rp=output/"materialize-report.json";raw=encode(report)
 with rp.open("xb")as f:need(f.write(raw)==len(raw),"short report write");f.flush();os.fsync(f.fileno())
 need(rp.read_bytes()==raw,"report readback")
 print(json.dumps({"status":report["status"],"report":{"path":str(rp),**pin(raw)},"candidate":str(candidate),"files":39},sort_keys=True),flush=True)
if __name__=="__main__":main()
