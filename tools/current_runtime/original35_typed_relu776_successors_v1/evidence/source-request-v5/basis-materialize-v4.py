import ast,base64,hashlib,json,os,runpy,stat,sys,zlib
from pathlib import Path
R=Path("/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v4")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:3]==(3,12,16),"exact original isolated CPython")
os.umask(0o022)
transport=sys.stdin.buffer.read(340750)
need(pin(transport)==dict(bytes=340749,sha256="1fb6b9ed3d90890edb142d056dc3f99929a26cbe6e4d19686a863aa48722c703"),"complete bounded source transport")
need(transport.endswith(b"\n"),"canonical final newline")
packed=base64.b64decode(transport[:-1],validate=True)
need(base64.b64encode(packed)+b"\n"==transport and pin(packed)==dict(bytes=255560,sha256="ad5d272f80198f2c629e2cf06f65ae007323d215ee7c651a4722d00caa148660"),"complete canonical gzip transport")
z=zlib.decompressobj(31);raw=z.decompress(packed,1164235)
need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"","single complete gzip stream and CRC")
need(pin(raw)==dict(bytes=1164234,sha256="8089bcd72d13f79da1cf76d0833c3917c2e35b8c5074db2d64da44d1f524b3fe"),"complete original frozen source payload")
files=json.loads(raw);lockraw=files["source-lock.json"].encode();lock=json.loads(lockraw)
need(pin(lockraw)==dict(bytes=16265,sha256="e314ae525e3bcc628fd53013b435a3e820c5098eedc573127719b68565bb82bd"),"full closed source lock")
need(set(files)=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(files)==86,"whole86 source population")
fence=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a290cef7fd-774e-a442/launch.json")
fs=fence.lstat();need(stat.S_ISREG(fs.st_mode)and fs.st_nlink==1 and stat.S_IMODE(fs.st_mode)==0o600 and fs.st_uid==1000,"actual private independent official fence")
version=lambda s:":".join(str(x)for x in(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
need(version(fs)=="66306:115912774:817:1797725882210523626:1797725882210523626","exact actually read official fence identity")
fr=fence.read_bytes()
need(pin(fr)==dict(bytes=817,sha256="2147a38aef7efd37fc7e62608184f7fb8dc819674996be19e607cfe3ef0c7682")and version(fence.lstat())==version(fs),"whole original official fence unchanged")
fv=json.loads(fr)
need(fv["schema"]=="hepta.remote-launch-retirement.v1"and fv["backend"]=="retired_unobserved"and
 fv["host_alias"]=="ai395"and fv["job_id"]=="1a290cef7fd-774e-a442"and
 fv["request_digest"]=="055203ff4199aadbe6005b346e36854e582dc8ea185e9f8f7adf8ec318ef3ccf"and
 fv["original_request_must_not_be_replayed"]is True and fv["historical_execution_outcome"]=="unknown"and
 fv["current_process_quiescence_verified"]is False and fv["business_effects_reverted"]is False,"preserve exact original unknown boundary")
need(not os.path.lexists("/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v2"),"original unobserved output remains absent")
prior=Path("/var/tmp/HeptaTorch-original-typedrelu776-b689-successors-H-v3/source-reference-admission-v1/report.json")
ps=prior.lstat();need(stat.S_ISREG(ps.st_mode)and ps.st_nlink==1 and stat.S_IMODE(ps.st_mode)==0o644,"complete actual prior failure file")
pr=prior.read_bytes()
need(pin(pr)==dict(bytes=23183,sha256="f78771832422d773a80ce71a79de6e426e951b93b685f5272eb05ed637e985ef")and version(prior.lstat())==version(ps),"retain complete original a568 actual failure")
pv=json.loads(pr);need(pv["status"]=="FAIL"and pv["native_executed"]is pv["Torch_executed_here"]is False,"prior source refusal does not grant numerical qualification")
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
need(pin((R/"source-gate.json").read_bytes())==dict(bytes=10840,sha256="00c8e3e326e4cfddfbfce46a87b11ab6c097c79796d725224a7ade2bafc460db"),"source gate equals complete independent Primary result")
sys.argv=[str(P/"run.py"),"--output",str(R/"source-reference-admission-v1"),"--source-only"]
try:runpy.run_path(str(P/"run.py"),run_name="__main__")
except SystemExit as e:need(e.code==0,"full original source and reference admission must pass")
q=json.loads((R/"source-reference-admission-v1/report.json").read_bytes())
need(q["status"]=="PASS_COMPLETE_ORIGINAL776_SOURCE_AND_ALL_FIXED_REFERENCES_ONLY"and q["native_executed"]is q["Torch_executed_here"]is False,"only complete actual source/reference admission")
print(json.dumps(dict(status="PASS_FROZEN_TYPED_RELU776_SOURCE_AND_ALL_ORIGINAL_REFERENCES",source_gate=pin((R/"source-gate.json").read_bytes()),admission=pin((R/"source-reference-admission-v1/report.json").read_bytes()),native_executed=False,Torch_executed=False),sort_keys=True),flush=True)
