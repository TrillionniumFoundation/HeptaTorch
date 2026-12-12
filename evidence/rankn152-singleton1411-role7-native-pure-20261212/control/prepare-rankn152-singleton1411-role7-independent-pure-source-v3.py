#!/usr/bin/env python3
"""Install independent role7 pure binding and check actual transport headers only."""
from pathlib import Path
import hashlib,importlib.util,json,stat,sys,time,traceback
P=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-source-payload-v3.json")
PIN="1a3f8b57b9f5ec1bb3f30eace2a296b1b69b09eebeeaa53850c8bc42c24a8ca5"
O=Path("/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton1411-role7-pure-binding-source-v3")
READS={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();b=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(b)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"whole stable input "+str(path))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in READS or READS[str(path)]==row,"one immutable input");READS[str(path)]=row;return raw
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(0o644);need(read(path,sha(raw))==raw,"installed bytes")
def dump(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(path,pin,name):
 raw=read(path,pin);m=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path));sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp","resource.prlimit","resource.setrlimit"):raise RuntimeError("SOURCE-only: no execution or resource changes")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("SOURCE-only: no Torch")
def main():
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"isolated fixed312 SOURCE")
 sys.addaudithook(deny);start=time.monotonic();read(Path(__file__));payload=json.loads(read(P,PIN));q=Path(payload["directory"])
 need(payload["output"]==str(O)and len(payload["files"])==5 and len(payload["origin_copies"])==22,"new pure5 plus complete immutable22")
 q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False)
 try:
  names=set()
  for row in payload["origin_copies"]:
   name=row["name"];need(name.startswith("origins/original-22/")and".."not in Path(name).parts and name not in names,"exact original source copy destination");names.add(name)
   raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"],"whole old source length");write(q/name,raw)
  for row in payload["files"]:
   name=row["name"];need(not Path(name).is_absolute()and".."not in Path(name).parts and name not in names,"exact new source destination");names.add(name)
   raw=row["text"].encode();need(sha(raw)==row["sha256"]and len(raw)==row["bytes"],"whole source payload")
   if name.endswith(".py"):compile(raw,str(q/name),"exec",dont_inherit=True,optimize=0)
   write(q/name,raw)
  need(len(names)==27 and {str(f.relative_to(q))for f in q.rglob("*")if f.is_file()}==names,"complete installed27 census")
  c_raw=read(q/"source-contract.json");c=json.loads(c_raw)
  for name,pin in c["local_inputs"].items():read(q/name,pin)
  original=Path(payload["old_directory"]);read(original/"source-contract.json",payload["old_contract_sha256"])
  authority_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-native-v2-actual-authority.json")
  authority=json.loads(read(authority_path,"d005a5b1c728ed646b4e47c20860cabc1bb73ba411e9faf54ad9293bd23a404a"))
  parser=module(original/"authority.py","6637bbf920e8df1f5392bf77ab82a80bc42a39f6c8d73332a6054aba627d8c7a","role7_original_H_authority_parser_for_source")
  terminal,streams=parser.complete_h_authority(authority["terminal"],[authority["output"]],payload["actual_native_job_id"])
  emitted=json.loads(streams["stdout"].decode().splitlines()[-1]);need(streams["stderr"]==b""and emitted["report_sha256"]==c["original_native_report_sha256"],"actual successful native complete H bound")
  read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-original-role7-pure-v2-actual-failure-authority.json"),"6854ec199294e14ca8456b6dd9a5fbc3e1b9129fa2979141eb0b8c9842a0d139")
  read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/rankn152-singleton1411-role7-pure-v2-transport-identity-diagnosis.json"),"d4cc9b2755506fce9e0f414b2afc8cc1d8133f7c7a5b7c15870941a80adcc8b0")
  controls=module(q/"source_controls.py",c["local_inputs"]["source_controls.py"],"role7_pure_v3_complete_source_controls")
  result=controls.check(O/"controls")
  need(result["negative_transport_controls"]==26 and result["actual_complete_transport_rows"]==25 and result["frames_consumed"]==0 and result["native_or_Torch_executed"]is False,"exact source-only control scope")
  for row in payload["origin_copies"]:need(read(row["path"],row["sha256"])==read(q/row["name"],row["sha256"]),"all native22 still exact")
  for path,row in list(READS.items()):read(path,row["sha256"])
  dump(O/"input-manifest.json",READS)
  summary=dict(status="PASS_ROLE7_PURE_V3_COMPLETE_BINDING_INVERSES_REAL_TRANSPORT_CONTROLS_SOURCE_ONLY",source_directory=str(q),source_contract_sha256=sha(c_raw),reader_sha256=c["local_inputs"]["read_record.py"],physical_reader_sha256=c["local_inputs"]["physical_replay.py"],source_controls_sha256=c["local_inputs"]["source_controls.py"],source_controls_report_sha256=sha(read(O/"controls/report.json")),source_files=27,original22_complete_bytes_preserved=True,whole_physical_reader_identity_edits=2,whole_reader_inverse_edits=5,actual_transport_initialization=1,actual_transport_rows=25,transport_refusals=26,old_wrong_image_reader_refusal=1,wrong_pure_contract_refusal=1,source_sha256=c["source_sha256"],native_sha256=c["native_sha256"],actual_native_job_id=payload["actual_native_job_id"],original_native_H_complete=True,old_pure_failure_job_id="1a269f9bc96-10ced-e61c",original_native_inputs_unchanged=True,native_or_Torch_executed=False,Owner_tensor_predicates_replayed=False,frames_consumed=0,input_manifest_sha256=sha(read(O/"input-manifest.json")),seconds=time.monotonic()-start)
  dump(O/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  dump(O/"failure.json",dict(status="FAIL_PURE_BINDING_SOURCE_ONLY",traceback=traceback.format_exc(),native_or_Torch_executed=False));raise
if __name__=="__main__":main()
