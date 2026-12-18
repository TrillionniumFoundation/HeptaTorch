"""Archive complete finished source-admission outputs without executing any proof."""
import argparse,base64,gzip,hashlib,json,os,stat,tarfile
from pathlib import Path
def need(value,message):
 if not value:raise ValueError("source33 archive: "+message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def whole(path):
 path=Path(path);first=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(first.st_mode) and not path.is_symlink(),"canonical regular completed output")
 h=hashlib.sha256();size=0
 with path.open("rb") as handle:
  while True:
   raw=handle.read(1048576)
   if not raw:break
   h.update(raw);size+=len(raw)
 last=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(first)==fields(last) and size==first.st_size,"complete unchanged output")
 return dict(bytes=size,sha256=h.hexdigest())
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--spec",required=True,type=Path);args=ap.parse_args()
 spec_raw=args.spec.read_bytes();spec=json.loads(spec_raw)
 need(spec["schema"]=="heptatorch.original33-8773-complete-result-archive-spec.r153.v2","frozen archive spec")
 root=Path("/data/heptatorch-original35-8773-source33-r153-v2");out=root/"complete-archive-v2"
 need(spec["root"]==str(root) and not out.exists(),"fresh archive under fixed completed root")
 need(whole(Path(__file__).resolve())==spec["archive_controller"],"frozen archive source")
 execution_raw=(root/"execution-report.json").read_bytes();need(pin(execution_raw)==spec["execution_report"],"complete fixed actual execution")
 execution=json.loads(execution_raw)
 need(execution["schema"]=="heptatorch.original33-8773-complete-actual-source-execution.r153.v1" and execution["source_sha256"]==spec["source_sha256"] and execution["native_sha256"]==spec["native_sha256"],"actual source and image")
 need(execution["original_stages"]==33 and len(execution["stages"])==33 and execution["actual_exit_code"]==spec["actual_exit_code"],"all original stages and real completed exit")
 need(execution["failures"]==spec["failures"] and [row["name"] for row in execution["stages"]]==spec["ordered_stages"],"all original outcomes in original order")
 need(execution["native_executed"] is False and execution["Torch_executed"] is False and execution["original35_qualified"] is False,"source-only actual scope")
 expected={"execution-report.json":spec["execution_report"],"source33/report.json":execution["complete_original_report"],"source33.stdout":execution["stdout"],"source33.stderr":execution["stderr"],"spec.json":spec["original_execution_spec"],"controller.py":spec["original_execution_controller"]}
 for name,value in execution["complete_original_stage_outputs"].items():
  need(Path(name).name==name and name.endswith(".json"),"original stage result filename")
  expected["source33/"+name]=value
 expected["materialization.json"]=whole(root/"materialization.json")
 names=set(p.name for p in (root/"source33").iterdir())
 need(names=={"report.json"}|set(execution["complete_original_stage_outputs"]),"every original output covered once")
 for name,value in expected.items():need(whole(root/name)==value,"original entire file identity "+name)
 out.mkdir(mode=0o700)
 (out/"archive-spec.json").write_bytes(spec_raw)
 archive=out/"complete-results.tar.gz"
 with archive.open("xb") as raw:
  with gzip.GzipFile(filename="",mode="wb",fileobj=raw,mtime=0,compresslevel=9) as packed:
   with tarfile.open(mode="w|",fileobj=packed,format=tarfile.PAX_FORMAT) as tar:
    for name,value in sorted(expected.items()):
     info=tarfile.TarInfo(name);info.size=value["bytes"];info.mode=0o644;info.uid=0;info.gid=0;info.uname="";info.gname="";info.mtime=0
     with (root/name).open("rb") as source:tar.addfile(info,source)
 for name,value in expected.items():need(whole(root/name)==value,"every original file still unchanged "+name)
 need(args.spec.read_bytes()==spec_raw,"archive spec unchanged")
 parts=[];offset=0
 part_root=out/"transport";part_root.mkdir(mode=0o700)
 with archive.open("rb") as handle:
  while True:
   data=handle.read(45000)
   if not data:break
   encoded=base64.b64encode(data);name="part-%04d.base64"%len(parts)
   (part_root/name).write_bytes(encoded)
   need(base64.b64decode(encoded,validate=True)==data,"whole transport part roundtrip")
   parts.append(dict(path="transport/"+name,offset=offset,raw=pin(data),base64=pin(encoded)))
   offset+=len(data)
 need(offset==whole(archive)["bytes"],"entire archive represented by consecutive parts")
 report=dict(schema="heptatorch.original33-8773-complete-result-archive.r153.v2",status="PASS_COMPLETE_ORIGINAL33_RESULT_ARCHIVE",archive=whole(archive),archive_spec=pin(spec_raw),execution_report=spec["execution_report"],files=expected,file_count=len(expected),raw_file_bytes=sum(v["bytes"] for v in expected.values()),source_sha256=spec["source_sha256"],native_sha256=spec["native_sha256"],actual_exit_code=spec["actual_exit_code"],failures=spec["failures"],all_original_files_unchanged=True,original_proofs_reexecuted=False,native_executed=False,Torch_executed=False,original35_qualified=False,default_promoted=False)
 report["transport"]=dict(raw_chunk_bytes=45000,complete_binary_bytes=offset,parts=parts)
 (out/"index.json").write_bytes(enc(report))
 print(json.dumps({k:report[k] for k in ("status","archive","file_count","raw_file_bytes","actual_exit_code","failures")},sort_keys=True),flush=True)
if __name__=="__main__":main()
