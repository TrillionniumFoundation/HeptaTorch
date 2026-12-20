import argparse,base64,hashlib,json,os,re,stat,tarfile
from pathlib import Path
def enc(x):return (json.dumps(x,indent=2,sort_keys=True)+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def check(b,row):
 assert len(b)==row["bytes"],("bytes",row)
 assert sha(b)==row["sha256"],("sha256",row)
def filepin(p):
 b=p.read_bytes();s=p.stat()
 return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
def recover(root,out):
 out.mkdir(parents=True,exist_ok=False);results=[];catalog={};owners=[];builds=[]
 for version in (1,2,3,4):
  t=root/"transport"/("capture-v"+str(version));m=json.loads((t/"manifest.json").read_bytes())
  members_bytes=(t/"members.json").read_bytes();check(members_bytes,m["members"]);members=json.loads(members_bytes)
  rows={r["relative"]:r for r in members["files"]};assert len(rows)==members["count"]==m["member_count"]
  assert sum(r["bytes"] for r in rows.values())==members["logical_bytes"]==m["logical_bytes"]
  destination=out/("capture-v"+str(version));destination.mkdir()
  archive=destination/"transport.tar.gz"
  h=hashlib.sha256();size=0;part_observations=[]
  with archive.open("xb") as w:
   for part in m["parts"]:
    encoded=(t/part["file"]).read_bytes();check(encoded,part);assert encoded.endswith(b"\n")
    raw=base64.b64decode(encoded[:-1],validate=True)
    assert len(raw)==part["decoded_bytes"] and sha(raw)==part["decoded_sha256"] and size==part["offset"]
    w.write(raw);h.update(raw);size+=len(raw);part_observations.append(dict(file=part["file"],bytes=len(encoded),sha256=sha(encoded),decoded_bytes=len(raw),decoded_sha256=sha(raw)))
  assert size==m["archive"]["bytes"] and h.hexdigest()==m["archive"]["sha256"]
  actual=[]
  with tarfile.open(archive,"r:gz") as tar:
   for member in tar:
    assert member.isfile() and member.name in rows and member.name not in actual
    assert not Path(member.name).is_absolute() and ".." not in Path(member.name).parts
    row=rows[member.name];assert member.size==row["bytes"] and stat.S_IMODE(member.mode)==row["mode"]
    p=destination/member.name;p.parent.mkdir(parents=True,exist_ok=True)
    with tar.extractfile(member) as f:b=f.read()
    check(b,row);p.write_bytes(b);p.chmod(row["mode"]);assert filepin(p)==dict(bytes=row["bytes"],sha256=row["sha256"],mode=row["mode"]);actual.append(member.name)
  assert set(actual)==set(rows)
  ib=(destination/"index.json").read_bytes();check(ib,m["index"]);index=json.loads(ib)
  assert index["status"]=="PASS_SOURCE_CAPTURE_ONLY" and index["source_inputs_before"]==index["source_inputs_after"]
  assert not index["native_executed"] and not index["torch_executed"] and not index["source33_qualified"]
  assert index["source"]["bytes"]==11946902 and index["source"]["sha256"]=="049e3e2570bd6379335be80c2a37f70291e920fe01f5afe9b643c829707b05d1"
  assert index["functions"]==3757
  for row in index["selected"]:
   p=destination/"bodies"/(row["name"]+".hepta");b=p.read_bytes();check(b,row)
   body=b.decode();assert body.startswith("fn "+row["name"]+"(") and body.endswith("\nend\n")
   assert re.findall(r'"function":"([^"]+)"',body)==row["calls"]
   if row["name"] in catalog:assert catalog[row["name"]]["body"]==body
   else:catalog[row["name"]]=dict(body=body,bytes=len(b),sha256=sha(b),captured_relative=str(p.relative_to(out)))
  owners.append((destination/"owners.hepta").read_bytes());builds.append((destination/"build.json").read_bytes())
  check(owners[-1],index["owners"]);check(builds[-1],index["build"])
  result=dict(capture=version,files=len(actual),logical_bytes=members["logical_bytes"],archive=m["archive"]["sha256"],index=m["index"]["sha256"],parts=part_observations)
  results.append(result)
 assert all(x==owners[0] for x in owners) and all(x==builds[0] for x in builds)
 report=dict(schema="heptatorch.peer.unary-error-prefix.complete-source-recovery.v1",status="PASS_COMPLETE_CAPTURE_RECOVERY",captures=results,logical_files=sum(x["files"] for x in results),logical_bytes=sum(x["logical_bytes"] for x in results),unique_function_bodies=len(catalog),owners_sha256=sha(owners[0]),build_sha256=sha(builds[0]),new_physical_identity=True,original_physical_identity_transferred=False,native_executed=False,torch_executed=False,source33_qualified=False,original35_qualified=False,default_promoted=False)
 (out/"catalog.json").write_bytes(enc(catalog));(out/"recovery.json").write_bytes(enc(report))
 return report
if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("--root",type=Path,default=Path(__file__).resolve().parent);a.add_argument("--output",required=True,type=Path);a=a.parse_args();print(json.dumps(recover(a.root,a.output),sort_keys=True))
