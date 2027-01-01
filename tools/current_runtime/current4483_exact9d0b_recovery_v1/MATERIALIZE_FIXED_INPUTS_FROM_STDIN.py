import ast,base64,hashlib,json,os,signal,sys,termios
from pathlib import Path
signal.alarm(120)
fd=sys.stdin.fileno()
a=termios.tcgetattr(fd);a[3]&=~(termios.ECHO|termios.ICANON);termios.tcsetattr(fd,termios.TCSANOW,a)
print("READY_FIXED_INPUT_BYTES",flush=True)
want=int(sys.argv[1]);parts=[];total=0
while total<want:
 b=os.read(fd,min(65536,want-total))
 if not b:raise AssertionError("early input EOF")
 parts.append(b);total+=len(b)
data=base64.b64decode(b"".join(parts),validate=True);j=json.loads(data)
root=Path(sys.argv[2]);assert not root.exists()
root.mkdir(parents=True,exist_ok=False)
rows=[]
for x in j["files"]:
 b=x["text"].encode();e=x["expected"];g=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
 assert len(b)==e["bytes"] and hashlib.sha256(b).hexdigest()==e["sha256"] and g==e["git_blob_sha"]
 p=root/x["name"]
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 if p.suffix==".py":ast.parse(b);compile(b,str(p),"exec")
 rows.append({"name":x["name"],"bytes":len(b),"git_blob_sha":g})
print(json.dumps({"status":"PASS_ALL13_FIXED_GIT_INPUTS_MATERIALIZED_AND_CONTROLLER_AST","root":str(root),"files":rows},sort_keys=True),flush=True)
