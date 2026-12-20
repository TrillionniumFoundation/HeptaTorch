import ast,hashlib,json,os,runpy,sys
from pathlib import Path
R=Path("/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),"exact original isolated CPython")
os.umask(0o022)
raw=sys.stdin.buffer.read()
need(pin(raw)==dict(bytes=1018865,sha256="9910a93457a6ab31da798aa147f2c8f536a38d514220ae186827e99ea6f145e6"),"complete original frozen source payload")
files=json.loads(raw);lockraw=files["source-lock.json"].encode();lock=json.loads(lockraw)
need(pin(lockraw)==dict(bytes=14623,sha256="8902921df1ca13222da07f6572235fd75b3e89201633750239e03e1aa3281bb6"),"full closed source lock")
need(set(files)=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(files)==77,"whole77 source population")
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
need(pin((R/"source-gate.json").read_bytes())==dict(bytes=7817,sha256="70596da0eba2e23213756b5e33b82a3656b4b49c24f4880a9e722ae27ebc7769"),"source gate equals complete independent Primary result")
sys.argv=[str(P/"run.py"),"--output",str(R/"source-reference-admission-v1"),"--source-only"]
try:runpy.run_path(str(P/"run.py"),run_name="__main__")
except SystemExit as e:need(e.code==0,"full original source and reference admission must pass")
q=json.loads((R/"source-reference-admission-v1/report.json").read_bytes())
need(q["status"]=="PASS_COMPLETE_ORIGINAL776_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY"and q["native_executed"]is q["Torch_executed_here"]is False,"only complete actual source/reference admission")
print(json.dumps(dict(status="PASS_FROZEN_TYPED_RELU776_SOURCE_AND_ALL_ORIGINAL_REFERENCES",source_gate=pin((R/"source-gate.json").read_bytes()),admission=pin((R/"source-reference-admission-v1/report.json").read_bytes()),native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
