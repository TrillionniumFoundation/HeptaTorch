from pathlib import Path
import hashlib,json,stat,zipfile
HERE=Path(__file__).resolve().parent
OLD=HERE.with_name("heptatorch-pair633f-complete-custody-c10d-v1")
names=("preserve.py","archive-request.json","archive-launch.json","archive-terminal-original.json","archive-streams-original.json","archive-failure-read.json","archive-failure.json","archive-failed-multiple-read.txt")
files={n:(OLD/n).read_bytes() for n in names}
s=json.loads(files["archive-streams-original.json"])
for n in ("stdout","stderr"):
 r=s[n];b=bytes.fromhex(r["bytes_hex"])
 assert r["offset"]==0 and r["next_offset"]==r["size"]==len(b) and r["eof"] is True and b.decode()==r["text"]
 files["archive-"+n+".bin"]=b
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
manifest={"schema":"heptatorch.pair633f.first-archive-failure-originals.v1","original_archive_job":"1a28ae8d90a-774e-6538","original_binding_reexecuted":False,"files":{n:pin(b) for n,b in files.items()}}
files["manifest.json"]=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
target=HERE/"archive-first-failure.zip"
with zipfile.ZipFile(target,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n,b in sorted(files.items()):
  i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|0o644)<<16;i.compress_type=zipfile.ZIP_DEFLATED
  z.writestr(i,b)
with zipfile.ZipFile(target) as z:
 assert set(z.namelist())==set(files) and len(z.namelist())==len(files)
 for n,b in files.items():
  assert z.read(n)==b and z.getinfo(n).external_attr>>16==(stat.S_IFREG|0o644)
report=dict(status="PASS_WHOLE_FIRST_ARCHIVE_FAILURE_BUNDLE",archive=pin(target.read_bytes()),files=len(files))
(HERE/"first-failure-bundle-report.json").write_bytes((json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(report))
