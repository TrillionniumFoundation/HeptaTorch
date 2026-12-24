"""Strictly restore the HIA source package from canonical base64 shards."""
import argparse,base64,hashlib,io,json,os,pathlib,tarfile
P=pathlib.Path
def digest(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True);a=ap.parse_args();root=P(__file__).absolute().parent
 spec=json.loads((root/"SOURCE_BUNDLE.json").read_bytes());pieces=[]
 for part in spec["shards"]:
  rel=P(part["path"]);assert not rel.is_absolute()and".."not in rel.parts;path=root/rel;assert not any(p.is_symlink()for p in(path,*path.parents));raw=path.read_bytes();assert digest(raw)==part["encoded"]
  assert raw.endswith(b"\n")and b"\n"not in raw[:-1];decoded=base64.b64decode(raw[:-1],validate=True);assert base64.b64encode(decoded)+b"\n"==raw and digest(decoded)==part["decoded"];pieces.append(decoded)
 archive=b"".join(pieces);assert digest(archive)==spec["archive"];out=P(a.output).absolute();assert not out.exists()and not any(p.is_symlink()for p in(out,*out.parents));prefix=spec["prefix"];expected=spec["files"];members={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
  for member in tf:
   assert member.isfile()and member.name.startswith(prefix)and".."not in P(member.name).parts
   name=member.name[len(prefix):];assert name in expected and name not in members and not P(name).is_absolute()
   e=expected[name];assert member.size==e["bytes"]and member.mode==e["mode"]and member.size>=0
   b=tf.extractfile(member).read();assert digest(b)=={k:e[k]for k in("bytes","sha256")};members[name]=(b,e["mode"])
 assert set(members)==set(expected);out.mkdir(parents=True)
 for name,(b,mode)in members.items():
  path=out/name;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
  os.chmod(path,mode);assert path.read_bytes()==b
 assert{p.relative_to(out).as_posix()for p in out.rglob("*")if p.is_file()}==set(expected)
 print(json.dumps(dict(status="PASS_SOURCE_ARCHIVE_RESTORE_ONLY",output=str(out),files=len(expected),archive=spec["archive"]),sort_keys=True))
if __name__=="__main__":main()
