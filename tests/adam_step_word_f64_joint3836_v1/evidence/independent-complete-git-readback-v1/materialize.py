"""Materialize every fixed Git blob without text rewriting, then verify the original restorer inverse."""
import base64,hashlib,json,stat
from pathlib import Path
R=Path("/run/heptatorch-optimizer-joint3836-workbench-v1/f64step-joint/raw-git-complete-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 transfer=json.loads((R/"transfer-index.json").read_bytes());need(transfer["commit"]=="4ac41cf9717322c94a86a4e1926f4f44ade6735c"and len(transfer["files"])==26,"exact immutable readback");out=R/"transport";out.mkdir(exist_ok=False)
 for row in transfer["files"]:
  text=(R/row["encoding_file"]).read_bytes();need(text.endswith(b"\n")and b"\n"not in text[:-1],"single exact encoded record");b=base64.b64decode(text[:-1],validate=True)
  need(pin(b)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob"],"entire exact Git SHA256/blob")
  rel=Path(row["path"]);need(not rel.is_absolute()and all(x not in("..",".")for x in rel.parts),"safe exact member");p=out/rel;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb")as f:f.write(b)
  p.chmod(row["mode"]);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==row["mode"]and p.stat().st_nlink==1,"entire new copy")
 mr=(out/"publication-manifest.json").read_bytes();need(pin(mr)=={"bytes":8000,"sha256":"47ad74b045c5f5a9f18f7d7de7dae024dfa6f545b674e54967c7387221412278"},"complete frozen publication")
 manifest=json.loads(mr);want={r["path"]:r for r in manifest["files"]};need(len(want)==25,"whole frozen public population")
 for row in transfer["files"]:
  if row["path"]=="publication-manifest.json":continue
  need(want[row["original_git_path"]]=={k:row[k]for k in("bytes","sha256","git_blob")}|{"path":row["original_git_path"],"mode":"100644"},"every exact manifest row")
 before=(out/"basis-restore.py").read_bytes();after=(out/"restore.py").read_bytes();original=(R.parent/"restore-readback.py").read_bytes();need(before==original,"complete original restorer unchanged")
 inv=json.loads((out/"restore-inverse.json").read_bytes());need(pin(before)==inv["original"]and pin(after)==inv["derived"],"whole inverse pins");b=before
 for e in inv["changes"]:
  x,y=e["before"].encode(),e["after"].encode();need(b.count(x)==e["count"],"forward cardinality");b=b.replace(x,y)
 need(b==after,"whole forward equality")
 for e in reversed(inv["changes"]):
  x,y=e["before"].encode(),e["after"].encode();need(b.count(y)==e["count"],"reverse cardinality");b=b.replace(y,x)
 need(b==before and len(inv["changes"])==2,"entire reverse equality")
 report={"schema":"heptatorch.final3836.raw-complete-independent-Git-readback.v1","status":"PASS_ALL26_GIT_BLOBS_AND_WHOLE_RESTORER_INVERSE","commit":transfer["commit"],"manifest":pin(mr),"files":26,"whole_inverse_changes":2,"original_restorer":pin(before),"derived_restorer":pin(after),"text_rewriting_performed":False,"physical_identities_inherited":False,"native_executed":False,"Torch_executed":False}
 (R/"git-readback-report.json").write_bytes(enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
