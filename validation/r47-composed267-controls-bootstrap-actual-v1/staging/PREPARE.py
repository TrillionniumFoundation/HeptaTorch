"""Materialize the exact already-readback90 Git bytes from pinned local originals and inline transport metadata."""
import base64,hashlib,json,os,pathlib,struct,sys
P=pathlib.Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 need(not p.exists(),"fresh file "+str(p));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole write "+str(p))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated Python")
 qpath=P(sys.argv[1]);raw=qpath.read_bytes();need(hashlib.sha256(raw).hexdigest()==sys.argv[2],"staging request pin");q=json.loads(raw)
 root=P(q["package"]);code=P(q["controls"]);need(not root.exists()and not code.exists(),"fresh staging directories")
 members={n:s.encode()for n,s in q["inline"].items()};parent=P(q["parent"])
 for n,e in q["members"].items():
  if n.startswith("source_controls/"):
   b=(parent/n[len("source_controls/"):]).read_bytes();need(pin(b)==e,"original complete control "+n);members[n]=b
 ref=(parent/"high196/COMPLETE_ORIGINAL196.json").read_bytes();need(pin(ref)==q["reference"],"original reference")
 lines=ref.decode().splitlines(keepends=True);need("".join(lines).encode()==ref,"exact original lines")
 table=[];seen={};ids=[]
 for line in lines:
  if line not in seen:seen[line]=len(table);table.append(line)
  ids.append(seen[line])
 members["data/HIGH196_REFERENCE_LINES.json"]=(json.dumps(table,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
 members["data/HIGH196_REFERENCE_ORDER.u16le.base64"]=base64.b64encode(b"".join(struct.pack("<H",i)for i in ids))+b"\n"
 need(set(members)==set(q["members"])and len(members)==90,"complete90")
 for n,b in members.items():need(pin(b)==q["members"][n],"exact Git member "+n)
 for n,b in members.items():put(root/n,b)
 for n,s in q["execution_files"].items():put(code/n,s.encode())
 for n,b in members.items():need((root/n).read_bytes()==b,"all90 reread")
 R=dict(schema="r47.composed267.light90.staging.v1",status="PASS_EXACT90_STAGED",members=90,bytes=sum(map(len,members.values())),package=str(root),execution_controls=str(code),source_gate=False,native=False)
 put(P(q["staging_report"]),enc(R));print(json.dumps(R,sort_keys=True),flush=True)
if __name__=="__main__":main()
