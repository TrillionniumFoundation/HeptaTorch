"""Restore every selected original file and directory from the verified evidence archive."""
import argparse,hashlib,json,os,tarfile
from pathlib import Path,PurePosixPath
def need(x,message):
 if not x:raise ValueError(message)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--archive",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();need(a.archive.is_absolute()and a.output.is_absolute(),"absolute paths required")
 need(not a.output.exists(),"fresh output required")
 a.output.mkdir(mode=0o700)
 seen=set();directories=[];manifest=None
 with tarfile.open(a.archive,"r:xz")as archive:
  for member in archive:
   name=member.name;path=PurePosixPath(name)
   need(not path.is_absolute()and all(x not in("","..",".")for x in path.parts),"safe relative member")
   need(name not in seen,"unique member");seen.add(name)
   if name=="META/ARCHIVE-MANIFEST.json":
    need(manifest is None and member.isfile(),"one manifest")
    raw=archive.extractfile(member).read();manifest=json.loads(raw)
    q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);os.chmod(q,member.mode)
    continue
   need(manifest is not None and name in manifest["members"],"manifest precedes exact members")
   row=manifest["members"][name];q=a.output/name
   need(member.mode==row["mode"],"exact member mode")
   if row["type"]=="directory":
    need(member.isdir(),"directory type");q.mkdir(parents=True,exist_ok=True);directories.append((q,row["mode"]))
   else:
    need(member.isfile(),"regular member only");q.parent.mkdir(parents=True,exist_ok=True)
    data=archive.extractfile(member).read()
    need(len(data)==row["bytes"]and hashlib.sha256(data).hexdigest()==row["sha256"],"exact file bytes")
    with q.open("xb")as f:f.write(data);f.flush();os.fsync(f.fileno())
    os.chmod(q,row["mode"])
    need(q.read_bytes()==data and(q.stat().st_mode&0o7777)==row["mode"],"restored file readback")
 need(manifest is not None and seen==set(manifest["members"])|{"META/ARCHIVE-MANIFEST.json"},"complete member set")
 for q,mode in sorted(directories,key=lambda x:len(x[0].parts),reverse=True):os.chmod(q,mode)
 print(json.dumps({"status":"PASS_RESTORED_SELECTED_EVIDENCE","members":len(manifest["members"]),"files":sum(v["type"]=="file"for v in manifest["members"].values()),"scope":manifest["scope"],"external_native_products_not_restored":manifest["external_native_products"]},sort_keys=True))
if __name__=="__main__":main()
