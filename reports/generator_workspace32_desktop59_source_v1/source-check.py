import hashlib,json,os,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
package=Path("/home/agent/heptatorch-generator131-r3-v6/desktop59-source-v1")
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
raw=(package/"source.py").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="641df9b97ddbcf84391970e84009a9056989ecb3b0efe6d5ac27d11f2e688a2e"
m=types.ModuleType("actual_desktop_source");m.__file__=str(package/"source.py")
exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
inputs,proof=m.verify("bd5c909e7f52f49e6365efd18b78538e9c4dd87f1baa3e4623b28c6716666d59")
raw=(package/"basis-process.py").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
p=types.ModuleType("actual_process");p.__file__=str(package/"basis-process.py")
exec(compile(raw,p.__file__,"exec",dont_inherit=True,optimize=0),p.__dict__)
directory=HERE/"real-help";directory.mkdir()
command=[sys.executable,"-I","-S","-B",str(package/"run.py"),"--help"]
(directory/"request.json").write_text(json.dumps(dict(argv=command,cwd=str(HERE),timeout_seconds=60),sort_keys=True,indent=2)+"\n")
receipt=p.execute(command,directory,60,cwd=HERE,mirror_stderr=False)
assert receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0
assert not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"] and not receipt.get("execution_error") and not receipt.get("timed_out")
assert m.verify("bd5c909e7f52f49e6365efd18b78538e9c4dd87f1baa3e4623b28c6716666d59")== (inputs,proof)
report=dict(status="PASS_ALL8_DESKTOP_SOURCES_WHOLE_ORIGINAL_INVERSE_AND_REAL_CLI",
 actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv)),producer_inputs=inputs,
 whole_original_source_inverse=proof,CLI_process=receipt,Git_checkouts_created=False,
 native_executed=False,Torch_executed=False,original59_qualified=False,
 source_index_sha256="bd5c909e7f52f49e6365efd18b78538e9c4dd87f1baa3e4623b28c6716666d59")
(HERE/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],source_files=len(inputs),original_need_ASTs=proof["original_need_calls"],changed_original_functions=proof["changed_original_functions"]),sort_keys=True))
