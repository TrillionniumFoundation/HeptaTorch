#!/usr/bin/env python3
"""Stage the complete fixed integration-input deployer; execute no candidate or source gate."""
import argparse,base64,hashlib,json,os,re,stat,sys,urllib.request,zlib
from pathlib import Path
PYTHON="/tmp/heptatorch-python31216-runtime-desktop-c10d-v1/runtime/bin/python3.12"
PYTHON_PIN=(13363368,"ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796")
NAMES={"deploy_integration_v2.py","integration_plan.py","integration_receipts.py","deployment-inputs.json",
 "basis/assemble.py","basis/foundation.py","basis/foundation-manifest.json","basis/foundation-report.json",
 "basis/supplement-manifest.json","basis/components-manifest.json","basis/materializer-files.json",
 "new-components-manifest.json","new-materializer-files.json","replacement-files.json","update-plan.json"}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("complete integration input stage: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def physical(path):
 s=path.lstat();return{k:getattr(s,k)for k in FIELDS}
def read(path):
 need(path.is_absolute()and path.resolve(strict=True)==path,"ordinary canonical stage input")
 before=physical(path);need(stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"ordinary single-link stage input")
 with path.open("rb")as stream:
  need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"same opened stage input")
  raw=stream.read()
  need({k:getattr(os.fstat(stream.fileno()),k)for k in FIELDS}==before,"whole opened stage input")
 need(physical(path)==before and len(raw)==before["st_size"],"stable complete stage input")
 return raw,before
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True);need(path.parent.resolve(strict=True)==path.parent,"physical staged parent")
 with path.open("xb")as stream:stream.write(raw)
 path.chmod(0o644);got,record=read(path);need(got==raw and stat.S_IMODE(record["st_mode"])==0o644,"whole new staged member")
 return record
def parse(raw):
 def pairs(items):
  value={}
  for key,item in items:need(key not in value,"unique JSON key");value[key]=item
  return value
 def constant(value):raise ValueError("nonfinite JSON constant: "+value)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for name in("ref","expected-payload-sha256","expected-inputs-sha256"):p.add_argument("--"+name,required=True)
 for name in("program-directory","output"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args()
 need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
  and sys.implementation.name=="cpython"and tuple(sys.version_info[:3])==(3,12,16)and sys.executable==PYTHON,
  "actual frozen CPython3.12.16 with every original assertion")
 need(re.fullmatch("[0-9a-f]{40}",a.ref)is not None and all(re.fullmatch("[0-9a-f]{64}",v)is not None
  for v in(a.expected_payload_sha256,a.expected_inputs_sha256)),"immutable complete stage locks")
 own=Path(__file__).resolve(strict=True);own_raw,own_id=read(own)
 python=Path(PYTHON);python_raw,python_id=read(python);need((len(python_raw),sha(python_raw))==PYTHON_PIN,"whole frozen Python")
 root=a.program_directory.absolute();out=a.output.absolute()
 need(root.parent.resolve(strict=True)==root.parent and out.parent.resolve(strict=True)==out.parent
  and not root.exists()and not root.is_symlink()and not out.exists()and not out.is_symlink()
  and not root.is_relative_to(out)and not out.is_relative_to(root),"two separate fresh physical stage/output roots")
 old_umask=os.umask(0o022);root.mkdir();write(root/"stage-executed.py",own_raw)
 url="https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/"+a.ref+"/tools/current_runtime/f64_factory3485_noalias_acceptance_deployment_v1/integration-v2-payload.json.gz"
 with urllib.request.urlopen(url,timeout=60)as response:
  need(response.status==200,"complete immutable payload response");packed=response.read()
 need(sha(packed)==a.expected_payload_sha256,"whole explicitly pinned gzip payload")
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"entire gzip CRC and EOF without concatenated members")
 value=parse(raw);rows=value["files"]
 need(value["schema"]=="heptatorch.noalias-acceptance.complete-integration-deployment-payload.v1"
  and type(rows)is list and len(rows)==len(NAMES)and {r["name"]for r in rows}==NAMES,"all15 exact deployment inputs")
 records={}
 for row in rows:
  name=row["name"];body=base64.b64decode(row["base64"],validate=True)
  need(type(row["bytes"])is int and len(body)==row["bytes"]and sha(body)==row["sha256"]
   and git(body)==row["git_blob_sha1"]and type(row["mode"])is int and row["mode"]==0o644,"complete staged input byte/Git/mode pin")
  records[name]=dict(path=str(root/name),bytes=len(body),sha256=sha(body),git_blob_sha1=git(body),mode=0o644,
   physical_identity=write(root/name,body))
 need(sha((root/"deployment-inputs.json").read_bytes())==a.expected_inputs_sha256,"entire explicit deployment input lock")
 write(root/"payload.json.gz",packed)
 argv=[PYTHON,"-I","-S","-B",str(root/"deploy_integration_v2.py"),"--inputs",str(root/"deployment-inputs.json"),
  "--expected-inputs-sha256",a.expected_inputs_sha256,"--output",str(out)]
 report=dict(schema="heptatorch.noalias-acceptance.complete-integration-deployment-stage.v1",
  ref=a.ref,url=url,payload_bytes=len(packed),payload_sha256=sha(packed),complete_raw_bytes=len(raw),complete_raw_sha256=sha(raw),
  download_timeout_seconds=60,automatic_retries=0,files=records,original_umask=old_umask,explicit_umask=0o022,
  argv=argv,Python=sys.version,compiler_executed=False,native_executed=False,Torch_executed=False,source_gates_executed=False)
 write(root/"stage-launch.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
 for name,row in records.items():
  body,physical=read(root/name);need(len(body)==row["bytes"]and sha(body)==row["sha256"]and git(body)==row["git_blob_sha1"]
   and physical==row["physical_identity"],"every complete staged member unchanged")
 need(read(python)==(python_raw,python_id)and read(own)==(own_raw,own_id),"whole frozen Python and stage producer unchanged")
 print(json.dumps(dict(schema=report["schema"],ref=a.ref,files=len(records),payload_sha256=sha(packed),argv=argv,
  source_gates_executed=False,native_executed=False),sort_keys=True),flush=True)
 os.execv(PYTHON,argv)
if __name__=="__main__":main()
