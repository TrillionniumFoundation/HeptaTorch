import ast,base64,hashlib,json,os,runpy,sys,zlib
from pathlib import Path
R=Path("/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v2")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),"exact original isolated CPython")
os.umask(0o022)
transport=sys.stdin.buffer.read(314630)
need(pin(transport)==dict(bytes=314629,sha256="6366ce8e620fb495fb790f3d35e18ac92f84b48e51c2dd4a73ae97babb618850"),"complete bounded source transport")
need(transport.endswith(b"\n"),"canonical final newline")
packed=base64.b64decode(transport[:-1],validate=True)
need(base64.b64encode(packed)+b"\n"==transport and pin(packed)==dict(bytes=235969,sha256="1db30f027abf4cc82c9a36a0a28f7beba5e396b60856dcc598fd49e9889738d6"),"complete canonical gzip transport")
z=zlib.decompressobj(31);raw=z.decompress(packed,1087858)
need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"","single complete gzip stream and CRC")
need(pin(raw)==dict(bytes=1087857,sha256="871f9543f28f94613feeaac6e258eef47af760574b595cdbc9d3f6640988e0a1"),"complete original frozen source payload")
files=json.loads(raw);lockraw=files["source-lock.json"].encode();lock=json.loads(lockraw)
need(pin(lockraw)==dict(bytes=15324,sha256="6bfe9007313c6139796e81dd17f16499a1d604a7026b52a581c5e7a5aa2b9d02"),"full closed source lock")
need(set(files)=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(files)==81,"whole81 source population")
R.mkdir(parents=True,exist_ok=False);P=R/"package";P.mkdir()
pins={r["path"]:r for r in lock["files"]}
for name,body in files.items():
 p=Path(name);need(not p.is_absolute()and".."not in p.parts,"safe source member")
 b=body.encode()
 if name!="source-lock.json":
  row=pins[name];need(pin(b)=={k:row[k]for k in("bytes","sha256")}and row["mode"]==0o644,"whole frozen source byte and mode")
 if p.suffix==".py":ast.parse(b,filename=name)
 target=P/p;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as f:f.write(b)
 target.chmod(0o644);need(target.read_bytes()==b,"complete materialized source")
sys.argv=[str(P/"check_source.py"),"--output",str(R/"source-gate.json")]
runpy.run_path(str(P/"check_source.py"),run_name="__main__")
need(pin((R/"source-gate.json").read_bytes())==dict(bytes=9374,sha256="d3b3d2e99b2e147d4e789a9f09dddc11e100140a457832cfd20eaa9ed855efa1"),"source gate equals complete independent Primary result")
sys.argv=[str(P/"run.py"),"--output",str(R/"source-reference-admission-v1"),"--source-only"]
try:runpy.run_path(str(P/"run.py"),run_name="__main__")
except SystemExit as e:need(e.code==0,"full original source and reference admission must pass")
q=json.loads((R/"source-reference-admission-v1/report.json").read_bytes())
need(q["status"]=="PASS_COMPLETE_ORIGINAL776_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY"and q["native_executed"]is q["Torch_executed_here"]is False,"only complete actual source/reference admission")
print(json.dumps(dict(status="PASS_FROZEN_TYPED_RELU776_SOURCE_AND_ALL_ORIGINAL_REFERENCES",source_gate=pin((R/"source-gate.json").read_bytes()),admission=pin((R/"source-reference-admission-v1/report.json").read_bytes()),native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
