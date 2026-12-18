from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,urllib.request
ROOT=Path("/tmp/HeptaTorch-mse-rank3619-public192-git-stage-H-v1")
COLD_JOB_ID="__ACTUAL_COLD_JOB_ID__"
COMMIT="1bca018437627b81160b69ca267969b5e800f3cd"
BASE="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/tests/mse_native_node3619_public192_v2/rank-factory-preparation-v1/"
FILES={"basis/native-factory.py":{"bytes":17284,"sha256":"8748734e31a5deb673fd9cfcb4266127060ca5d357b5bda24e47c0d365abac5a"},"templates/native-factory.py":{"bytes":25031,"sha256":"074e9f12128ec67b2b74fe754edaebbb59cf918424f2b883792033e11357e66b"},"basis/source-check.py":{"bytes":4347,"sha256":"ad7636d5bae7420073c740d21e6a51da247917448a513bd5e1296d16b64b131e"},"templates/source-check.py":{"bytes":4311,"sha256":"b8e5c65702c8023fb8c5fc0ce44bb5c63ef51a7daef801f5a8c7389f22a14a8a"},"basis/pure-factory.py":{"bytes":9401,"sha256":"28362b56f3ef3203e8a8b1dbb6d6a44cb010bccca78f2c28c1682dbae5023a4b"},"templates/pure-factory.py":{"bytes":9365,"sha256":"9866f129a4195819c106fcbf4d6ad3ce2fdbe10c465991aadb2e8169a4ca25ed"},"basis/native-controller.py":{"bytes":4381,"sha256":"87452a99f87ed3d21acfba2d040c9ba598390e6498d221d9b02d6cd5ad657ee7"},"basis/pure-controller.py":{"bytes":5290,"sha256":"df48d425e8c0f588e3e3e0d8a0a6d9372138a7c2eab3ea858aeff139105ed15f"},"basis/basis-compare.py":{"bytes":14817,"sha256":"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"},"basis/previous-compare.py":{"bytes":14827,"sha256":"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f"},"basis/previous-inverse.json":{"bytes":2337,"sha256":"c5f860554700587a028b641856749350e52c63e51ddfa315ce86416aa487b14f"},"basis/native-source-lock.json":{"bytes":995,"sha256":"98613ea59ba1efddf0fdf55a8cac6c3763efe7a3e1d2b7b20519c5e11077923c"},"basis/pure-source-lock.json":{"bytes":1102,"sha256":"672ab86b42ab3daa2d1e15fc4b5e39c325bd41b6d78ad40924fcf10131578e71"},"whole-factory-inverses.json":{"bytes":12792,"sha256":"5151b1b90e2e2b98fe13f7475da6f204fdc1d42945ad12b0bda162d52a521146"},"rank-admission.py":{"bytes":3712,"sha256":"636b8487cc554094c91ff121136783b6a85d4f182cb215eac94cdf23a422a2ee"},"actual-source-proof.json":{"bytes":117308,"sha256":"bedb43be59e786c76ba7f8979ab4a5a29167a27b4695e790b2ffc1fc92e4b87b"},"verify.py":{"bytes":4565,"sha256":"1f8246fa34ca0f3886f42172ad0b389e4208c687c8acd101b5eb1b4c6c398f49"},"bind.py":{"bytes":5747,"sha256":"af167bdddbfd7186eca7a833ee66108d52f2f8871504b88acafa17802a852118"},"README.md":{"bytes":1181,"sha256":"60d952edf92f96040cc2956b01b65b65802eb7edcf0100721c5253fd28d5e287"},"source-lock.json":{"bytes":3166,"sha256":"883ea2a61045ff251a5398ae262100ac4c8092bb4aaa134096390d3815591851"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
OLD_ROOTS=("/tmp/HeptaTorch-mse-loss3619-public192-git-stage-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-preparation-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v2")
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor original native outputs must remain absent"
ROOT.mkdir(exist_ok=False)
for name,want in sorted(FILES.items()):
 with urllib.request.urlopen(BASE+name,timeout=120) as response:raw=response.read(want["bytes"]+1)
 assert pin(raw)==want,"complete immutable factory input"
 path=ROOT/name;path.parent.mkdir(parents=True,exist_ok=True)
 if name.endswith(".py"):ast.parse(raw,filename=name)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw and path.stat().st_nlink==1 and not path.is_symlink()
with (ROOT/"stage.json").open("x") as f:json.dump(dict(source_commit=COMMIT,files=FILES,whole_inputs_read_back=True),f,sort_keys=True,indent=2)
assert COLD_JOB_ID!="__ACTUAL_COLD_JOB_ID__","actual successful cold identity required before dispatch"
BUILD=Path("/tmp/HeptaTorch-mse-loss3619-rank-native-H-v1/native-sampled-v1")
BOUND=ROOT/"bound"
binding_argv=[sys.executable,"-I","-S","-B",str(ROOT/"bind.py"),"--build-output",str(BUILD),"--output",str(BOUND),"--cold-job-id",COLD_JOB_ID]
with (ROOT/"binding-request.json").open("x") as f:json.dump(dict(argv=binding_argv,timeout_seconds=1200),f,sort_keys=True,indent=2)
binding=subprocess.run(binding_argv,cwd=ROOT,capture_output=True,timeout=1200,check=False)
for stream,data in (("stdout",binding.stdout),("stderr",binding.stderr)):
 with (ROOT/("binding."+stream)).open("xb") as f:f.write(data)
with (ROOT/"binding-process.json").open("x") as f:json.dump(dict(returncode=binding.returncode,stdout=pin(binding.stdout),stderr=pin(binding.stderr)),f,sort_keys=True,indent=2)
sys.stdout.buffer.write(binding.stdout);sys.stdout.flush();sys.stderr.buffer.write(binding.stderr);sys.stderr.flush()
assert binding.returncode==0 and not binding.stderr,"complete actual image binding"
argv=[sys.executable,"-I","-S","-B",str(BOUND/"factory-v1/factory.py"),"--basis","/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","--build-output",str(BUILD),"--output","/tmp/HeptaTorch-mse-rank3619-public192-preparation-H-v1","--checker",str(BOUND/"factory-v1/source_check.py"),"--controller-template",str(BOUND/"factory-v1/basis-controller-template.py"),"--native-output","/tmp/HeptaTorch-mse-rank3619-public192-native-H-v1","--execute"]
with (ROOT/"factory-request.json").open("x") as f:json.dump(dict(argv=argv,cold_job_id=COLD_JOB_ID,native_not_rebuilt=True),f,sort_keys=True,indent=2)
print(json.dumps(dict(status="PASS_WHOLE_IMMUTABLE_PUBLIC192_FACTORY_STAGE",source_commit=COMMIT,source_files=len(FILES))),flush=True)
assert argv[argv.index("--basis")+1]=="/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","original complete 3608 observer basis must be retained"
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor output roots remain absent before execution"
os.execv(sys.executable,argv)
