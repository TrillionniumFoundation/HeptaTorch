import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
from types import SimpleNamespace
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
 raw=path.read_bytes();b=path.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return raw
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb") as stream:stream.write(raw)
 need(read(path)==raw,"whole output readback");return pin(raw)
config=json.load(sys.stdin);root=Path(config["root"]);package=Path(config["package"]);source=Path(config["source"])
os.umask(0o022);root.mkdir(parents=True,exist_ok=False);save(root/"request-config.json",config)
result={"schema":"heptatorch.common3692-native-package.actual-physical-source-admission.v1","status":"FAIL_RETAINED","compiler_executed":False,"linker_executed":False,"runtime_executed":False,"numerical_qualification_transferred":False}
inputs={}
try:
 def admit(path,want=None):
  raw=read(path);actual=pin(raw);need(want is None or actual==want,"complete pinned physical input")
  inputs[str(Path(path).resolve())]=actual;return raw
 raw=admit(package/"build.py",config["builder"]);text=raw.decode()
 start="        spec=importlib.util.spec_from_file_location('core3692_v6_complete_source_admission',HERE/'source_admission.py')\n"
 end="        part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';units=a.output/'partition'\n"
 need(text.count(start)==1 and text.count(end)==1,"unique full current admission boundaries")
 section=text[text.index(start):text.index(end)]
 need(all(not line or line.startswith("        ") for line in section.splitlines()),"whole admission indentation")
 code="\n".join(line[8:] if line else line for line in section.splitlines())+"\n"
 with (root/"entire-build-source-admission.py").open("xb") as stream:stream.write(code.encode())
 spec=importlib.util.spec_from_file_location("common3692_complete_builder",package/"build.py")
 value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
 scope=dict(vars(value));scope.update(a=SimpleNamespace(output=root),source=source,admit=admit)
 exec(compile(code,str(root/"entire-build-source-admission.py"),"exec"),scope)
 full=read(root/"complete-source-admission.json");proof=json.loads(full)
 need(proof["status"]=="PASS_COMPLETE_FRESH3692_AND_ALL_ORIGINAL_SOURCE_PROOFS" and
      scope["successor"]["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and
      scope["proof"]["status"]=="PASS_COMPLETE_CORE3670_SOURCE_ONLY","all successor and original full source gates reached")
 save(root/"complete-inputs.json",inputs)
 need(all(pin(read(path))==wanted for path,wanted in inputs.items()),"all whole actual inputs reread")
 result.update(status="PASS_ENTIRE3692_BUILDER_SOURCE_ADMISSION_ON_ACTUAL_SOURCE",
  source=proof["source"],source_proof=proof["source_proof"],complete_source_admission=pin(full),
  original3675_gate_executed=True,original3670_gate_executed=True,corrected_ND35_controls_executed=True,
  source_gate_code=pin(code.encode()),complete_input_count=len(inputs),all_inputs_unchanged=True)
except BaseException:result["error"]=traceback.format_exc()
save(root/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_ENTIRE3692_BUILDER_SOURCE_ADMISSION_ON_ACTUAL_SOURCE")
