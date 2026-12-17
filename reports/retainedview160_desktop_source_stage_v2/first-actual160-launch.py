import hashlib,importlib.util,inspect,json
from pathlib import Path
root=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v2/reference160-launch-v1")
root.mkdir(exist_ok=False)
path=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v2/repository/tests/fixed_torch_ci_v2/basis-process.py")
raw=path.read_bytes()
if len(raw)!=9586 or hashlib.sha256(raw).hexdigest()!="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523":raise ValueError("whole fixed original native/reference supervisor")
spec=importlib.util.spec_from_file_location("retained160_launch_whole_process",path)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=["/usr/bin/python3","-I","-S","-B","/data/heptatorch-native-retainedview2748-normal160-execution-v2/repository/tests/typed_retained_view160_v1/run.py","--repository","/data/heptatorch-native-retainedview2748-normal160-execution-v2/repository","--basis-restored","/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored","--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json","--environment-sha256","0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0","--source-manifest-sha256","1a714ae33b6df705ec7361744c52530ae26668c22cd713ac2358550bbc167d08","--output","/data/heptatorch-native-retainedview2748-normal160-execution-v2/reference160"]
directory=root/"process";directory.mkdir()
kwargs=dict(cwd=Path("/data/heptatorch-native-retainedview2748-normal160-execution-v2"),mirror_stderr=True)
inspect.signature(process.execute).bind(command,directory,4000,**kwargs)
(root/"request-intent.json").write_text(json.dumps(dict(argv=command,cwd=str(kwargs["cwd"]),timeout_seconds=4000,source=dict(bytes=9586,sha256=hashlib.sha256(raw).hexdigest()),supervisor_signature_preflight=True),sort_keys=True,indent=2)+"\n")
receipt=process.execute(command,directory,4000,**kwargs)
print(json.dumps(dict(event="RETAINED_VIEW160_REFERENCE_SUPERVISOR_TERMINAL",receipt=receipt),sort_keys=True),flush=True)
raise SystemExit(0 if receipt["exit_code"]==0 and not receipt["forced_cleanup"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] else 1)
