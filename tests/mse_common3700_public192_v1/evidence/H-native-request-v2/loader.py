from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,urllib.request
ROOT=Path("/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2")
COLD_JOB_ID="1a28c0c6c7c-774e-6ea8"
COMMIT="b14c9d2240ebb41c58475a6b35746f6256c2b75b"
BASE="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+COMMIT+"/tests/mse_common3700_public192_v1/factory-preparation-v1/"
FILES={"basis-common3692/basis/rank-native-factory.py":{"bytes":25031,"sha256":"074e9f12128ec67b2b74fe754edaebbb59cf918424f2b883792033e11357e66b"},"basis-common3692/templates/native-factory.py":{"bytes":26745,"sha256":"e42a500dfa3de125c707e7935b494d34b27e25ff43161eea7a97afbc037b8268"},"basis-common3692/basis/rank-source-check.py":{"bytes":4311,"sha256":"b8e5c65702c8023fb8c5fc0ce44bb5c63ef51a7daef801f5a8c7389f22a14a8a"},"basis-common3692/templates/source-check.py":{"bytes":4498,"sha256":"4a1760048901ca705b4a592e4422a9b95f43bf58ac79bb0f1ef29ae09cf86508"},"basis-common3692/basis/rank-pure-factory.py":{"bytes":9365,"sha256":"9866f129a4195819c106fcbf4d6ad3ce2fdbe10c465991aadb2e8169a4ca25ed"},"basis-common3692/templates/pure-factory.py":{"bytes":9372,"sha256":"28210b61106a99e2fb21d0e1598bb1d095341a8b5942ca6ea3ae8243d1561b81"},"basis-common3692/basis/rank-bind.py":{"bytes":5747,"sha256":"af167bdddbfd7186eca7a833ee66108d52f2f8871504b88acafa17802a852118"},"basis-common3692/bind.py":{"bytes":5759,"sha256":"1a348de3172ba10b4722b9dd00caa3a5d48e6a6f547b85b400e6e8fed5a80c08"},"basis-common3692/basis/native-controller.py":{"bytes":4381,"sha256":"87452a99f87ed3d21acfba2d040c9ba598390e6498d221d9b02d6cd5ad657ee7"},"basis-common3692/basis/pure-controller.py":{"bytes":5290,"sha256":"df48d425e8c0f588e3e3e0d8a0a6d9372138a7c2eab3ea858aeff139105ed15f"},"basis-common3692/basis/basis-compare.py":{"bytes":14817,"sha256":"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"},"basis-common3692/basis/previous-compare.py":{"bytes":14827,"sha256":"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f"},"basis-common3692/basis/previous-inverse.json":{"bytes":2337,"sha256":"c5f860554700587a028b641856749350e52c63e51ddfa315ce86416aa487b14f"},"basis-common3692/common-source-admission.py":{"bytes":17601,"sha256":"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852"},"basis-common3692/whole-factory-inverses.json":{"bytes":11157,"sha256":"1b37f857154865c90cbf681355efab0d4b639e41bc9aff85edbb6c249666dd0b"},"basis-common3692/basis/original3608-native.py":{"bytes":11896,"sha256":"fee7bfc501504e8651c7c31b943984bc04cc2558a42c54f7958bc26b816447c1"},"basis-common3692/source-proof-fixture.json":{"bytes":691935,"sha256":"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870"},"basis-common3692/verify.py":{"bytes":4332,"sha256":"deffdfa187cb85b74a66bf6eff954d812f36a8dfeff770fc1c09c92d259cb956"},"basis-common3692/README.md":{"bytes":2024,"sha256":"abee68448b0b7e88783694682626ef023ed300b071984e3f673f56306f24884d"},"basis-common3692/source-lock.json":{"bytes":3014,"sha256":"38fae46b3f25f4e9aa07c4f208aa6fc77f0832b7323e5b36419642f8f568a6da"},"templates/native-factory.py":{"bytes":29035,"sha256":"848e2a932918e0b2c891c36519133c0ee2493ae4e3b8a36f527730ed0c297734"},"templates/source-check.py":{"bytes":5008,"sha256":"59bf38db804f67d45bf19b12174ff8e19fcf5a94e669d4a116a740582c48f949"},"templates/pure-factory.py":{"bytes":9372,"sha256":"d7cb2d25f3a9d553b1bacd07c3f3bff4cd8eb02b62b65c862c6bfa2910a0fae8"},"bind.py":{"bytes":6872,"sha256":"52df126394bb79675d949b1393bf023a71112d425c1b93f04175142ec29eafcd"},"joint_source_binding.py":{"bytes":5314,"sha256":"1b14216571aef2236f277ce981f7cc0af13d76ea0b28835e13503bfb7afa4fc1"},"joint_source_admission.py":{"bytes":16239,"sha256":"3c3e3bfc9ec5b9005ec2e48a21b8ef29a7342b0dafa9fcd12117931d02b700a3"},"basis-adam-source-admission.py":{"bytes":8903,"sha256":"e52d0b0e2734d0b193b64af51625bfd9716063392a93ce187631c0777f90113c"},"frozen-cold-manifest.json":{"bytes":2580,"sha256":"8eaacf34b84e081edfb1dde43e460a38c2fd91fa19597ca8f4bb7152415030d2"},"verify.py":{"bytes":8724,"sha256":"7f90a063c70b2b5fe78fac0236168aefb5037f77e851cc8b3eecff1a30735b51"},"whole-factory-inverses.json":{"bytes":16910,"sha256":"ed48835b05f0f12b252fb75ce9dc2c3c5b9fda9b6e43f454bd9d8b0d9bb0efc3"},"basis/native-controller.py":{"bytes":4381,"sha256":"87452a99f87ed3d21acfba2d040c9ba598390e6498d221d9b02d6cd5ad657ee7"},"basis/pure-controller.py":{"bytes":5290,"sha256":"df48d425e8c0f588e3e3e0d8a0a6d9372138a7c2eab3ea858aeff139105ed15f"},"basis/basis-compare.py":{"bytes":14817,"sha256":"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"},"basis/previous-compare.py":{"bytes":14827,"sha256":"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f"},"basis/previous-inverse.json":{"bytes":2337,"sha256":"c5f860554700587a028b641856749350e52c63e51ddfa315ce86416aa487b14f"},"README.md":{"bytes":2110,"sha256":"1ba3f4a9ef2ec6a7076b5e1eaf3da7a1fa1716c45c27e9fb12e537cb3b9bf59e"},"source-lock.json":{"bytes":5881,"sha256":"dac1f8626275f8287c4a3ade170935abf81000115925bc5a07c5a1e865617678"}}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
OLD_ROOTS=("/tmp/HeptaTorch-mse-loss3619-public192-git-stage-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-preparation-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v1","/tmp/HeptaTorch-mse-loss3619-public192-native-H-v2")
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor original native outputs must remain absent"
assert not os.path.lexists('/tmp/HeptaTorch-common3700-mse-public192-preparation-H-v1') and not os.path.lexists('/tmp/HeptaTorch-common3700-mse-public192-native-H-v1'),"original failed source phase produced no numerical observer outputs"
ROOT.mkdir(exist_ok=False)
FACTORY=ROOT/'package'
FACTORY.mkdir()
for name,want in sorted(FILES.items()):
 with urllib.request.urlopen(BASE+name,timeout=120) as response:raw=response.read(want["bytes"]+1)
 assert pin(raw)==want,"complete immutable factory input"
 path=FACTORY/name;path.parent.mkdir(parents=True,exist_ok=True)
 if name.endswith(".py"):ast.parse(raw,filename=name)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644)
 assert path.read_bytes()==raw and path.stat().st_nlink==1 and not path.is_symlink()
