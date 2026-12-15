import hashlib,json,os,sys
from pathlib import Path
root=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v2")
reader=root/"reader.py";helper=root/"offsets.py"
assert hashlib.sha256(reader.read_bytes()).hexdigest()=="ab1df2c165d0c57a05af718cb221fd6e66db86e92b8459bb84bb212cd1f5376b"
assert hashlib.sha256(helper.read_bytes()).hexdigest()=="0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b"
authority=root/"indexed331-authority.json"
with authority.open("x")as f:json.dump(json.load(sys.stdin),f,sort_keys=True,indent=2);f.write("\n")
with (root/"indexed331-launch.py").open("x")as f:f.write(sys.argv[1])
os.execv(sys.executable,[sys.executable,"-I","-S","-B",str(reader),"--group","indexed331","--repository","/home/qian-qi/heptatorch-1b03-indexed331-current2019-src-v2/repository","--run","/home/qian-qi/heptatorch-1b03-indexed331-current2019-run-v1","--build","/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native","--helper",str(helper),"--authority",str(authority),"--output",str(root/"indexed331"),"--driver-sha","17a244758798285a5b4583229c8ace6f34dd214dc98fcfcaff0c884c72708ac8"])
