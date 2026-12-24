import argparse,base64,hashlib,json,pathlib,tarfile,io
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
a=argparse.ArgumentParser();a.add_argument("--repository",required=True);a.add_argument("--output",required=True);q=a.parse_args();root=P(q.repository).resolve();out=P(q.output).absolute();assert not out.exists()
index=json.loads((P(__file__).parent/"ARCHIVE.json").read_bytes());parts=[]
for e in index["parts"]:
 p=root/e["path"];assert p.is_file()and not p.is_symlink();b=p.read_bytes();assert pin(b)==e["encoded"];raw=base64.b64decode(b,validate=False);assert pin(raw)==e["decoded"];parts.append(raw)
raw=b"".join(parts);assert pin(raw)==index["archive"];out.mkdir(parents=True)
with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tf:
 seen=set()
 for m in tf.getmembers():
  assert m.isfile()and not P(m.name).is_absolute()and ".."not in P(m.name).parts and m.name not in seen;seen.add(m.name);b=tf.extractfile(m).read();e=index["members"][m.name];assert pin(b)=={k:e[k]for k in("bytes","sha256")}and m.mode==e["mode"];p=out/m.name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:assert f.write(b)==len(b)
  p.chmod(m.mode);assert pin(p.read_bytes())=={k:e[k]for k in("bytes","sha256")}
 assert seen==set(index["members"])
print(json.dumps(dict(status="PASS_COMPLETE_EVIDENCE_BYTES_AND_MODES_RESTORED",files=len(seen),bytes=sum(x["bytes"]for x in index["members"].values()),native_executed=False)),flush=True)
