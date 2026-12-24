"""Complete-byte transport restoration for the frozen assignment evidence."""
import base64,hashlib,json,os,pathlib,stat,tarfile
def sha(b):return hashlib.sha256(b).hexdigest()
def require(value,message):
 if not value:raise AssertionError(message)
def read(p,meta):
 b=p.read_bytes();require(len(b)==meta["bytes"]and sha(b)==meta["sha256"],"complete bytes: "+str(p));return b
def restore(here,out,archive_name="ARCHIVES.json",manifest_name="FILES.json"):
 here=pathlib.Path(here);out=pathlib.Path(out);repo=here.parents[2]
 desc=json.loads((here/archive_name).read_bytes())
 manifest=json.loads(read(here/manifest_name,desc["manifest"]))
 require(not out.exists(),"fresh absent restoration output");out.mkdir(parents=True)
 archive=out/"_archive.tar.xz";digest=hashlib.sha256();size=0
 with archive.open("xb")as f:
  for row in desc["chunks"]:
   enc=read(repo/row["path"],row["encoded"]);require(enc.endswith(b"\n"),"base64 framing")
   raw=base64.b64decode(enc[:-1],validate=True)
   require(len(raw)==row["raw"]["bytes"]and sha(raw)==row["raw"]["sha256"],"complete raw chunk")
   f.write(raw);digest.update(raw);size+=len(raw)
 require(size==desc["archive"]["bytes"]and digest.hexdigest()==desc["archive"]["sha256"],"complete archive")
 targets={}
 for rel,row in manifest["files"].items():
  path=pathlib.PurePosixPath(rel)
  require(not path.is_absolute()and".."not in path.parts and rel not in {"_archive.tar.xz","_MATERIALIZED.json"},"safe payload path")
  targets.setdefault(row["sha256"],[]).append((rel,row))
 seen=set()
 with tarfile.open(archive,"r:xz")as tar:
  for member in tar:
   require(member.isfile()and member.name.startswith("blobs/"),"regular blob")
   h=member.name[6:];require(h in targets and h not in seen,"exact blob membership")
   b=tar.extractfile(member).read();require(sha(b)==h and len(b)==member.size,"whole blob")
   for rel,row in targets[h]:
    require(len(b)==row["bytes"],"original length")
    p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    os.chmod(p,row["mode"])
   seen.add(h)
 require(seen==set(targets),"all blobs consumed");archive.unlink()
 actual={p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}
 require(actual==set(manifest["files"]),"complete payload membership")
 for rel,row in manifest["files"].items():
  read(out/rel,row);require(stat.S_IMODE((out/rel).stat().st_mode)==row["mode"],"original mode")
 report={"status":"PASS_COMPLETE_BYTES_AND_MODES","files":len(actual),"bytes":sum(x["bytes"]for x in manifest["files"].values()),"manifest":desc["manifest"],"archive":desc["archive"]}
 (out/"_MATERIALIZED.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 return report
