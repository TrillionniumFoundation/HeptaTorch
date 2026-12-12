#!/usr/bin/env python3
"""Install a create-only protocol115 framework and execute complete source admission."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,sys,time,traceback
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def dump(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__,"isolated whole-source preparation")
 need(sha(Path(__file__).read_bytes())==a.expected_self_sha256,"entire installer identity")
 raw=a.payload.read_bytes();need(sha(raw)==a.expected_payload_sha256,"whole frozen source payload")
 payload=json.loads(raw);q=Path(payload["directory"]);need(q==Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/tensor_rankn_geometry_protocol_qualification_v1"),"explicit independent new directory")
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 try:
  files=payload["files"];need(len(files)==9 and "source-contract.json"in files,"all source files")
  q.mkdir(parents=True,exist_ok=False)
  for name,row in files.items():
   b=row["text"].encode();need(name==Path(name).name and len(b)==row["bytes"]and sha(b)==row["sha256"],"complete payload atom")
   with(q/name).open("xb")as f:f.write(b)
   if name.endswith(".py"):compile(b,str(q/name),"exec",dont_inherit=True,optimize=0)
  inventory={}
  def bind(path,pin=None):
   path=Path(path);s0=path.stat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(s0.st_mode)and s0.st_nlink==1,"canonical single regular input")
   b=path.read_bytes();s1=path.stat();identity=lambda z:(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns,z.st_mode)
   need(identity(s0)==identity(s1)and len(b)==s0.st_size and(pin is None or sha(b)==pin),"whole stable input")
   row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s0.st_mode));need(str(path)not in inventory or inventory[str(path)]==row,"one complete input identity");inventory[str(path)]=row;return b
  support=q/"support.py";body=bind(support,files["support.py"]["sha256"]);sp=importlib.util.spec_from_file_location("rankn_protocol115_actual_source_support",support)
  s=importlib.util.module_from_spec(sp);sys.modules[sp.name]=s;exec(compile(body,str(support),"exec",dont_inherit=True,optimize=0),s.__dict__)
  c,rows,proof=s.admit(files["source-contract.json"]["sha256"],bind)
  gate=s.load(q/"gate.py","rankn_protocol115_source_gate",c["local_inputs"]["gate.py"],bind)
  controls=s.load(q/"source_controls.py","rankn_protocol115_source_controls",c["local_inputs"]["source_controls.py"],bind)
  result=controls.check(s,c,gate);need(len(rows)==115 and len(result["contract_refusals"])==12 and len(result["constructed_packets"])==115,"all new protocol source controls")
  dump(a.output/"source-controls.json",result);dump(a.output/"source-proof.json",proof)
  for spelling,row in list(inventory.items()):need(len(bind(Path(spelling),row["sha256"]))==row["bytes"],"all inputs unchanged after full admission")
  need({x.name for x in q.iterdir()}==set(files),"exact new directory census")
  dump(a.output/"input-inventory.json",inventory)
  report=dict(status="PASS_PROTOCOL115_SOURCE_ONLY",directory=str(q),payload_sha256=sha(raw),source_sha256=s.SOURCE_SHA,native_sha256=s.NATIVE_SHA,
   source_contract_sha256=files["source-contract.json"]["sha256"],producer_sha256=files["qualify.py"]["sha256"],reader_sha256=files["read_record.py"]["sha256"],
   source_controls_sha256=sha((a.output/"source-controls.json").read_bytes()),source_proof_sha256=sha((a.output/"source-proof.json").read_bytes()),
   input_inventory_sha256=sha((a.output/"input-inventory.json").read_bytes()),input_files=len(inventory),cases=115,local_contract_refusals=12,
   inherited_contract_refusals=8,inherited_HIA_hash_refusals=39,semantic_mutations_executed=0,native_executed=False,Torch_executed=False,
   whole_original_framework_inverse=True,seconds=time.monotonic()-started)
  dump(a.output/"report.json",report);print(json.dumps(dict(report=report,report_sha256=sha((a.output/"report.json").read_bytes()))),flush=True)
 except BaseException:
  dump(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),native_executed=False,Torch_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("payload","output"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-payload-sha256","expected-self-sha256"):p.add_argument("--"+n,required=True)
 main(p.parse_args())
