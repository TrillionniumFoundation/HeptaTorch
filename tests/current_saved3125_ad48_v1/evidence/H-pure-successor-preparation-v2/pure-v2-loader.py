import hashlib,json,os,runpy,stat,urllib.request
from pathlib import Path
old_paths=(
"/tmp/HeptaTorch-current3125-original48-pure-v1",
"/tmp/HeptaTorch-current3125-original48-pure-request-v1",
"/tmp/HeptaTorch-current3125-original48-H-pure-request-v1.py")
fence=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs/1a2856bba29-774e-2ce2/launch.json")
def check_original_fence_and_absence():
 s=fence.lstat()
 assert stat.S_ISREG(s.st_mode) and not fence.is_symlink() and s.st_size==820
 b=fence.read_bytes()
 assert len(b)==820 and hashlib.sha256(b).hexdigest()=="d24267a8121458fedd74b7bb50f73c527c244b4dd43200b2f41517851058c19e"
 for x in old_paths:
  try:os.lstat(x)
  except FileNotFoundError:continue
  raise RuntimeError("old expected output exists: "+x)
 return {"future_original_fence_sha256":hashlib.sha256(b).hexdigest(),"old_expected_paths_all_absent":True,"historical_execution_outcome":"unknown","current_process_quiescence_verified":False}
before=check_original_fence_and_absence()
u="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/fbe064cc59eb7aac3333c4dd1d5eae7c4b06d06e/tests/current_saved3125_ad48_v1/evidence/H-pure-successor-preparation-v2/H-pure-request.py"
p=Path("/tmp/HeptaTorch-current3125-original48-H-pure-request-v2.py")
with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"HeptaTorch-fixed-source"}),timeout=60) as r:
 assert r.status==200
 b=r.read(15556)
 assert r.read(1)==b""
assert len(b)==15555 and hashlib.sha256(b).hexdigest()=="8b61046243bcc752e9aef36309d7be638770e1124250ba23c91b42d62f0e97dd"
fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,"wb") as f:f.write(b)
assert p.read_bytes()==b
assert check_original_fence_and_absence()==before
print(json.dumps({"schema":"heptatorch.current3125.pure-independent-identity-guard.v2","guard":before,"new_request_sha256":hashlib.sha256(b).hexdigest()},sort_keys=True),flush=True)
runpy.run_path(str(p),run_name="__main__")
