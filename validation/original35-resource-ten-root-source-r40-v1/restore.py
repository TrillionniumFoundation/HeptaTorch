"""Restore every byte of the complete ten-root source qualification component."""
import argparse,base64,hashlib,io,json,tarfile
from pathlib import Path
PIN="084437e0311bdae07973bc63a2c92c8fd27acae1e7a20c1e211c4162f00f2e75"
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True,type=Path);a=p.parse_args()
here=Path(__file__).resolve().parent;raw=(here/"ARCHIVE.json").read_bytes();need(sha(raw)==PIN,"complete archive index")
index=json.loads(raw);parts=[]
for row in index["parts"]:
 encoded=(here/row["path"]).read_bytes();need(len(encoded)==row["encoded_bytes"]and sha(encoded)==row["encoded_sha256"],"whole encoded archive part")
 b=base64.b64decode(encoded,validate=True);need(len(b)==row["bytes"]and sha(b)==row["sha256"],"whole decoded archive part");parts.append(b)
blob=b"".join(parts);need(len(blob)==index["bytes"]and sha(blob)==index["sha256"],"entire compressed archive")
need(not a.output.exists(),"fresh output required");a.output.mkdir(parents=True)
with tarfile.open(fileobj=io.BytesIO(blob),mode="r:gz")as archive:
 members=archive.getmembers();need(len(members)==len(index["members"])and{m.name for m in members}==set(index["members"]),"complete unique archive membership")
 for m in members:
  rel=Path(m.name);need(m.isfile()and not rel.is_absolute()and".."not in rel.parts,"plain complete source file")
  b=archive.extractfile(m).read();row=index["members"][m.name];need(len(b)==row["bytes"]and sha(b)==row["sha256"]and m.mode==row["mode"],"whole archived source")
  target=a.output/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b);target.chmod(m.mode);need(target.read_bytes()==b,"complete extracted readback")
need({str(p.relative_to(a.output))for p in a.output.rglob("*")if p.is_file()}==set(index["members"]),"complete restored membership")
print(json.dumps(dict(status="RESTORED_COMPLETE_TEN_ROOT_SOURCE_COMPONENT",files=len(index["members"]),archive_sha256=index["sha256"],native_qualified=False)))
