import contextlib,hashlib,importlib.util,io,json,os,stat,sys,traceback
from pathlib import Path
def need(ok,message):
 if not ok: raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete physical input")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete physical input")
 return raw
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb") as stream:stream.write(raw)
 need(read(path)==raw,"full output readback")
 return pin(raw)
config=json.load(sys.stdin);root=Path(config["root"]);os.umask(0o022)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked Python flags")
root.mkdir(parents=True,exist_ok=False)
save(root/"request-config.json",config)
result={"schema":"heptatorch.common3692-native-package.actual-source-check.v1","status":"FAIL_RETAINED","compiler_executed":False,"linker_executed":False,"runtime_executed":False,"numerical_qualification_transferred":False}
try:
 parts=[]
 for row in config["parts"]:
  raw=read(row["path"]);need(pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]},"full transfer part")
  parts.append(raw)
 raw=b"".join(parts);need(pin(raw)==config["payload"],"complete payload pin")
 payload=json.loads(raw);need(payload["schema"]=="heptatorch.common3692.native-package-transport.v1","payload schema")
 package=root/"package";package.mkdir()
 need(len(payload["files"])==364,"complete364 source population")
 index={}
 for name,text in sorted(payload["files"].items()):
  relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts and str(relative)==name,"ordinary relative source")
  path=package/relative;path.parent.mkdir(parents=True,exist_ok=True);data=text.encode()
  with path.open("xb") as stream:stream.write(data)
  path.chmod(0o644);need(read(path)==data,"whole written input")
  index[name]=pin(data)
 save(root/"complete-inputs.json",index)
 spec=importlib.util.spec_from_file_location("complete_native_source_check",package/"verify_build.py")
 value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value)
 captured=io.StringIO()
 with contextlib.redirect_stdout(captured):value.main()
 stdout=captured.getvalue().encode()
 with (root/"verification.stdout").open("xb") as stream:stream.write(stdout)
 proof=json.loads(stdout);need(proof["status"]=="PASS_COMPLETE_CORE3692_BUILD_SOURCE_ONLY","complete original and successor build source gates")
 verification=save(root/"verification.json",proof)
 need(all(pin(read(package/name))==wanted for name,wanted in index.items()),"all364 actual input rereads")
 result.update(status="PASS_COMPLETE_CORE3692_NATIVE_PACKAGE_SOURCE_ONLY",verification=verification,
  source_files=364,producer_files=353,source=proof["exact_new_source"],whole_original_inverses=8,new_inverses=2,
  negative_controls=len(proof["source_corruption_controls"]),actual_CLIs=len(proof["actual_CLIs"]),
  verification_stdout=pin(stdout),all_inputs_unchanged=True,source_input_index=pin(read(root/"complete-inputs.json")))
except BaseException:
 result["error"]=traceback.format_exc()
save(root/"report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_COMPLETE_CORE3692_NATIVE_PACKAGE_SOURCE_ONLY")
