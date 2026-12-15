import ast,hashlib,json,os,stat,sys
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
P=json.loads(sys.stdin.read())
R=Path("/home/qian-qi/heptatorch-1b03-half12-execution-source-v3")
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns);return b
def sha(b):return hashlib.sha256(b).hexdigest()
def unwrap(x):return x.get("structuredContent")or json.loads(next(v["text"]for v in x["content"]if v["type"]=="text"))
old=read(Path("/home/qian-qi/heptatorch-1b03-half264-12-execution-source-v2/driver.py"));assert sha(old)=="d6657ebb336f4ad016278ae0278a4742f5886bfe5df9ec1e31432d9e3f9542f2"
new=P["driver"].encode();assert old.count(P["edit"]["before"].encode())==1 and new.replace(P["edit"]["after"].encode(),P["edit"]["before"].encode())==old
for key in ("driver","authority"):assert len(P[key].encode())==P["pin"][key]["bytes"]and sha(P[key].encode())==P["pin"][key]["sha256"]
A=json.loads(P["authority"]);F=A["previous_actual_timeout"]
s=unwrap(F["external_status"]);assert s["job_id"]=="1a27b616dfb-10ced-1e786"and s["state"]=="failed"and s["exit_code"]==1 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
l=unwrap(F["complete_streams"]);assert l["stdout"]["eof"]and l["stderr"]["eof"]and l["stdout"]["size"]==1389 and l["stderr"]["size"]==0
for key in ("report","child"):
 v=F[key];b=read(Path(v["path"]));assert b==v["text"].encode()and sha(b)==v["sha256"]and len(b)==v["size"]
assert json.loads(F["report"]["text"])["status"]=="FAIL"
child=json.loads(F["child"]["text"]);assert child["timeout_seconds"]==600 and child["timed_out"]and child["exit_code"]==-9 and not child["running_descendants_after_cleanup"]and not child["cleanup_errors"]
for value in A["completed_competing_jobs"].values():
 s=unwrap(value);assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["terminal_publication_confirmed"]
assert not Path(A["new_execution_resources"]["new_output"]).exists()
ast.parse(new);ast.parse(old)
os.umask(0o022);R.mkdir(exist_ok=False)
(R/"producer.py").write_text(sys.argv[1]);(R/"driver.py").write_bytes(new);(R/"authority.json").write_text(P["authority"]);(R/"upstream-v2-driver.py").write_bytes(old)
derivation=dict(status="PASS_OUTPUT_ONLY_WHOLE_DRIVER_INVERSE_AND_RECORDED_RESOURCE_CHANGE",upstream_driver_sha256=sha(old),new_driver=P["pin"]["driver"],new_authority=P["pin"]["authority"],exact_single_source_edit=P["edit"],whole_source_inverse_exact=True,original_600_second_budget_unchanged=True,complete_original_entry_unchanged=True,previous_actual_timeout_preserved=True,resources=A["new_execution_resources"],native_executed=False,Torch_executed=False)
(R/"source-admission.json").write_text(json.dumps(derivation,sort_keys=True,indent=2)+"\n")
for key,name in (("driver","driver.py"),("authority","authority.json")):assert read(R/name)==P[key].encode()
print(json.dumps(derivation,sort_keys=True))
