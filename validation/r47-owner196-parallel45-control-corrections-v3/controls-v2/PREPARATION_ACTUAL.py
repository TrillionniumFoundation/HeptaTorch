import hashlib,json,os,subprocess,time
from pathlib import Path
out=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/owner-parallel45-preparation-actual-v2");out.mkdir()
def put(n,b):
 p=out/n
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
argv=["/usr/bin/python3","-I","-S","-B","/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/OWNER_PARALLEL45_V2_PREPARE.py","/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/OWNER_PARALLEL45_V2_TRANSPORT.json","058f6a32782efd0e571402b3632c46d63f0452c383478b5fd169ac71cb9a0e67"]
t=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=70,env={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"})
r=dict(schema="r47.owner196.parallel45.preparation-actual.v2",host="desktop",command=argv,exit_code=p.returncode,elapsed_seconds=time.monotonic()-t,stdout=put("stdout.log",p.stdout),stderr=put("stderr.log",p.stderr),model_executed=False,HIA_executed=False)
a=put("ACTUAL.json",(json.dumps(r,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(dict(actual=a,**r),sort_keys=True),flush=True)
raise SystemExit(p.returncode)
