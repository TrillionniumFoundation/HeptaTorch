import hashlib,json,pathlib,urllib.request,zipfile,io,tarfile,decimal,stat
B=pathlib.Path("/workspace/scratch/96be4b2d4f31/native_ops")
C=json.loads((B/"reference49469832408-download.json").read_text())
O=B/"reference49469832408_actual_v1";O.mkdir()
with urllib.request.urlopen(C["url"],timeout=60) as r:
 raw=r.read(C["expected_bytes"]+1)
 assert r.read(1)==b""
assert len(raw)==C["expected_bytes"] and hashlib.sha256(raw).hexdigest()==C["expected_sha256"]
(O/"original.zip").write_bytes(raw)
with zipfile.ZipFile(io.BytesIO(raw)) as z:
 assert z.namelist()==["native-evidence.tar","manifest.json","SHA256SUMS"]
 payload={n:z.read(n) for n in z.namelist()}
for n,data in payload.items():(O/n).write_bytes(data)
m=json.loads(payload["manifest.json"])
assert m["schema"]=="heptatorch-evidence-archive-v1" and m["qualification"]=="transport-only"
assert len(payload["native-evidence.tar"])==m["archive"]["size"]
assert hashlib.sha256(payload["native-evidence.tar"]).hexdigest()==m["archive"]["sha256"]
assert payload["SHA256SUMS"].decode()=="".join(hashlib.sha256(payload[n]).hexdigest()+"  "+n+"\n" for n in ("native-evidence.tar","manifest.json"))
bodies={};members=[]
with tarfile.open(fileobj=io.BytesIO(payload["native-evidence.tar"]),mode="r:") as t:
 actual=t.getmembers();assert len(actual)==len(m["members"])==len({x.name for x in actual})
 for x,e in zip(actual,m["members"]):
  p=pathlib.PurePosixPath(x.name)
  assert not p.is_absolute() and ".." not in p.parts and str(p)==e["path"]
  assert x.uid==e["uid"] and x.gid==e["gid"] and x.mode==int(e["mode"],8)
  assert decimal.Decimal(x.pax_headers["mtime"])*1000000000==e["mtime_ns"]
  if e["kind"]=="directory":assert x.isdir() and x.size==0
  elif e["kind"]=="file":
   assert x.isfile() and x.size==e["size"]
   f=t.extractfile(x);v=f.read();assert f.read(1)==b""
   assert len(v)==e["size"] and hashlib.sha256(v).hexdigest()==e["sha256"]
   bodies[x.name]=v
  elif e["kind"]=="symlink":
   assert x.issym() and x.size==0 and x.linkname==e["target"]
   assert hashlib.sha256(x.linkname.encode()).hexdigest()==e["target_sha256"]
  else:raise AssertionError(e)
  members.append(e)
selected={}
prefix="runner-temp/successor2044-owned-sgd-reference-ci/reference/"
for n,v in bodies.items():
 if n.startswith(prefix) and not n.endswith(".bin"):
  try:text=v.decode()
  except UnicodeDecodeError:continue
  selected[n]={"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest(),"text":text}
result={"schema":"heptatorch.original49469832408-complete-compact-read.v1","status":"PASS_ARCHIVE_BYTES_AND_MEMBERS_ONLY","artifact_id":C["artifact_id"],"zip":{"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},"manifest_text":payload["manifest.json"].decode(),"members":members,"regular_files":len(bodies),"selected_complete_bodies":selected,"new_reference_or_native_execution":False}
out=O/"complete-archive-read.json"
with out.open("x") as f:json.dump(result,f,indent=2,sort_keys=True);f.write("\n")
print(json.dumps({"members":len(members),"regular_files":len(bodies),"selected":len(selected),"output":str(out),"bytes":out.stat().st_size,"sha256":hashlib.sha256(out.read_bytes()).hexdigest()},sort_keys=True))
for n,v in selected.items():
 if n.endswith(("/runtime-before.json","/reference-context.json","/observations-provenance.json")):
  print(n);print(v["text"])

