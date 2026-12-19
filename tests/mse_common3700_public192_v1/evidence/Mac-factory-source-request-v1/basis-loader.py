from pathlib import Path
import ast,concurrent.futures,hashlib,json,stat,subprocess,sys,urllib.request
ROOT=Path('/private/tmp/HeptaTorch-common3692-mse-public192-factory-source-Mac-v1')
COMMIT='41544ad6bb2e347ac3a83074680bd83820276976'
BASE='tests/mse_common3692_public192_v1/factory-preparation-v1/'
FILES=json.loads("{\"basis/rank-native-factory.py\":{\"bytes\":25031,\"sha256\":\"074e9f12128ec67b2b74fe754edaebbb59cf918424f2b883792033e11357e66b\"},\"templates/native-factory.py\":{\"bytes\":26745,\"sha256\":\"e42a500dfa3de125c707e7935b494d34b27e25ff43161eea7a97afbc037b8268\"},\"basis/rank-source-check.py\":{\"bytes\":4311,\"sha256\":\"b8e5c65702c8023fb8c5fc0ce44bb5c63ef51a7daef801f5a8c7389f22a14a8a\"},\"templates/source-check.py\":{\"bytes\":4498,\"sha256\":\"4a1760048901ca705b4a592e4422a9b95f43bf58ac79bb0f1ef29ae09cf86508\"},\"basis/rank-pure-factory.py\":{\"bytes\":9365,\"sha256\":\"9866f129a4195819c106fcbf4d6ad3ce2fdbe10c465991aadb2e8169a4ca25ed\"},\"templates/pure-factory.py\":{\"bytes\":9372,\"sha256\":\"28210b61106a99e2fb21d0e1598bb1d095341a8b5942ca6ea3ae8243d1561b81\"},\"basis/rank-bind.py\":{\"bytes\":5747,\"sha256\":\"af167bdddbfd7186eca7a833ee66108d52f2f8871504b88acafa17802a852118\"},\"bind.py\":{\"bytes\":5759,\"sha256\":\"1a348de3172ba10b4722b9dd00caa3a5d48e6a6f547b85b400e6e8fed5a80c08\"},\"basis/native-controller.py\":{\"bytes\":4381,\"sha256\":\"87452a99f87ed3d21acfba2d040c9ba598390e6498d221d9b02d6cd5ad657ee7\"},\"basis/pure-controller.py\":{\"bytes\":5290,\"sha256\":\"df48d425e8c0f588e3e3e0d8a0a6d9372138a7c2eab3ea858aeff139105ed15f\"},\"basis/basis-compare.py\":{\"bytes\":14817,\"sha256\":\"e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d\"},\"basis/previous-compare.py\":{\"bytes\":14827,\"sha256\":\"5fcb2f615e8b3051f5049dc91ae2ab376e25003c4fb6e2b790c98fb3b0c1d45f\"},\"basis/previous-inverse.json\":{\"bytes\":2337,\"sha256\":\"c5f860554700587a028b641856749350e52c63e51ddfa315ce86416aa487b14f\"},\"common-source-admission.py\":{\"bytes\":17601,\"sha256\":\"faced13bbb1703b249dbd391f46cde3c77721ef8fc5d342a7766aac902e62852\"},\"whole-factory-inverses.json\":{\"bytes\":11157,\"sha256\":\"1b37f857154865c90cbf681355efab0d4b639e41bc9aff85edbb6c249666dd0b\"},\"basis/original3608-native.py\":{\"bytes\":11896,\"sha256\":\"fee7bfc501504e8651c7c31b943984bc04cc2558a42c54f7958bc26b816447c1\"},\"source-proof-fixture.json\":{\"bytes\":691935,\"sha256\":\"4e1273fadb2758b5023cec62378ab0fa5caa5b75563dca0c1211787df14c8870\"},\"verify.py\":{\"bytes\":4332,\"sha256\":\"deffdfa187cb85b74a66bf6eff954d812f36a8dfeff770fc1c09c92d259cb956\"},\"README.md\":{\"bytes\":2024,\"sha256\":\"abee68448b0b7e88783694682626ef023ed300b071984e3f673f56306f24884d\"},\"source-lock.json\":{\"bytes\":3014,\"sha256\":\"38fae46b3f25f4e9aa07c4f208aa6fc77f0832b7323e5b36419642f8f568a6da\"}}")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(raw)
 path.chmod(0o644)
 need(path.read_bytes()==raw,'complete source readback')
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source invocation')
ROOT.mkdir(parents=True,exist_ok=False)
def fetch(item):
 name,wanted=item
 rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'relative fixed source')
 url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+COMMIT+'/'+BASE+name
 with urllib.request.urlopen(url,timeout=60) as response:raw=response.read()
 need(pin(raw)==wanted,'whole source '+name)
 if name.endswith('.py'):ast.parse(raw,filename=name)
 write(ROOT/'package'/rel,raw)
 return name,wanted
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:actual=dict(pool.map(fetch,FILES.items()))
need(actual==FILES and len(actual)==20,'complete frozen source population')
request=dict(args=[sys.executable,'-I','-S','-B',str(ROOT/'package/verify.py')],cwd=str(ROOT/'package'),timeout_seconds=1200)
write(ROOT/'source-request.json',encoded(request))
result=subprocess.run(request['args'],cwd=request['cwd'],capture_output=True,timeout=request['timeout_seconds'],check=False)
write(ROOT/'runner.stdout',result.stdout);write(ROOT/'runner.stderr',result.stderr)
report=dict(schema='heptatorch.common3692.mse-public192.factory-source.Mac.v1',source_commit=COMMIT,files=actual,exit_code=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),native_executed=False,Torch_executed=False,numerical_qualification=False)
need(all(pin((ROOT/'package'/n).read_bytes())==w for n,w in FILES.items()),'all source inputs unchanged')
report['all_inputs_unchanged']=True
if result.returncode==0 and not result.stderr:
 report['verifier']=json.loads(result.stdout)
 report['status']='PASS_COMPLETE_COMMON3692_MSE_FACTORY_SOURCE_ONLY'
else:report['status']='FAIL_COMMON3692_MSE_FACTORY_SOURCE'
write(ROOT/'report.json',encoded(report))
print(json.dumps(report,sort_keys=True,allow_nan=False))
raise SystemExit(result.returncode if result.returncode else (1 if result.stderr else 0))
