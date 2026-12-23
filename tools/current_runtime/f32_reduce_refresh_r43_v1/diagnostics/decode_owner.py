import hashlib,json,os,struct,sys,zlib
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);O.mkdir(mode=0o700,exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def u(b,p):assert 0<=p<=len(b)-8;return struct.unpack_from("<Q",b,p)[0]
rows=[]
for case in q["cases"]:
 phases={}
 for phase,snap in case["snapshots"].items():
  p=Path(snap["archive"]["path"]);cb=p.read_bytes();assert pin(cb)=={k:snap["archive"][k]for k in("bytes","sha256")};b=zlib.decompress(cb);assert pin(b)=={k:snap[k]for k in("bytes","sha256")}
  slots=u(b,139264+16);db=139264+144+552*slots
  def addr(v):return db+(v&((1<<63)-1)) if v>=1<<63 else v
  def get(v):return u(b,addr(v))
  nodes={}
  for ident in range(1,u(b,8)+1):
   p=get(4096+(ident>>8)*8)+(ident&255)*672;a=addr(p);assert 0<=a and a+672<=len(b)
   nodes[str(ident)]={"descriptor":p,"owner_offset":a,"all84":[u(b,a+k)for k in range(0,672,8)],"fields":{str(k):u(b,a+k)for k in q["fields"]}}
  phases[phase]={"owner":pin(b),"slots":slots,"data_base":db,"nodes":nodes}
 rows.append({"method":case["method"],"handles":case["handles"],"phases":phases})
out={"status":"PASS_COMPLETE_OWNER_DESCRIPTOR_DECODING","source_report":q["source_report"],"all_whole_owner_snapshots_checked":True,"cases":rows}
raw=(json.dumps(out,indent=2,sort_keys=True)+"\n").encode();p=O/"REPORT.json";p.write_bytes(raw);assert p.read_bytes()==raw
(O/"controller.py").write_text(q["controller"]);(O/"request.json").write_text(json.dumps(q,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":out["status"],"report":{"path":str(p),**pin(raw)},"cases":[{"method":r["method"],"phases":{ph:{"nodes":{n:{"fields":x["fields"]}for n,x in p["nodes"].items()}}for ph,p in r["phases"].items()}}for r in rows]},sort_keys=True),flush=True)
