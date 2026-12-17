#!/usr/bin/env python3
import base64,gzip,hashlib,importlib.util,inspect,json,pathlib,stat,sys
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest())
def save(p,x):
    with p.open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2)+"\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated transport preparation")
cfg=json.loads(pathlib.Path(sys.argv[1]).read_bytes());out=pathlib.Path(cfg["output"]);out.mkdir(exist_ok=False)
package=pathlib.Path(cfg["package"])
raw=(package/"packet.json").read_bytes();need(pin(raw)==cfg["packet"],"whole exact original packet")
packet=json.loads(raw);manifest=(package/"files.json").read_bytes();need(pin(manifest)==packet["files"],"complete original physical manifest")
need(packet["file_count"]==cfg["original_files"] and packet["logical_bytes"]==cfg["original_bytes"],"bounded original population")
pairs=[("package/"+p.relative_to(package).as_posix(),p) for p in sorted(package.rglob("*")) if p.is_file() and p.name not in ("files.json","complete.tar.xz")]
pairs.extend((row["target"],pathlib.Path(row["source"])) for row in cfg["supplements"])
names=[n for n,p in pairs];need(len(set(names))==len(names),"all unique exact transport names")
copy_rows=[]
for name,p in pairs:
    before=p.lstat();need(stat.S_ISREG(before.st_mode) and not p.is_symlink(),"ordinary complete source")
    b=p.read_bytes();after=p.lstat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),"source stable")
    target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open("xb") as f:f.write(b)
    target.chmod(stat.S_IMODE(before.st_mode))
    need(target.read_bytes()==b and stat.S_IMODE(target.stat().st_mode)==stat.S_IMODE(before.st_mode) and (target.stat().st_dev,target.stat().st_ino)!=(before.st_dev,before.st_ino),"whole ordinary new-inode copy")
    copy_rows.append(dict(path=name,source=str(p),**pin(b),mode=stat.S_IMODE(before.st_mode)))
save(out/"complete-transport-copy-provenance.json",dict(files=copy_rows,new_numerical_execution=False))
encoded=base64.b64encode(gzip.compress(manifest,compresslevel=9,mtime=0))+b"\n";(out/"package/files.json.gz.b64").write_bytes(encoded)
manifest_pin=pin(manifest);encoded_pin=pin(encoded)
code='''#!/usr/bin/env python3
import sys
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):raise RuntimeError("manifest materializer forbids processes")
sys.addaudithook(audit)
import argparse,base64,gzip,hashlib,json,pathlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(("blob "+str(len(b))+"\\0").encode()+b).hexdigest())
p=argparse.ArgumentParser();p.add_argument("--package",type=pathlib.Path,required=True);a=p.parse_args()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
encoded=(a.package/"files.json.gz.b64").read_bytes()
assert pin(encoded)==@@ENCODED_PIN@@
decoded=gzip.decompress(base64.b64decode(b"".join(encoded.split()),validate=True))
assert pin(decoded)==@@ORIGINAL_PIN@@
with (a.package/"files.json").open("xb") as f:f.write(decoded)
assert (a.package/"files.json").read_bytes()==decoded
print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_MANIFEST_MATERIALIZED",original=@@ORIGINAL_PIN@@,processes=0)),flush=True)
'''.replace("@@ENCODED_PIN@@",repr(encoded_pin)).replace("@@ORIGINAL_PIN@@",repr(manifest_pin))
(out/"materialize-manifest.py").write_text(code)
save(out/"original-manifest-transport.json",dict(original=manifest_pin,gzip_base64=encoded_pin,whole_original_manifest_unchanged=True))
save(out/"library-receipt.json",cfg["library"])
save(out/"transport-configuration.json",cfg)
(out/"transport-prepare.py").write_bytes(pathlib.Path(__file__).read_bytes())
source=out/"source/process.py";need(pin(source.read_bytes())["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","fixed original actual supervisor")
spec=importlib.util.spec_from_file_location("complete_packet_process",source);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
test=out/".materializer-test";test.mkdir();(test/"files.json.gz.b64").write_bytes(encoded)
authority=out/"manifest-materializer-authority";authority.mkdir()
command=[sys.executable,"-I","-S","-B",str(out/"materialize-manifest.py"),"--package",str(test)]
save(authority/"request.json",dict(argv=command,cwd="/tmp",timeout_seconds=60))
inspect.signature(m.execute).bind(command,authority,60,cwd="/tmp",mirror_stderr=True)
r=m.execute(command,authority,60,cwd="/tmp",mirror_stderr=True)
need(r["argv"]==command and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("execution_error"),"whole actual materializer authority")
need((test/"files.json").read_bytes()==manifest,"complete original manifest roundtrip")
save(out/"manifest-materializer-byte-comparison.json",dict(status="PASS_ALL_ORIGINAL_MANIFEST_BYTES",original=manifest_pin,decoded=pin((test/"files.json").read_bytes()),actual_exit_code=0))
(out/"README.md").write_text(cfg["readme"])
rows=[]
for p in sorted(out.rglob("*")):
    if p.is_file() and not p.is_relative_to(test):rows.append(dict(path=cfg["repo_prefix"]+"/"+p.relative_to(out).as_posix(),local_path=str(p),mode="100755" if p.stat().st_mode&0o111 else "100644",**pin(p.read_bytes())))
save(out.parent/(out.name+"-pending.json"),rows)
print(json.dumps(dict(status="READY_ALL_COMPLETE_ORIGINAL_PACKET_FILES",rows=len(rows),bytes=sum(r["bytes"] for r in rows),original_manifest=manifest_pin,encoded_manifest=encoded_pin,original_files=packet["file_count"],new_numerical_execution=False)),flush=True)
