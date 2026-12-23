import argparse,base64,hashlib,io,json,tarfile
from pathlib import Path,PurePosixPath
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--inputs-sha256",required=True);a=p.parse_args();P=Path(__file__).resolve().parent
raw=(P/"EVIDENCE_INPUTS.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==a.inputs_sha256;I=json.loads(raw)
for name,want in I["files"].items():assert pin((P/name).read_bytes())==want,name
index=json.loads((P/"recorded/INDEX.json").read_bytes());members=json.loads((P/"recorded/MEMBERS.json").read_bytes())
data=b"".join(base64.b64decode((P/name).read_bytes(),validate=True)for name in sorted(index["parts"]));assert pin(data)==index["archive"]
O=Path(a.output).resolve();assert not O.exists()and P not in O.parents and O not in P.parents;O.mkdir(parents=True)
with tarfile.open(fileobj=io.BytesIO(data),mode="r:xz")as tf:
 rows=tf.getmembers();assert len(rows)==len(members)and sorted(x.name for x in rows)==sorted(members)
 for x in rows:
  n=PurePosixPath(x.name);assert x.isfile()and not x.issym()and not x.islnk()and not n.is_absolute()and".."not in n.parts and str(n)==x.name
  b=tf.extractfile(x).read();assert len(b)==x.size and pin(b)==members[x.name];t=O/x.name;t.parent.mkdir(parents=True,exist_ok=True)
  with t.open("xb")as f:assert f.write(b)==len(b)
actual={str(x.relative_to(O)):pin(x.read_bytes())for x in O.rglob("*")if x.is_file()};assert actual==members
report={"status":"PASS_ALL_RECORDED_EVIDENCE_BYTES_RESTORED","files":len(members),"bytes":sum(x["bytes"]for x in members.values()),"members":actual,"archive":index["archive"],"full_copy_contract_complete":False,"saved_error_text_parity":False}
out=O.parent/(O.name+".REPORT.json")
with out.open("xb")as f:f.write(enc(report))
print(json.dumps({"status":report["status"],"files":len(members),"report":{"path":str(out),**pin(out.read_bytes())}},sort_keys=True))
