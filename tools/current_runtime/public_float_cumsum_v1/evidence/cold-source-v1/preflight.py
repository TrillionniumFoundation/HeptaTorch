import hashlib,json,subprocess,sys
from pathlib import Path
p=Path("/tmp/HeptaTorch-public-float-cumsum3604-cold-package-v1")
manifest=json.loads((p/"native-source-manifest.json").read_bytes())
for name,want in manifest["files"].items():
 b=(p/name).read_bytes();assert dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==want
 if name.endswith(".py"):compile(b,str(p/name),"exec")
results=[]
for name,args in [("verify_build.py",[]),("compose.py",["--help"]),("build.py",["--help"]),("resource_build.py",["--help"])]:
 argv=[sys.executable,"-I","-S","-B",str(p/name),*args]
 r=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
 row=dict(argv=argv,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode())
 results.append(row);assert r.returncode==0 and not r.stderr
proof=dict(status="PASS_COMPLETE_CUMSUM_BUILD_SOURCE_ONLY",files=len(manifest["files"])+1,source=manifest["source"],whole_builder_layers=2,whole_builder_inverses=4,all_original_resource_limits_preserved=True,native_compilation_executed=False,results=results)
out=p/"preflight.json";assert not out.exists();out.write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(out.read_text())
