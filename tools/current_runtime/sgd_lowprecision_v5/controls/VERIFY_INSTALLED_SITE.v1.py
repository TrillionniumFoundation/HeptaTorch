#!/usr/bin/env python3
"""Read the already-installed exact new site; do not reinstall or resolve it."""
import argparse,base64,csv,hashlib,io,json,os,resource,signal,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.stat();return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")}
ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(45);os.nice(max(0,19-os.nice(0)))
start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False);root=a.root;site=root/"site-v2"
resolution=(root/"RESOLUTION.json").read_bytes();installation=(root/"INSTALL_REPORT.v2.json").read_bytes()
assert pin(resolution)["git_blob_sha"]=="35f743472caf68e88ef2c9826f7142ded12af0ea" and pin(installation)["git_blob_sha"]=="cc81c425cb6d2b17c1396740dd7076d8de884864"
archives=[]
for item in json.loads(installation)["install"]:
 import urllib.parse
 url=item["download_info"]["url"];p=Path(urllib.parse.unquote(urllib.parse.urlparse(url).path));assert p.parent==root and p.name.endswith(".whl")
 ph=physical(p)
 with p.open("rb")as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 assert h==item["download_info"]["archive_info"]["hashes"]["sha256"] and physical(p)==ph
 archives.append(dict(name=item["metadata"]["name"],version=item["metadata"]["version"],path=str(p),sha256=h,physical=ph))
inventory={}
for p in sorted(site.rglob("*")):
 if p.is_dir():continue
 assert p.is_file()and not p.is_symlink();ph=physical(p)
 with p.open("rb")as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 assert physical(p)==ph;inventory[p.relative_to(site).as_posix()]=dict(bytes=ph["st_size"],sha256=h,physical=ph)
relocations={"../../bin/isympy":"bin/isympy","../../share/man/man1/isympy.1":"share/man/man1/isympy.1","../../bin/torchfrtrace":"bin/torchfrtrace","../../bin/torchrun":"bin/torchrun"}
seen=set();hashed=0;unhashed=[];used={}
for record in sorted(site.glob("*.dist-info/RECORD")):
 for name,digest,size in csv.reader(io.StringIO(record.read_text())):
  if name in relocations:key=relocations[name];used[name]=key
  else:
   assert not Path(name).is_absolute()and".."not in Path(name).parts;key=name
  assert key in inventory and key not in seen,(record.name,key);seen.add(key);row=inventory[key]
  if size:assert row["bytes"]==int(size)
  if digest:
   algorithm,value=digest.split("=",1);assert algorithm=="sha256" and base64.urlsafe_b64encode(bytes.fromhex(row["sha256"])).decode().rstrip("=")==value;hashed+=1
  else:unhashed.append(key)
assert used==relocations and seen==inventory.keys(),"all installed files bound by complete RECORD population"
for rel,row in inventory.items():assert physical(site/rel)==row["physical"]
manifest=(json.dumps(inventory,sort_keys=True,indent=2)+"\n").encode();(a.output/"INSTALLED_SITE_MANIFEST.json").write_bytes(manifest)
report=dict(status="PASS_COMPLETE_ALREADY_INSTALLED_SITE_AND_ALL_RECORD_IDENTITIES",site=str(site),resolution=pin(resolution),installation_report=pin(installation),manifest=pin(manifest),archives=archives,files=len(inventory),bytes=sum(x["bytes"]for x in inventory.values()),RECORD_hashed=hashed,unhashed_RECORD_entries_still_whole_hashed=unhashed,exact_four_relocations=used,all_files_record_owned=True,Torch_executed=False,old_environment_inherited=False,system_dynamic_library_closure_claimed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=30,wall=45,AS=268435456,nice=19))
(a.output/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report),flush=True)
