import base64,gzip,hashlib,json,pathlib
root=pathlib.Path("/dev/shm/heptatorch-ng6-singlediv3400-r155-v1/paired-local-v1")
names=["report.json","native-first/build.json","native-second/build.json","native-first-products.json","native-second-products.json","partition/partition.json","partition/manifest.json","inputs.json"]
for phase in ("partition","native-first","native-second"):
    names += [f"processes/{phase}/{n}" for n in ("request.json","terminal.json","runner.stdout","runner.stderr")]
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
out={}
for name in names:
    p=root/name
    assert p.is_file() and not p.is_symlink(),name
    b=p.read_bytes(); b.decode("utf-8"); assert p.read_bytes()==b,name
    z=gzip.compress(b,mtime=0)
    assert gzip.decompress(z)==b
    out[name]={"raw":pin(b),"gzip":pin(z),"data_base64":base64.b64encode(z).decode()}
assert len(out)==20
print(json.dumps({"schema":"heptatorch.singlediv3400.complete-cold-metadata-read.v1","files":out},sort_keys=True))
