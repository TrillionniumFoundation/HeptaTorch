import hashlib,importlib.util,inspect,json
from pathlib import Path
ROOT=Path("/data/heptatorch-native-retainedview2748-normal304-execution-v1")
SOURCE=Path("/data/heptatorch-native-retainedview2748-normal304-execution-v1/source/tests/typed_retained_view2748_native_v1")
REPO=Path("/data/heptatorch-native2743-normal144-execution-v2/repository")
manifest=(SOURCE/"source-manifest.json").read_bytes()
if hashlib.sha256(manifest).hexdigest()!="571f20ed6f1f16d9e23721bb0ff9ddb012d3b5804cb5374e9c78a4c0d19e7c06":raise ValueError("complete exact source manifest")
path=REPO/"tests/fixed_torch_ci_v2/basis-process.py";raw=path.read_bytes()
if len(raw)!=9586 or hashlib.sha256(raw).hexdigest()!="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523":raise ValueError("whole original supervisor")
spec=importlib.util.spec_from_file_location("exact2748_direct96_original_process",path)
process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
command=["/usr/bin/python3","-I","-S","-B",str(SOURCE/"run.py"),
 "--repository",str(REPO),"--paired","/data/heptatorch-native-retainedview2748-paired-v1/paired",
 "--basis-restored","/data/heptatorch-root26f138-r33-native2743/normal4-basis-restored",
 "--actual","/data/heptatorch-native2743-normal144-execution-v2/reference96","--family","directview96",
 "--output",str(ROOT/"native96"),"--source-manifest-sha256","571f20ed6f1f16d9e23721bb0ff9ddb012d3b5804cb5374e9c78a4c0d19e7c06"]
directory=ROOT/"native96-launch";directory.mkdir(exist_ok=False)
kwargs=dict(cwd=ROOT,mirror_stderr=True)
inspect.signature(process.execute).bind(command,directory,8500,**kwargs)
(directory/"request-intent.json").write_text(json.dumps(dict(argv=command,cwd=str(ROOT),timeout_seconds=8500,source_manifest_sha256="571f20ed6f1f16d9e23721bb0ff9ddb012d3b5804cb5374e9c78a4c0d19e7c06"),sort_keys=True,indent=2)+"\n")
receipt=process.execute(command,directory,8500,**kwargs)
print(json.dumps(dict(event="EXACT2748_DIRECT96_NATIVE_AND_PURE_TERMINAL",receipt=receipt),sort_keys=True),flush=True)
raise SystemExit(0 if receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] else 1)
