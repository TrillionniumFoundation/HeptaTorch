"""Independent complete archive and inverse replay for the integer classification candidate."""
import hashlib,json,re,tarfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASE=Path("/workspace/scratch/d5c0a953b5f8/type54-static/SOURCE.tar.xz")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
def check(x,r,m):need(pin(x)==dict(bytes=r["bytes"],sha256=r["sha256"]),m)
praw=(ROOT/"PATCH.json").read_bytes()
patch=json.loads(praw)
check(praw,{"name":"prepared-v2/PATCH_WITH_WHOLE_INVERSES.json","path":"prepared-v2/PATCH_WITH_WHOLE_INVERSES.json","sha":"05d842ce9009daff950c151a300c797ec3ec3c88","bytes":125895,"sha256":"e6cad416853dfa81e2176d9974164cb44821c0365693974d039d4114f8fa7d65","whole_source_verified":true},"complete patch source")
archive=BASE.read_bytes()
check(archive,dict(bytes=2585348,sha256="4017b0ce64d6187a5ff9fc9dba042a908d838475c43d044232e66c63083fa8c9"),"entire original source archive")
before={}
with tarfile.open(BASE,"r:xz")as tf:
 for m in tf.getmembers():
  need(m.isfile()or m.isdir(),"only ordinary archive members")
  if m.isfile():
   need(m.name not in before and m.name in patch["all110_before"],"unique authorized source member")
   raw=tf.extractfile(m).read()
   check(raw,patch["all110_before"][m.name],"whole original member "+m.name)
   before[m.name]=raw
need(len(before)==110 and set(before)==set(patch["all110_before"])==set(patch["all110_after"]),"complete 110 source population")
current=dict(before)
steps=[]
for e in patch["whole_file_edits"]:
 raw=current[e["path"]];check(raw,e["whole_before"],"whole edit input")
 old=e["before_utf8"].encode();new=e["after_utf8"].encode()
 need(raw.count(old)==1 and raw.find(old)==e["offset"],"unique exact source edit")
 raw=raw[:e["offset"]]+new+raw[e["offset"]+len(old):]
 check(raw,e["whole_after"],"whole edit output");current[e["path"]]=raw
 steps.append(dict(path=e["path"],offset=e["offset"],before=pin(old),after=pin(new)))
manifest="source82/tools/current_runtime/source/manifest.json"
need(current[manifest]==patch["manifest_before_utf8"].encode(),"whole original manifest")
current[manifest]=patch["manifest_after_utf8"].encode()
for name,raw in current.items():check(raw,patch["all110_after"][name],"whole candidate member "+name)
changed={name for name in current if current[name]!=before[name]}
need(changed==set(patch["changed_files"])and len(changed)==4,"exact four changed complete files")
runtime="source82/tools/current_runtime/source/runtime.hepta"
for name,f in patch["functions"].items():
 old=f["before_utf8"].encode();new=f["after_utf8"].encode()
 need(before[runtime].count(old)==1 and current[runtime].count(new)==1,"whole changed function membership")
 check(old,f["before"],"whole original function");check(new,f["after"],"whole changed function")
need(len(patch["functions"])==2,"exact two changed HIA functions")
pattern=rb"(?ms)^fn rankn_mixed_compare_admit\(.*?^end(?:\n|$)"
old_helper=re.findall(pattern,before[runtime]);new_helper=re.findall(pattern,current[runtime])
need(len(old_helper)==1 and old_helper==new_helper,"shared mixed comparison admission unchanged")
oldm=json.loads(before[manifest]);newm=json.loads(current[manifest])
need(len(oldm["units"])==len(newm["units"])==64,"original 64 units")
delta=[]
def compare(a,b,path=()):
 if type(a)is not type(b):delta.append(path);return
 if isinstance(a,dict):
  need(set(a)==set(b),"manifest keys unchanged")
  for k in a:compare(a[k],b[k],path+(k,))
 elif isinstance(a,list):
  need(len(a)==len(b),"manifest list lengths unchanged")
  for i,(x,y)in enumerate(zip(a,b)):compare(x,y,path+(i,))
 elif a!=b:delta.append(path)
compare(oldm,newm)
need(set(delta)=={("name",),("runtime","blocks"),("runtime","instructions"),("runtime","sha256"),("units",7,"sha256"),("units",8,"sha256")},"only exact six manifest metadata leaves")
candidate_runtime=pin(current[runtime])
need(len(re.findall(rb"(?m)^fn ",current[runtime]))==4470,"all 4470 definitions retained")
current[manifest]=patch["manifest_before_utf8"].encode()
for e in reversed(patch["whole_file_edits"]):
 raw=current[e["path"]];check(raw,e["whole_after"],"whole reverse input")
 old=e["before_utf8"].encode();new=e["after_utf8"].encode()
 need(raw[e["offset"]:e["offset"]+len(new)]==new and raw.count(new)==1,"unique reverse source region")
 raw=raw[:e["offset"]]+old+raw[e["offset"]+len(new):]
 check(raw,e["whole_before"],"whole reverse output");current[e["path"]]=raw
need(current==before,"every original source byte recovered")
receipt=dict(schema="r54.smallint-classify.root-whole-source-replay.v1",status="PASS_ALL_110_SOURCE_BYTES_AND_WHOLE_REVERSAL_NATIVE_UNBOUND",source_files=110,changed_files=sorted(changed),unchanged_files=106,functions=4470,new_helpers=0,units=64,whole_forward_steps=len(steps),whole_reverse_steps=len(steps),manifest_leaf_changes=[list(p)for p in delta],candidate_runtime=candidate_runtime,shared_mixed_comparison_helper=pin(old_helper[0]),steps=steps,native_executed=False,native_image_size=None,native_limit_bytes=16777216)
out=(json.dumps(receipt,sort_keys=True,indent=2)+"\n").encode()
(ROOT/"ROOT_REPLAY.json").write_bytes(out)
print(out.decode(),end="")
