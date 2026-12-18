import base64,gzip,hashlib,json,os,stat,subprocess,sys,urllib.request
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-public-float-cumsum3604-native-H-v1")
URL="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/33fd5f4f90e291b2960a7d861aa5495dad7550b9/tools/current_runtime/public_float_cumsum_v1/evidence/cold-source-v1/input-bundle.json"
assert not ROOT.exists(),"new independent paired cold output"
with urllib.request.urlopen(URL,timeout=120) as response:
 raw=response.read(317749)
assert len(raw)==317748 and hashlib.sha256(raw).hexdigest()=="57cd7bd7654e73eb0b0bd816f2b16408f4d253faa5fb8ccd34205591ef2d6783","complete immutable package"
bundle=json.loads(raw);assert bundle["schema"]=="heptatorch.public-cumsum3604.complete-cold-package.v1" and len(bundle["files"])==29
ROOT.mkdir(parents=True,exist_ok=False)
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(0o644);assert p.read_bytes()==b
put(ROOT/"original-input-bundle.json",raw)
PACKAGE=ROOT/"package"
for f in bundle["files"]:
 n=PurePosixPath(f["name"]);assert str(n)==f["name"] and not n.is_absolute() and ".." not in n.parts
 b=base64.b64decode(f["base64"],validate=True);assert len(b)==f["bytes"] and hashlib.sha256(b).hexdigest()==f["sha256"]
 put(PACKAGE/f["name"],b)
 if f["name"].endswith(".py"):compile(b,str(PACKAGE/f["name"]),"exec")
check=subprocess.run(["/usr/bin/python3","-I","-S","-B",str(PACKAGE/"verify_build.py")],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
put(ROOT/"builder-inverse.stdout",check.stdout);put(ROOT/"builder-inverse.stderr",check.stderr)
assert check.returncode==0 and not check.stderr
REF=Path("/tmp/HeptaTorch-public-float-cumsum224-reference-v1/actual-provenance/cumsum-report.json")
a=REF.lstat();ref=REF.read_bytes();z=REF.lstat()
assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
assert len(ref)==664627 and hashlib.sha256(ref).hexdigest()=="94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f"
compressed=gzip.compress(ref,mtime=0);assert gzip.decompress(compressed)==ref
put(ROOT/"original-reference-report.json.gz",compressed)
put(ROOT/"reference-copy.json",(json.dumps(dict(path=str(REF),bytes=len(ref),sha256=hashlib.sha256(ref).hexdigest(),gzip_bytes=len(compressed),gzip_sha256=hashlib.sha256(compressed).hexdigest(),reference_unchanged=REF.read_bytes()==ref,Torch_executed=False),sort_keys=True,indent=2)+"\n").encode())
lock=json.loads((PACKAGE/"native-builder-lock.json").read_bytes())
argv=["/usr/bin/python3","-I","-S","-B",str(PACKAGE/"resource_build.py"),"--parent","/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta","--builder",lock["builder"],"--compiler",lock["compiler"],"--linker",lock["linker"],"--supervisor",lock["supervisor"],"--repository",str(ROOT),"--output",str(ROOT/"native-sampled-v1")]
put(ROOT/"actual-argv.json",(json.dumps(argv,indent=2)+"\n").encode())
print(json.dumps(dict(status="PASS_COMPLETE29_CUMSUM_COLD_SOURCE_INPUTS",four_whole_builder_inverses=True,Torch_executed=False)),flush=True)
os.execv(argv[0],argv)
