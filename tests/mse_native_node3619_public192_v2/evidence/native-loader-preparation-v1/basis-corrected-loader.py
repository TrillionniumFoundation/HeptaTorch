from pathlib import Path
import hashlib,json,os,sys,urllib.request
ROOT=Path("/tmp/HeptaTorch-mse-loss3619-public192-git-stage-H-v3")
COMMIT="f67fdf1d05e516c0b8d40699a1872707d93e796b"
BASE="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/tests/mse_native_node3619_public192_v1/factory-v1/"
FILES={"factory.py":{"bytes":17284,"sha256":"8748734e31a5deb673fd9cfcb4266127060ca5d357b5bda24e47c0d365abac5a"},"source_check.py":{"bytes":4347,"sha256":"ad7636d5bae7420073c740d21e6a51da247917448a513bd5e1296d16b64b131e"},"basis-controller-template.py":{"bytes":4381,"sha256":"87452a99f87ed3d21acfba2d040c9ba598390e6498d221d9b02d6cd5ad657ee7"},"source-lock.json":{"bytes":995,"sha256":"98613ea59ba1efddf0fdf55a8cac6c3763efe7a3e1d2b7b20519c5e11077923c"},"README.md":{"bytes":675,"sha256":"fdf474a948c5de9359bb5595400814ab7c8edf4e6f04d72e29ec2d754d9a4082"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
OLD_ROOTS=("/tmp/HeptaTorch-mse-loss3619-public192-git-stage-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-preparation-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v2")
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor original native outputs must remain absent"
ROOT.mkdir(exist_ok=False)
for name,want in sorted(FILES.items()):
 with urllib.request.urlopen(BASE+name,timeout=120) as response:raw=response.read(want["bytes"]+1)
 assert pin(raw)==want,"complete immutable factory input"
 path=ROOT/name
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw and path.stat().st_nlink==1 and not path.is_symlink()
with (ROOT/"stage.json").open("x") as f:json.dump(dict(source_commit=COMMIT,files=FILES,whole_inputs_read_back=True),f,sort_keys=True,indent=2)
argv=[sys.executable,"-I","-S","-B",str(ROOT/"factory.py"),"--basis","/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","--build-output","/tmp/HeptaTorch-mse-loss3619-native-H-v2/native-sampled-v1","--output","/tmp/HeptaTorch-mse-loss3619-public192-preparation-H-v3","--checker",str(ROOT/"source_check.py"),"--controller-template",str(ROOT/"basis-controller-template.py"),"--native-output","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v3","--execute"]
with (ROOT/"factory-request.json").open("x") as f:json.dump(dict(argv=argv,cold_job_id="1a28b2d3ce1-774e-6697",native_not_rebuilt=True),f,sort_keys=True,indent=2)
print(json.dumps(dict(status="PASS_WHOLE_IMMUTABLE_PUBLIC192_FACTORY_STAGE",source_commit=COMMIT,source_files=len(FILES))),flush=True)
assert argv[argv.index("--basis")+1]=="/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","original complete 3608 observer basis must be retained"
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor output roots remain absent before execution"
os.execv(sys.executable,argv)
