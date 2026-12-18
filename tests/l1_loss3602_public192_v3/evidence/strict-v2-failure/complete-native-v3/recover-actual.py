from pathlib import Path
import zlib,hashlib,tarfile,io,json,os
r=Path("/tmp/HeptaTorch-root-recovery-v1/complete-native192-v3");packed=(r/"complete.tar.gz").read_bytes()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(packed)==dict(bytes=671251,sha256="5d75ae04aa2ae3557ff54be53d2c8741a46bcfe68a7ec05c77920cdc02a6977f")
d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
assert pin(raw)==dict(bytes=8017920,sha256="b691116b1ae2769d40b2f8239d6cffcdedec8bd2bd61265590cbdf8851b174a4")
out=r/"recovered";out.mkdir(exist_ok=False)
with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as tf:
 index=tf.extractfile("index.json").read();assert pin(index)==dict(bytes=259039,sha256="5cfb23d462b23b8e781d84ce5a118d6359f504cd911059e70b01a55e3c4182b4")
 doc=json.loads(index);rows=doc["files"];assert len(rows)==1381 and len({q["path"] for q in rows})==1381
 names={"index.json"}|{"objects/"+q["sha256"] for q in rows};members=tf.getmembers();assert len(members)==len(names)==979 and {m.name for m in members}==names and all(m.isfile() and not m.issym() and not m.islnk() for m in members)
 cache={}
 for q in rows:
  name="objects/"+q["sha256"]
  if name not in cache:cache[name]=tf.extractfile(name).read()
  b=cache[name];assert pin(b)==dict(bytes=q["bytes"],sha256=q["sha256"])
  path=Path(q["path"]);assert not path.is_absolute() and ".." not in path.parts and 0<=q["mode"]<=511
  dest=out/path;dest.parent.mkdir(parents=True,exist_ok=True)
  with dest.open("xb") as f:f.write(b)
  os.chmod(dest,q["mode"]);assert dest.read_bytes()==b and (dest.stat().st_mode&511)==q["mode"]
 for q in rows:assert pin((out/q["path"]).read_bytes())==dict(bytes=q["bytes"],sha256=q["sha256"])
 aggregate=(out/"observed/native/report.json").read_bytes()
 assert pin(aggregate)==dict(bytes=1313608,sha256="1f5d8da526f518524d751bcd3f173c026b5e7b01806de53f6893d955a19dada9")
 proof=dict(schema="heptatorch.complete-l1-native192-recovery.v3",status="PASS_COMPLETE_ALL1381_FILES_RECOVERED",files=len(rows),distinct_objects=len(cache),logical_bytes=sum(q["bytes"] for q in rows),gzip=pin(packed),tar=pin(raw),index=pin(index),native_report=pin(aggregate),all_original_file_bytes_and_modes_preserved=True,all_64bit_observation_words_preserved=True,numerical_comparison_passed=False,known_strict_difference_count=32,native_executed_here=False,Torch_executed_here=False)
 (r/"recovery-report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof),flush=True)