with (ROOT/"stage.json").open("x") as f:json.dump(dict(source_commit=COMMIT,files=FILES,whole_inputs_read_back=True),f,sort_keys=True,indent=2)
source_argv=[sys.executable,"-I","-S","-B",str(FACTORY/"verify.py")]
with (ROOT/"factory-source-request.json").open("x") as f:json.dump(dict(argv=source_argv,timeout_seconds=1200),f,sort_keys=True,indent=2)
source_check=subprocess.run(source_argv,cwd=FACTORY,capture_output=True,timeout=1200,check=False)
for stream,data in (("stdout",source_check.stdout),("stderr",source_check.stderr)):
 with (ROOT/("factory-source."+stream)).open("xb") as f:f.write(data)
with (ROOT/"factory-source-process.json").open("x") as f:json.dump(dict(returncode=source_check.returncode,stdout=pin(source_check.stdout),stderr=pin(source_check.stderr)),f,sort_keys=True,indent=2)
sys.stdout.buffer.write(source_check.stdout);sys.stdout.flush();sys.stderr.buffer.write(source_check.stderr);sys.stderr.flush()
assert source_check.returncode==0 and not source_check.stderr,"complete whole factory source inverse check"
assert COLD_JOB_ID!="__ACTUAL_COLD_JOB_ID__","actual successful cold identity required before dispatch"
BUILD=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1")
BOUND=ROOT/"bound"
binding_argv=[sys.executable,"-I","-S","-B",str(FACTORY/"bind.py"),"--build-output",str(BUILD),"--output",str(BOUND),"--cold-job-id",COLD_JOB_ID]
with (ROOT/"binding-request.json").open("x") as f:json.dump(dict(argv=binding_argv,timeout_seconds=1200),f,sort_keys=True,indent=2)
binding=subprocess.run(binding_argv,cwd=FACTORY,capture_output=True,timeout=1200,check=False)
for stream,data in (("stdout",binding.stdout),("stderr",binding.stderr)):
 with (ROOT/("binding."+stream)).open("xb") as f:f.write(data)
with (ROOT/"binding-process.json").open("x") as f:json.dump(dict(returncode=binding.returncode,stdout=pin(binding.stdout),stderr=pin(binding.stderr)),f,sort_keys=True,indent=2)
sys.stdout.buffer.write(binding.stdout);sys.stdout.flush();sys.stderr.buffer.write(binding.stderr);sys.stderr.flush()
assert binding.returncode==0 and not binding.stderr,"complete actual image binding"
argv=[sys.executable,"-I","-S","-B",str(BOUND/"factory-v1/factory.py"),"--basis","/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","--build-output",str(BUILD),"--output","/tmp/HeptaTorch-common3700-mse-public192-preparation-H-v1","--checker",str(BOUND/"factory-v1/source_check.py"),"--controller-template",str(BOUND/"factory-v1/basis-controller-template.py"),"--native-output","/tmp/HeptaTorch-common3700-mse-public192-native-H-v1","--execute"]
with (ROOT/"factory-request.json").open("x") as f:json.dump(dict(argv=argv,cold_job_id=COLD_JOB_ID,native_not_rebuilt=True),f,sort_keys=True,indent=2)
print(json.dumps(dict(status="PASS_WHOLE_IMMUTABLE_PUBLIC192_FACTORY_STAGE",source_commit=COMMIT,source_files=len(FILES))),flush=True)
assert argv[argv.index("--basis")+1]=="/tmp/HeptaTorch-mse-loss3608-public192-native-H-v1/package","original complete 3608 observer basis must be retained"
assert all(not os.path.lexists(p) for p in OLD_ROOTS),"predecessor output roots remain absent before execution"
os.execv(sys.executable,argv)
