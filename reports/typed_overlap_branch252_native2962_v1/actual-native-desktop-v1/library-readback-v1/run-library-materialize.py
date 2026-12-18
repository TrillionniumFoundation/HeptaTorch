from pathlib import Path
import hashlib,json,os,subprocess,sys,time
ROOT=Path("/dev/shm/heptatorch-branch252-transport-readback-c10d-v1")
transfer_path=ROOT/"private-library-transfer.json";transfer_path.chmod(0o600)
transfer=json.loads(transfer_path.read_bytes())
assert transfer["file_id"]=="file_00000000ced082128066e6aeb52e3f2c"
assert transfer["library_file_id"]=="libfile_fde3_f-593e62425bfc81918c4246f4d2aec340_8da960a3c0b48191a74898256d846263"
skill=Path("/home/agent/.codex/plugins/cache/openai-curated-remote/openai-library/0.1.94/skills/library/SKILL.md")
helper=skill.parent/"scripts/library_file_transfer.py";assert skill.is_file() and helper.is_file()
destination=Path("/workspace/scratch/c10d27f434b9/branch252-native2962-library-materialization-v1")/transfer["file_name"]
kind="apply-xattrs" if transfer.get("workspace_path") else "materialize"
if transfer.get("workspace_path"):destination=Path(transfer["workspace_path"])
args=[sys.executable,"-B",str(helper),kind,str(destination),"--expected-sha256","3710c9df659b68556681036d97877c0dc877d23464ddc9a8c7215f400d799ba0"]
start=time.monotonic()
result=subprocess.run(args,input=json.dumps(transfer).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300)
(ROOT/"library-helper.stdout").write_bytes(result.stdout);(ROOT/"library-helper.stderr").write_bytes(result.stderr)
out={"status":"PASS" if result.returncode==0 else "FAIL","argv":args,"exit_code":result.returncode,"elapsed_seconds":time.monotonic()-start,"stdout":{"bytes":len(result.stdout),"sha256":hashlib.sha256(result.stdout).hexdigest()},"stderr":{"bytes":len(result.stderr),"sha256":hashlib.sha256(result.stderr).hexdigest()},"stdout_EOF":True,"stderr_EOF":True,"library_file_id":transfer["library_file_id"],"file_id":transfer["file_id"],"file_name":transfer["file_name"],"version":transfer["current_version_number"],"destination":str(destination)}
(ROOT/"library-helper-terminal.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
print(json.dumps(out,sort_keys=True),flush=True)
raise SystemExit(result.returncode)
