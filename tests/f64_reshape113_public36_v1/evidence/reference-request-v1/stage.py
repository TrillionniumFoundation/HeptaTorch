import ast,hashlib,json,os,stat,sys
from pathlib import Path
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated stage")
os.umask(0o022)
expected={'bytes': 225169, 'sha256': '6574fcaa70958ea1ea0da32cb31cb51e882dc05d248e88c8c940d3070d72bf05'}
raw=sys.stdin.buffer.read(expected["bytes"]+1)
need(pin(raw)==expected,"whole bounded frozen stage stdin")
payload=json.loads(raw);need(payload["schema"]=="heptatorch.f64-reshape113.public24.stage-input.v1" and len(payload["files"])==32,"complete new reference source population")
root=Path('/tmp/HeptaTorch-f64-reshape113-public24-fixed-reference-H-v1');root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
seen=set()
for row in payload["files"]:
 name=Path(row["path"]);need(not name.is_absolute() and ".."not in name.parts and row["path"]not in seen,"unique bounded source path");seen.add(row["path"])
 body=row["content"].encode("utf-8");need(pin(body)=={k:row[k]for k in("bytes","sha256")},"whole immutable source body")
 if name.suffix==".py":ast.parse(body,filename=row["path"])
 target=package/name;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as stream:stream.write(body)
 target.chmod(0o644);s=target.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and target.read_bytes()==body,"complete physical source readback")
manifest=(package/"source-index.json").read_bytes();need(pin(manifest)=={'bytes': 4609, 'sha256': 'ef2fc9238001464e193a4cb2d2ded9ad5c2343fc0ac28b82fa65418cff9397c9'},"entire frozen source manifest")
need({p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==seen==set(json.loads(manifest)["files"])|{"source-index.json"},"closed source directory without execution artifacts")
argv=["/usr/bin/python3","-I","-S","-B",str(package/"run.py"),"--environment",'/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json',"--environment-sha256","b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","--source-manifest-sha256",{'bytes': 4609, 'sha256': 'ef2fc9238001464e193a4cb2d2ded9ad5c2343fc0ac28b82fa65418cff9397c9'}["sha256"],"--output",str(root/"reference")]
record=dict(status="STAGED_COMPLETE32_BEFORE_REFERENCE",payload=expected,source_manifest=pin(manifest),files=32,argv=argv,source_commit="5aba6d1abb25c6fc5253ca162f51a0eacc29dd3b",original84_reference_not_resampled=True)
(root/"stage.json").write_text(json.dumps(record,sort_keys=True,indent=2)+"\n")
print(json.dumps(record,sort_keys=True),flush=True)
os.execv(argv[0],argv)
