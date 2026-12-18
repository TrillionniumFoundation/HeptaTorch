from pathlib import Path
import hashlib,json,os,sys,urllib.request
ROOT=Path("/tmp/HeptaTorch-mse-loss3619-public192-pure-git-stage-H-v1")
COMMIT="d2ba2bcc5540350af35dda116ed553cec55864f7"
BASE="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/tests/mse_native_node3619_public192_v1/pure-factory-v1/"
FILES={"factory.py":{"bytes":9401,"sha256":"28362b56f3ef3203e8a8b1dbb6d6a44cb010bccca78f2c28c1682dbae5023a4b"},"basis-controller-template.py":{"bytes":5290,"sha256":"df48d425e8c0f588e3e3e0d8a0a6d9372138a7c2eab3ea858aeff139105ed15f"},"previous-compare.py":{"bytes":14827,"sha256":"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f"},"basis-compare.py":{"bytes":14817,"sha256":"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"},"previous-inverse.json":{"bytes":2337,"sha256":"c5f860554700587a028b641856749350e52c63e51ddfa315ce86416aa487b14f"},"source-lock.json":{"bytes":1102,"sha256":"672ab86b42ab3daa2d1e15fc4b5e39c325bd41b6d78ad40924fcf10131578e71"},"README.md":{"bytes":1017,"sha256":"cba970e7b354b66b58c56a04fd7ef5c56df350e543c5355e15e06f7151c5d0c6"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
ROOT.mkdir(exist_ok=False)
for name,want in sorted(FILES.items()):
 with urllib.request.urlopen(BASE+name,timeout=120) as response:raw=response.read(want["bytes"]+1)
 assert pin(raw)==want,"complete immutable pure factory input"
 path=ROOT/name
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw and path.stat().st_nlink==1 and not path.is_symlink()
argv=[sys.executable,"-I","-S","-B",str(ROOT/"factory.py"),"--native-root","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v3","--preparation","/tmp/HeptaTorch-mse-loss3619-public192-pure-preparation-H-v1","--output","/tmp/HeptaTorch-mse-loss3619-public192-pure-H-v1","--execute"]
with (ROOT/"factory-request.json").open("x") as f:json.dump(dict(argv=argv,source_commit=COMMIT,files=FILES,native_job_id="1a28b5ecbbb-774e-6736",reference_job_id="1a28b0ad578-774e-6562",native_or_reference_reexecuted=False),f,sort_keys=True,indent=2)
print(json.dumps(dict(status="PASS_WHOLE_IMMUTABLE_PUBLIC192_PURE_FACTORY_STAGE",source_commit=COMMIT,source_files=len(FILES))),flush=True)
os.execv(sys.executable,argv)
