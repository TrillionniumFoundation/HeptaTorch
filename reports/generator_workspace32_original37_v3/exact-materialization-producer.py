from pathlib import Path
import base64,gzip,hashlib,json,os,stat
R=Path("/home/agent/heptatorch-generator131-r3-v34")
payload=json.loads((R/"original37-v3-exact-materialization-input.json").read_bytes())
out=R/"original37-v3-materialization-failure-capture-v1";out.mkdir()
rows={};checks=[]
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
for group,directory in (("old",R/"original37-v2-basis"),("current",R/"original37-v3")):
 for item in payload[group]:
  path=directory/Path(item["path"]).name;raw=path.read_bytes();expected=item["content"].encode()
  assert pin(expected)=={k:item[k] for k in ("bytes","sha256")}
  assert raw==expected+b"\n",str(path)
  name=group+"/"+path.name
  rows[name]=dict(data_base64=base64.b64encode(raw).decode(),mode=stat.S_IMODE(path.stat().st_mode),original_path=str(path),**pin(raw))
  checks.append(dict(path=str(path),actual=pin(raw),expected=pin(expected),exact_one_additional_newline=True))
for name in ("original37-v3-format.py","original37-v3-whole-inverse.json"):
 path=R/name;raw=path.read_bytes();rows["producer/"+name]=dict(data_base64=base64.b64encode(raw).decode(),mode=stat.S_IMODE(path.stat().st_mode),original_path=str(path),**pin(raw))
body=(json.dumps(dict(schema="heptatorch.complete-source-materialization-failure.v1",files=rows,actual_terminal=payload["original_actual_format"],checks=checks),sort_keys=True,separators=(",",":"))+"\n").encode()
compressed=gzip.compress(body,mtime=0);encoded=base64.b64encode(compressed)+b"\n";(out/"complete.json.gz.b64").write_bytes(encoded)
decoded=json.loads(gzip.decompress(base64.b64decode(encoded)))
restore=out/"restored";restore.mkdir()
for name,row in decoded["files"].items():
 raw=base64.b64decode(row["data_base64"]);assert pin(raw)=={k:row[k] for k in ("bytes","sha256")}
 p=restore/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(row["mode"]);assert p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==row["mode"]
for group,directory in (("old",R/"original37-v2-basis"),("current",R/"original37-v3")):
 for item in payload[group]:
  path=directory/Path(item["path"]).name;expected=item["content"].encode()
  assert path.read_bytes()==expected+b"\n";path.write_bytes(expected);path.chmod(item["mode"])
  assert path.read_bytes()==expected
report=dict(status="PASS_EXACT_MATERIALIZATION_CORRECTION_WITH_COMPLETE_FAILED17_RESTORED",files=len(rows),encoded=pin(encoded),compressed=pin(compressed),body=pin(body),checks=checks,original_actual_terminal=payload["original_actual_format"],source_content_changed=False,numerical_executed=False,original37_qualified=False)
(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],files=len(rows),encoded=pin(encoded)),sort_keys=True))
