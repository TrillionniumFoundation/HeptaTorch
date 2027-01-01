import hashlib,json,os,sys,urllib.request
from pathlib import Path
root=Path(sys.argv[2]);root.mkdir(parents=True,exist_ok=False)
p=root/"ORIGINAL_ARTIFACT.zip"
h=hashlib.sha256();n=0
with urllib.request.urlopen(sys.argv[1],timeout=45) as r,p.open("xb") as w:
 while True:
  b=r.read(1048576)
  if not b: break
  n+=len(b)
  if n>11902703: raise ValueError("official ZIP size exceeded")
  h.update(b);w.write(b)
 w.flush();os.fsync(w.fileno())
assert n==11902703 and h.hexdigest()=="e0ec76fffad7ba766e978e5aa7c9b1c9781dc04aa87ab7cdf93e0c470dded490"
print(json.dumps({"status":"PASS_COMPLETE_OFFICIAL_ARTIFACT_DOWNLOAD","path":str(p),"bytes":n,"sha256":h.hexdigest()}))
