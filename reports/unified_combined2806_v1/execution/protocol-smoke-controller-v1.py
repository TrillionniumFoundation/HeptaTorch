import pathlib,json,hashlib,importlib.util,inspect,sys
root=pathlib.Path("/tmp/heptatorch-combined2806-profile-r52-v1")
path=root/"repository/tools/current_runtime/combined_matmul2806_v1/leaf/process.py"
assert hashlib.sha256(path.read_bytes()).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
s=importlib.util.spec_from_file_location("profile_smoke_supervisor",path);p=importlib.util.module_from_spec(s);sys.modules[s.name]=p;s.loader.exec_module(p)
folder=root/"protocol-smoke-authority-v1";folder.mkdir(exist_ok=False)
command=[sys.executable,"-I","-S","-B",str(root/"protocol-smoke-source-v1/run.py")]
(folder/"request.json").write_text(json.dumps({"argv":command,"cwd":str(root),"timeout_seconds":300},sort_keys=True,indent=2)+"\n")
inspect.signature(p.execute).bind(command,folder,300,cwd=root,mirror_stderr=True)
r=p.execute(command,folder,300,cwd=root,mirror_stderr=True)
assert r["argv"]==command and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("timed_out") and not r.get("execution_error") and not r.get("cleanup_errors") and not r.get("terminated_process_groups") and not r.get("running_descendants_after_cleanup")
print(json.dumps(r,sort_keys=True))
