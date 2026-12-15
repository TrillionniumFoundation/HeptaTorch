import hashlib,json,os,sys,types
from pathlib import Path
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
os.umask(0o077)
stage=Path("/data/heptatorch-1b03-backward221-complete2069-archive-source-v1")
program=stage/"archive_backward221_complete2069_v1.py"
supervisor=Path("/home/qian-qi/heptatorch-1b03-run/repo/tests/current_runtime_process.py")
output=Path("/data/heptatorch-1b03-backward221-complete2069-archive-v1")
def identity(p):
 h=hashlib.sha256();n=0
 with Path(p).open("rb")as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 return dict(bytes=n,sha256=h.hexdigest())
assert identity(program)==dict(bytes=14178,sha256="9dc862c9ce6ad3019f5d07d769a841f4a8f8ec05046dbdde395a04bd0089f4bf")
assert identity(supervisor)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
raw=sys.stdin.buffer.read();payload=json.loads(raw)
assert payload["qualification_source_commit"]=="37d1a9b8f3ac38d4bcbe1750f166b31fd2801e02"
assert payload["launcher_source"]==sys.argv[1]
log=stage/"execution-v1";log.mkdir(exist_ok=False)
for fd,name in((1,"coordinator.stdout"),(2,"coordinator.stderr")):
 f=os.open(str(log/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.dup2(f,fd);os.close(f)
(log/"launcher.py").write_text(payload["launcher_source"])
(log/"payload.json").write_bytes(raw)
S=types.ModuleType("complete2069_archive_original_supervisor");S.__file__=str(supervisor)
exec(compile(supervisor.read_bytes(),str(supervisor),"exec",dont_inherit=True,optimize=0),S.__dict__)
argv=[sys.executable,"-I","-S","-B",str(program),"--payload",str(log/"payload.json")]
(log/"child").mkdir(exist_ok=False)
summary=dict(schema="heptatorch.typed-backward221.complete2069-archive-process.v1",status="RUNNING",argv=argv,program=identity(program),supervisor=identity(supervisor),launcher=identity(log/"launcher.py"),payload=identity(log/"payload.json"))
try:
 r=S.execute(argv,log/"child",13800,cwd=stage,mirror_stderr=False)
 assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
 assert not r.get("timed_out")and not r.get("execution_error")and not r["forced_cleanup"]and not r["cleanup_errors"]and not r["running_descendants_after_cleanup"]
 result=json.loads((output/"archive-readback.json").read_bytes())
 assert result["status"]=="PASS_COMPLETE2069_ALL_NATIVE_AND_RAW_ARCHIVE_BYTE_REPLAY"
 assert result["source_sha256"]=="3ccf2f4fe3d65179213d76ce161c9f3be2df52baffc017bbac2ec763f18f5296"
 assert result["native_sha256"]=="346f56cb878cc55b3df5186b1bb732b91d50f8e10fb321aa2949eec1de8aacf1"
 assert result["reference_cases"]==148 and result["inherited_reference_cases"]==136 and not result["missing_inputs"]
 assert result["every_member_compared_byte_for_byte_to_original"]and result["entire_gzip_stream_compared_byte_for_byte"]and result["entire_upload_parts_compared_byte_for_byte"]
 summary.update(status="PASS_SUPERVISED_COMPLETE2069_RAW_ARCHIVE_AND_FULL_BYTE_REPLAY",process_receipt=identity(log/"child/runner.json"),archive_receipt=identity(output/"archive-readback.json"),archive=result["archive"],upload_parts=result["upload_parts"],members=result["members"],regular_files=result["regular_files"],uncompressed_file_bytes=result["uncompressed_file_bytes"],archive_github_upload_pending=True)
except BaseException as e:
 summary.update(status="FAIL_COMPLETE2069_RAW_ARCHIVE_PROCESS",error=type(e).__name__+": "+str(e))
 raise
finally:
 with(log/"summary.json").open("x")as f:json.dump(summary,f,sort_keys=True,indent=2);f.write("\n")
