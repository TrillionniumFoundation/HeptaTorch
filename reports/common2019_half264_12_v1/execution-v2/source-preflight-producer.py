import ast,hashlib,json,os,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-execution-source-v2")
raw=sys.stdin.buffer.read();p=json.loads(raw)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(q):
 a=q.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not q.is_symlink()
 b=q.read_bytes();z=q.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"));return b
def function(text,name):
 lines=text.splitlines(keepends=True);node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return "".join(lines[node.lineno-1:node.end_lineno])
os.umask(0o022);ROOT.mkdir(exist_ok=False)
(ROOT/"producer.py").write_text(sys.argv[1]);(ROOT/"payload.json").write_bytes(raw)
driver=p["driver"].encode();authority=p["authority"].encode();der=p["derivation"]
assert len(driver)==14599 and sha(driver)=="d6657ebb336f4ad016278ae0278a4742f5886bfe5df9ec1e31432d9e3f9542f2"
assert len(authority)==10273 and sha(authority)=="25dcffcd2eabc2a22e2d0cce6066a72d1ca7c9fa252e3b4031e6bc208c29c1bc"
oldroot=Path("/home/qian-qi/heptatorch-1b03-half264-12-execution-source-v1")
old_driver=read(oldroot/"driver.py");old_authority=read(oldroot/"authority.json")
assert sha(old_driver)=="0fb37c2b78c78fcb662652d41e7c111f9d16d6a5e49f3608d8c9d6ae02dfa031"and sha(old_authority)=="8855fe606c939d754568f60d7192735671c7615f9b3d8a4fd444a9d6ed6ef573"
assert len(der["edits"])==1;edit=der["edits"][0]
assert driver.decode().count(edit["after"])==1 and driver.decode().replace(edit["after"],edit["before"])==old_driver.decode()
new=json.loads(authority);old=json.loads(old_authority)
assert old["preparation_status"]["status"]=="fulfilled"and new["preparation_status"]==old["preparation_status"]["value"]
assert new["preparation_streams"]==old["preparation_streams"]
scope={"json":json};exec(compile(function(driver.decode(),"unwrap"),"frozen-unwrap","exec"),scope)
unwrap=scope["unwrap"];state=unwrap(new["preparation_status"]);streams=unwrap(new["preparation_streams"])
assert state["job_id"]=="1a27b50ddf0-10ced-1e6db"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and len(streams["stdout"]["text"].encode())==374 and streams["stderr"]["text"]==""
retained={}
for group,job in (("half_logical264","1a27b5acf3a-10ced-1e743"),("half_transactions12","1a27b5ae4c9-10ced-1e744")):
 f=new["failed_launches"][group];status=unwrap(f["status"]);logs=unwrap(f["streams"])
 assert status["job_id"]==job and status["state"]=="failed"and status["exit_code"]==1 and status["output_complete"]and status["output_durable"]and status["terminal_publication_confirmed"]
 assert logs["stdout"]["eof"]and logs["stderr"]["eof"]and logs["stdout"]["text"]==""and len(logs["stderr"]["text"].encode())==618 and "KeyError: 'content'"in logs["stderr"]["text"]
 q=Path("/home/qian-qi/heptatorch-1b03-"+group+"-current2019-run-v1")
 assert {x.name for x in q.iterdir()}=={"driver.py","prepare-authority.json"}
 assert read(q/"driver.py")==old_driver and read(q/"prepare-authority.json")==old_authority
 retained[group]=dict(job_id=job,state="failed",exit_code=1,original_stdout_bytes=0,original_stderr_bytes=618,only_original_two_wrapper_files_present=True,native_execution_started=False)
for name in("sha","read","pin","dump","load","census","phase"):
 assert function(driver.decode(),name)==function(old_driver.decode(),name)
(ROOT/"driver.py").write_bytes(driver);(ROOT/"authority.json").write_bytes(authority)
(ROOT/"derivation.json").write_text(json.dumps(der,sort_keys=True,indent=2)+"\n")
report=dict(status="PASS_COMPLETE_WRAPPER_CORRECTION_AND_ACTUAL_AUTHORITY_INPUT_PRECHECK",whole_prior_driver_inverse_exact=True,source_change="new isolated output path only",authority_change="remove exactly one original fulfilled-result wrapper",original_status_and_stream_fields_unchanged=True,original_failed_launches=retained,original_test_sources_modified=False,original_budgets_modified=False,native_executed=False,Torch_executed=False,driver=dict(bytes=len(driver),sha256=sha(driver)),authority=dict(bytes=len(authority),sha256=sha(authority)))
(ROOT/"preflight.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
