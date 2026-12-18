import ast,hashlib,importlib.util,json,pathlib,sys
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=pathlib.Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/reference-capsule.json")
raw=p.read_bytes();assert pin(raw)=={"bytes":532158,"sha256":"9fc80a4c5d58b6a5d63451b58eeec6489449a8b88891365fb5fff6c86164c892"}
C=json.loads(raw);root=pathlib.Path(C["root"]);root.mkdir(parents=True,exist_ok=False);source=root/"source";source.mkdir()
for name,row in C["files"].items():
    assert pathlib.Path(name).name==name
    b=row["text"].encode();assert pin(b)==row["pin"]
    path=source/name
    with path.open("xb") as f:f.write(b)
    assert path.read_bytes()==b
    if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec",dont_inherit=True,optimize=0)
spec=importlib.util.spec_from_file_location("singlediv80_source_only",source/"source-proof.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
report=m.verify(source)
assert "torch" not in sys.modules
b=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with (root/"source-admission.json").open("xb") as f:f.write(b)
assert p.read_bytes()==raw
print(json.dumps(dict(status=report["status"],files=len(C["files"]),cases=report["cases"],events=report["events"],backwards=report["backwards"],errors=report["errors"],report=pin(b),Torch_executed=False,native_executed=False)))
