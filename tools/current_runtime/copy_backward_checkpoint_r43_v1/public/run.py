#!/usr/bin/env python3
"""Rebuild the exact source60 and replay the strict 22-case F32 CopyBackward comparison."""
import argparse,base64,hashlib,json,lzma,os,stat,subprocess,sys,time,traceback
from pathlib import Path,PurePosixPath
HERE=Path(__file__).absolute().parent
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
def require(value,message):
 if not value:raise ValueError(message)
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(raw):return{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def clean(path):
 require(path.is_absolute()and".."not in path.parts,"absolute canonical path required")
 require(not any(p.is_symlink()for p in(path,*path.parents)),"symlink path refused")
 return path
def relative(root,name):
 require(isinstance(name,str)and name and"\\"not in name,"relative path required")
 p=PurePosixPath(name);require(not p.is_absolute()and str(p)==name and".."not in p.parts,"canonical member required")
 return clean(root/name)
def read(path,expected=None):
 clean(path)
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as stream:
  s=os.fstat(stream.fileno());require(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary one-link input")
  physical={k:str(getattr(s,k))for k in FIELDS};raw=stream.read()
  require(physical=={k:str(getattr(os.fstat(stream.fileno()),k))for k in FIELDS},"opened identity changed")
 require(physical=={k:str(getattr(path.lstat(),k))for k in FIELDS},"path identity changed")
 value={**pin(raw),"physical":physical}
 if isinstance(expected,str):require(value["sha256"]==expected,"input SHA-256 differs: "+str(path))
 elif expected is not None:require(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete input differs: "+str(path))
 require(str(path)not in WATCH or WATCH[str(path)]==value,"input bytes or nine physical fields changed")
 WATCH[str(path)]=value;return raw
def write(path,raw):
 clean(path);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
 with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb")as stream:
  require(stream.write(raw)==len(raw),"short write");stream.flush();os.fsync(stream.fileno())
 require(read(path)==raw,"complete output readback");return{"path":str(path),**pin(raw)}
def parse(raw):
 def unique(pairs):
  value={}
  for k,v in pairs:require(k not in value,"duplicate JSON key");value[k]=v
  return value
 return json.loads(raw,object_pairs_hook=unique)
def members(root):
 result=[]
 for directory,dirs,files in os.walk(clean(root),followlinks=False):
  for name in dirs:clean(Path(directory)/name)
  for name in files:
   path=clean(Path(directory)/name);require(path.is_file(),"ordinary package member");result.append(path.relative_to(root).as_posix())
 return sorted(result)
def stable():
 for path in list(WATCH):read(Path(path))
def run(output,name,argv,timeout,stdin=None):
 root=output/"phases"/name;root.mkdir(parents=True,exist_ok=False)
 write(root/"request.json",encode({"argv":list(map(str,argv)),"timeout_seconds":timeout,"environment":{"PATH":""},"automatic_retry":False,"stdin":None if stdin is None else pin(stdin)}))
 if stdin is not None:write(root/"stdin.json",stdin)
 started=time.monotonic()
 with(root/"stdout").open("xb")as so,(root/"stderr").open("xb")as se:
  process=subprocess.run(list(map(str,argv)),input=stdin,stdout=so,stderr=se,cwd=output,env={"PATH":""},timeout=timeout,check=False)
 result={"exit_code":process.returncode,"seconds":time.monotonic()-started,"stdout":pin(read(root/"stdout")),"stderr":pin(read(root/"stderr")),"automatic_retry":False}
 write(root/"process.json",encode(result));require(process.returncode==0,name+" failed; original logs retained")
 print(json.dumps({"phase":name,"status":"PASS","exit_code":process.returncode}),flush=True);return result
def restore_record(item,path):
 encoded=read(relative(HERE,item["encoded"]["path"]),item["encoded"])
 require(encoded.endswith(b"\n")and b"\n"not in encoded[:-1],"one canonical base64 line")
 compressed=base64.b64decode(encoded[:-1],validate=True);require(pin(compressed)==item["compressed"],"complete compressed record")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(compressed,max_length=item["decoded"]["bytes"]+1)
 require(decoder.eof and not decoder.unused_data and pin(raw)==item["decoded"],"one exact complete record stream")
 write(path,raw);return parse(raw)
def main():
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"unoptimized Python -I -S -B required")
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--compiler",type=Path,required=True,help="Exact pinned HIA compiler executable")
 parser.add_argument("--linker",type=Path,required=True,help="Exact pinned HIA linker executable")
 parser.add_argument("--output",type=Path,required=True,help="New isolated output directory")
 parser.add_argument("--inputs-sha256",required=True,help="Exact PUBLIC_INPUTS.json SHA-256")
 args=parser.parse_args();compiler=clean(args.compiler.absolute());linker=clean(args.linker.absolute());output=clean(args.output.absolute())
 require(compiler.is_file()and linker.is_file()and not output.exists()and output!=HERE and HERE not in output.parents and output not in HERE.parents,"exact tools and separate absent output")
 raw=read(HERE/"PUBLIC_INPUTS.json",args.inputs_sha256);inputs=parse(raw)
 require(inputs["schema"]=="heptatorch.copy-ad-public-inputs.r43.v1"and members(HERE)==sorted(["PUBLIC_INPUTS.json"]+list(inputs["files"])),"exact public package membership")
 for name,expected in inputs["files"].items():read(relative(HERE,name),expected)
 controls=parse(read(relative(HERE,inputs["controls_inputs"]["path"]),inputs["controls_inputs"]))
 require(controls["schema"]=="heptatorch.copy-ad-controls22.r43.v1","exact controls contract")
 output.mkdir(parents=True,mode=0o700)
 write(output/"invocation.json",encode({"argv":sys.argv,"executable":sys.executable,"public_inputs":pin(raw),"automatic_retry":False}))
 report={"schema":"heptatorch.copy-ad-public-run.r43.v1","status":"RUNNING","public_inputs":pin(raw),"full_copy_contract_complete":False,"full_pytorch_rewrite_complete":False}
 try:
  entry=relative(HERE,inputs["entry_inputs"]["path"]).parent
  run(output,"source60-cold43",[sys.executable,"-I","-S","-B",entry/"build.py","--compiler",compiler,"--linker",linker,"--output",output/"build","--inputs-sha256",inputs["entry_inputs"]["sha256"]],1500)
  artifacts=parse(read(output/"build/ARTIFACTS.json"));built=parse(read(output/"build/REPORT.json"))
  require(artifacts["status"]=="PASS_EXACT_COLD43"and artifacts["native_processes"]==43 and artifacts["external_calls"]==32563 and artifacts["binary_identity"]==inputs["image"]and artifacts["repository_default_client_replaced"]is False,"exact actual rebuilt image")
  require(built["status"]=="PASS_SOURCE60_PINNED_TOOLS_COLD43"and built["all42_objects_and_complete_products_byte_identical"]and built["all14_limits_unchanged"],"complete original cold obligations")
  reference_path=output/"records/actual-torch-reference.json";producer_path=output/"records/source-producer-report.json"
  reference=restore_record(controls["records"]["reference"],reference_path);producer=restore_record(controls["records"]["producer"],producer_path)
  require(producer["status"]=="PASS_NATIVE_COLD_AND_FULL60_INVERSE","original whole60 inverse evidence")
  original_path=HERE/"controls/reference-request.json";original=parse(read(original_path))
  require(len(original["cases"])==len(reference["cases"])==22,"exact original22 cases")
  helpers=[{"path":str(HERE/"controls"/name),**inputs["files"]["controls/"+name]}for name in("owner_observer.py","owner_client.py","run.py")]
  controller=read(HERE/"controls/native_controller.py").decode();program=read(HERE/"controls/native_probe.py").decode()
  query={"output":str(output/"copy22"),"basis":artifacts["source"],"producer":{"path":str(producer_path),**pin(read(producer_path))},"image":artifacts["binary"],"image_pin":inputs["image"],"reference":{"path":str(reference_path),**pin(read(reference_path))},"original_request":str(original_path),"helpers":helpers,"cases":original["cases"],"program":program,"derivation":parse(read(HERE/"controls/PROBE_DERIVATION.json")),"controller":controller}
  run(output,"copyad22",[sys.executable,"-I","-S","-B",HERE/"controls/native_controller.py"],1200,encode(query))
  native_raw=read(output/"copy22/REPORT.json");native=parse(native_raw);actual_raw=read(output/"copy22/actual/REPORT.json");actual=parse(actual_raw)
  require(native["status"]=="PASS22"and native["cases"]==native["passed"]==22 and native["failed"]==[]and native["source_and_reference_unchanged"],"all strict original22 comparisons")
  require(len(native["comparisons"])==len(actual["cases"])==22 and all(c["pass"]and c["lifetime"]and c["wire_owner_replay"]and c["physical_effect"]["all8_and_all84_captured"]for c in native["comparisons"]),"all22 exact numerical, owner, lifetime and replay")
  require(members(HERE)==sorted(["PUBLIC_INPUTS.json"]+list(inputs["files"])),"public membership unchanged");stable()
  report.update(status="PASS_PUBLIC_SOURCE60_COLD43_AND_COPYAD22",source_files=60,client_modules=13,functions=3984,units=42,native_processes=43,external_calls=32563,headroom=205,image=inputs["image"],all42_objects_and_complete_products_byte_identical=True,all14_limits_unchanged=True,copy_cases=22,copy_passed=22,all22_full84_and8tables=True,all22_lifetime_and_wire_replay=True,native_report={"path":str(output/"copy22/REPORT.json"),**pin(native_raw)},actual_report={"path":str(output/"copy22/actual/REPORT.json"),**pin(actual_raw)},all_package_bytes_and_nine_fields_unchanged=True,repository_default_client_replaced=False,reference_is_frozen_actual_torch_2_15_0=True,reference_torch_reexecuted=False,other_same_image_regressions_are_separate_evidence=True,open_copy_domains=["F64 CopyBackward","tracked destination views / CopySlices","cross-dtype and broader dtype/device coverage","four exact Saved Version error texts","CopyBackward grad_fn naming"])
 except BaseException as error:
  report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
 result=write(output/"REPORT.json",encode(report));print(json.dumps({"status":report["status"],"report":result}),flush=True)
 return int(report["status"]!="PASS_PUBLIC_SOURCE60_COLD43_AND_COPYAD22")
if __name__=="__main__":raise SystemExit(main())
