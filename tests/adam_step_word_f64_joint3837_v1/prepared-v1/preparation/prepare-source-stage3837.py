"""Freeze the new source transfer as exact counted edits of the actual88a9 controller."""
import argparse,ast,base64,gzip,hashlib,json
from pathlib import Path
OLD_REQUEST=dict(bytes=4487,sha256="f53d298fb0b86fb3e56eeb8e8a5280fd5cb7e91068d7a7c6c7ba6aa45ef63ddc")
PARENT_INDEX=dict(bytes=12145,sha256="fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2")
ROOT="/tmp/HeptaTorch-F64-step16-joint3837-retain800-H-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("package","old-request","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();oldraw=a.old_request.read_bytes();need(pin(oldraw)==OLD_REQUEST,"whole actual88a9 request")
 q=json.loads(oldraw);need(q["job_id"]=="1a28e3e9052-774e-88a9"and q["timeout_seconds"]==1800 and q["args"][:4]==["-I","-S","-B","-c"]and len(q["args"])==5,"whole original source job budget")
 package=a.package;index=(package/"source-lock.json").read_bytes();lock=json.loads(index)
 wants={r["path"]:{k:r[k]for k in("bytes","sha256")}for r in lock["files"]};wants["source-lock.json"]=pin(index)
 need(len(wants)==99 and {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}==set(wants),"entire99 consumer package")
 rows=[]
 for name,want in sorted(wants.items()):
  raw=(package/name).read_bytes();need(pin(raw)==want,"entire exact source "+name);rows.append(dict(path=name,content=raw.decode(),**pin(raw)))
 raw=(json.dumps(dict(schema="heptatorch.f64-step16-joint3837.source-transfer.v1",files=rows),sort_keys=True,indent=2,allow_nan=False)+"\n").encode();compressed=gzip.compress(raw,mtime=0);stdin=base64.b64encode(compressed).decode()
 need(len(stdin.encode())<=1048576,"original tool stdin maximum; no widened transfer")
 old=q["args"][4];value=old;changes=[]
 def replace(before,after,count=1):
  nonlocal value
  need(before!=after and value.count(before)==count,"whole source transfer counted edit "+before)
  value=value.replace(before,after);changes.append(dict(before=before,after=after,count=count))
 replace("/tmp/HeptaTorch-F64-step16-joint3836-retain800-H-v1",ROOT)
 replace("len(compressed)==250352","len(compressed)=="+str(len(compressed)))
 replace("b1a2f86d85c746c8a26bac8e3d18f5ebcf7d2a935f47b261af3d68f02127769c",pin(compressed)["sha256"])
 replace("len(raw)==1199115","len(raw)=="+str(len(raw)))
 replace("7ee4e7a3075736511457bdf1c1af1500c443d7fdfeefaabb7dc7e5a25e87dca2",pin(raw)["sha256"])
 replace("heptatorch.f64-step16-joint3836.","heptatorch.f64-step16-joint3837.",2)
 replace('len(bundle["files"])==72','len(bundle["files"])==99')
 replace("len(lock)==12145","len(lock)=="+str(len(index)))
 replace(PARENT_INDEX["sha256"],pin(index)["sha256"],2)
 replace('process=package/"basis-process.py"','process=package/"basis-consumer/basis-process.py"')
 replace("PASS_ORIGINAL_F64_STEP16_CONSUMER_SOURCE72","PASS_ORIGINAL_F64_STEP16_CONSUMER_SOURCE99")
 check=value
 for e in reversed(changes):
  need(check.count(e["after"])==e["count"],"whole source reverse count");check=check.replace(e["after"],e["before"])
 need(check==old,"entire actual source producer recovered")
 before_tree=ast.parse(old);after_tree=ast.parse(value)
 original_call=next(n for n in ast.walk(before_tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="execute")
 new_call=next(n for n in ast.walk(after_tree)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="execute")
 need(ast.dump(original_call,include_attributes=False)==ast.dump(new_call,include_attributes=False),"entire original process1200 invocation")
 request=dict(host="desktop",executable=q["executable"],args=["-I","-S","-B","-c",value],cwd=q["cwd"],timeout_seconds=q["timeout_seconds"],idempotency_key="heptatorch-F64step16-joint3837-retain800-source-v1-"+pin(index)["sha256"][:12],stdin=stdin)
 need(request["timeout_seconds"]==1800 and q["cpu_quota_percent"]is None and q["memory_max_bytes"]is None and q["nice"]==0,"unchanged original outer and absence of new quota")
 inverse=dict(schema="heptatorch.f64-step16.joint3837.source-controller-inverse.v1",original=pin(old.encode()),derived=pin(value.encode()),changes=changes,whole_forward_reverse=True,original_outer_timeout_seconds=1800,original_child_timeout_seconds=1200,original_supervisor_unchanged=True)
 out=a.output;out.mkdir(parents=True,exist_ok=False)
 files={"original88a9-request.json":oldraw,"original88a9-controller.py":old.encode(),"controller.py":value.encode(),"controller-inverse.json":(json.dumps(inverse,sort_keys=True,indent=2)+"\n").encode(),"request.json":(json.dumps(request,sort_keys=True,indent=2)+"\n").encode(),"source-transfer.base64":stdin.encode(),"source-index.json":index}
 for name,b in files.items():
  with(out/name).open("xb")as f:f.write(b)
  (out/name).chmod(0o644)
 report=dict(schema="heptatorch.f64-step16.joint3837.source-transfer-preparation.v1",status="PASS_WHOLE_TRANSFER_SOURCE_INVERSE_ONLY",source_files=99,source_index=pin(index),compressed=pin(compressed),uncompressed=pin(raw),stdin=pin(stdin.encode()),whole_inverse_edits=len(changes),request=pin(files["request.json"]),controller=pin(value.encode()),root=ROOT,files={n:pin(b)for n,b in files.items()},remote_job_started=False,native_executed=False,Torch_executed=False)
 (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");(out/"report.json").chmod(0o644)
 print(json.dumps({k:report[k]for k in("status","source_files","source_index","compressed","stdin","whole_inverse_edits","request","controller")},sort_keys=True))
if __name__=="__main__":main()
