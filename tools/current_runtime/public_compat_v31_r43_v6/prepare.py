import ast,hashlib,json,os,pathlib,sys
P=json.load(sys.stdin);R=pathlib.Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch");S=R/"build/public10-89c8c07-v1"
O=R/"tools/current_runtime/public_compat_v31_r43_v6"
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"exact output")
before=(S/"basis/qualify_public.py").read_bytes();need(before==P["before"].encode(),"complete original qualifier")
oldraw=(S/"basis/PUBLIC_CLIENT_INPUTS.json").read_bytes();need(pin(oldraw)=={"bytes":9627,"sha256":"192934d129a80123c3ba6689217bd44758e04f36a9a86973c20794d8abc8a2b4"},"original complete index")
source_raw=(S/"CURRENT_SOURCE_INPUTS.json").read_bytes();need(pin(source_raw)=={"bytes":9545,"sha256":"8d96be78b496576bde203cc2cfacced31e4db828636e91a1cc9a4982d1da281f"},"current complete source")
old=json.loads(oldraw);source=json.loads(source_raw)
for name,row in (("heptatorch",P["pins"]["image"]),("runtime.hepta",P["pins"]["runtime"]),("manifest.json",P["pins"]["manifest"])):
 need(pin((R/"build/native-v31-mixed-grad-query-v6"/name).read_bytes())==row,"exact V6 "+name)
index=dict(old);index.update(schema="heptatorch.v31-v6-public-reproduction-inputs.v1",commit=source["commit"],files=source["files"],native=P["pins"]["image"],original_population_commit=old["commit"],source_preparation=pin((S/"BINDING_PREPARATION.json").read_bytes()))
indexraw=enc(index)
changes=[
('"""Reproduce ten frozen public-client populations on the V30 HIA image."""','"""Reproduce ten frozen public-client populations on the V31 V6 HIA image."""'),
('INDEX_SHA = "192934d129a80123c3ba6689217bd44758e04f36a9a86973c20794d8abc8a2b4"','INDEX_SHA = "'+pin(indexraw)["sha256"]+'"'),
('IMAGE_SHA = "374b538aa4835839943a6599375f07a4d7a00c739e87e84562cb60efa197ee93"','IMAGE_SHA = "'+P["pins"]["image"]["sha256"]+'"'),
('help="checkout containing the exact a996 client and tests"','help="checkout containing the exact 89c8c07 client and original tests"'),
('accept(binary, {"bytes": 15077376, "sha256": IMAGE_SHA})','accept(binary, {"bytes": 15155200, "sha256": IMAGE_SHA})'),
('"schema": "heptatorch.v30-portable-public-qualification.v1"','"schema": "heptatorch.v31-v6-portable-public-qualification.v1"')]
after=before.decode()
for a,b in changes:
 need(after.count(a)==1,"unique exact source binding");after=after.replace(a,b,1)
inverse=after
for a,b in reversed(changes):
 need(inverse.count(b)==1,"unique complete inverse");inverse=inverse.replace(b,a,1)
need(inverse.encode()==before,"whole original qualifier recovered")
ast.parse(after);O.mkdir(parents=True,exist_ok=False)
put(O/"qualify_public.py",after.encode());put(O/"PUBLIC_CLIENT_INPUTS.json",indexraw)
put(O/"basis/qualify_public.py",before);put(O/"basis/PUBLIC_CLIENT_INPUTS.json",oldraw)
for name in ("CURRENT_SOURCE_INPUTS.json","GIT_SOURCE_REVIEW.json","BINDING_PREPARATION.json"):put(O/name,(S/name).read_bytes())
for row in index["adapter_files"]:
 raw=(S/row["source"]).read_bytes();need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"unchanged count adapter");put(O/row["source"],raw)
proof={"schema":"heptatorch.public10-v6-product-binding.v1","status":"PASS_SOURCE_BINDING","before":pin(before),"after":pin(after.encode()),"hunks":[{"before":a,"after":b,"count":1} for a,b in changes],"whole_original_inverse":True,"original_test_population_or_assertions_modified":False,"original_controller_task_and_comparison_bodies_unchanged":True,"fixed_client_commit":source["commit"],"input_index":pin(indexraw),"native":P["pins"]["image"],"native_executed":False}
put(O/"PRODUCT_BINDING.json",enc(proof));put(O/"prepare.py",P["prepare_source"].encode())
print(json.dumps({"package":str(O),"proof":pin((O/"PRODUCT_BINDING.json").read_bytes()),"qualifier":pin(after.encode()),"index":pin(indexraw),"status":proof["status"]},sort_keys=True))
