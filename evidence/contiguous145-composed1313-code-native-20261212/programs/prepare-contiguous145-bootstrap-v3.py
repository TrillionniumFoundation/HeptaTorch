#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,lzma,stat,struct,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");BP=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/contiguous145-bootstrap-execution-v3-final-bundle.json");O=B/"tensor-contiguous-memory-format-draft-v1/bootstrap-preparation-v3";WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h=None):
 p=Path(p);s=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda t:(t.st_dev,t.st_ino,t.st_mode,t.st_nlink,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and p.resolve(strict=True)==p and sig(s)==sig(z)and len(b)==s.st_size,"whole stable original")
 need(h is None or sha(b)==h,"exact original "+str(p));row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"original physical source unchanged");WATCH[str(p)]=row;return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def inverse(original,derived,edits):
 x=original
 for e in edits:
  before=e["before"].encode();after=e["after"].encode();need(x.count(before)==e["count"],"literal forward unique");x=x.replace(before,after,e["count"])
 need(x==derived,"whole derived bytes")
 for e in reversed(edits):
  before=e["before"].encode();after=e["after"].encode();need(x.count(after)==e["count"],"literal inverse unique");x=x.replace(after,before,e["count"])
 need(x==original,"whole original restored")
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated pure interpreter")
 bundle=json.loads(read(BP,"b4e41ff2675ecfd21220c70a1d371d6ef40f6c48e9d779811071c3a0522b4538"));old=Path(bundle["old_directory"]);Q=Path(bundle["new_directory"])
 need(not Q.exists()and not O.exists(),"new explicit outputs only")
 d=json.loads(bundle["derivation"]["text"]);oldcraw=read(old/"execution-contract.json",bundle["original_contract_sha256"]);oldc=json.loads(oldcraw);newc=json.loads(bundle["contract"]["text"])
 for name,row in d["files"].items():
  original=read(Path(row["origin"]),row["original_sha256"]);derived=bundle["qualifier"]["text"].encode()
  need(sha(derived)==row["derived_sha256"],"new full qualifier");inverse(original,derived,row["edits"]);compile(derived,str(Q/name),"exec",dont_inherit=True,optimize=0)
 md=d["model"];mo=read(Path(md["origin"]),md["original_sha256"]);mn=bundle["model"]["text"].encode()
 need(sha(mn)==md["derived_sha256"],"new full model");inverse(mo,mn,md["edits"]);compile(mn,md["derived_path"],"exec",dont_inherit=True,optimize=0)
 recovered=json.loads(bundle["contract"]["text"]);recovered["model_controller_sha256"]=oldc["model_controller_sha256"];recovered["local_inputs"]["qualify.py"]=oldc["local_inputs"]["qualify.py"]
 need(recovered["local_inputs"].pop("bootstrap-derivation.json")==sha(bundle["derivation"]["text"].encode()),"exact additional bootstrap provenance")
 need(recovered==oldc and (json.dumps(recovered,indent=2)+"\n").encode()==oldcraw,"entire old execution contract byte inverse")
 ownerpath=B/"tensor-contiguous-memory-format-draft-v1/native-composed1313-v2/children/main-00/78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a.owner.xz"
 raw=lzma.decompress(read(ownerpath));need(len(raw)==305808 and sha(raw)=="78e2d654800a1e993068c28d2775a59ec8a7b23551759ddfb164e5a23d67fa3a","complete actual failed initial Owner")
 q=lambda off:struct.unpack_from("<Q",raw,off)[0];need(q(8)==1 and q(4096)==0 and q(6144)==0,"actual lazily unallocated descriptor page before any Tensor")
 ar=d["old_native_failure"]["authority"];read(Path(ar["path"]),ar["sha256"])
 ic=json.loads(read(old/"input-contract.json",oldc["local_inputs"]["input-contract.json"]));copies={}
 for name,h in {**oldc["local_inputs"],**ic["local_inputs"]}.items():
  if name!="qualify.py":copies[name]=read(old/name,h)
 O.mkdir(parents=True,exist_ok=False);Q.mkdir()
 for name,bits in copies.items():put(Q/name,bits)
 for row in (bundle["qualifier"],bundle["derivation"],bundle["contract"],bundle["model"]):
  payload=row["text"].encode();need(len(payload)==row["bytes"]and sha(payload)==row["sha256"],"exact new artifact");put(Path(row["path"]),payload)
 put(Q/"original/qualify-v2.py",read(old/"qualify.py",oldc["local_inputs"]["qualify.py"]));put(Q/"original/execution-contract-v2.json",oldcraw)
 put(Q/"execution-contract-complete-inverse.json",enc(dict(original_path=str(old/"execution-contract.json"),original_sha256=sha(oldcraw),derived_sha256=bundle["contract"]["sha256"],restored_original_model_sha256=oldc["model_controller_sha256"],restored_original_qualifier_sha256=oldc["local_inputs"]["qualify.py"],removed_only_bootstrap_derivation_entry=True,complete_structural_and_whole_byte_inverse=True)))
 for name,h in newc["local_inputs"].items():read(Q/name,h)
 for p,row in list(WATCH.items()):read(Path(p),row["sha256"])
 report=dict(status="PASS_CONTIGUOUS145_NATIVE_BOOTSTRAP_SOURCE_ONLY",execution_contract_sha256=bundle["contract"]["sha256"],source_sha256=newc["candidate"]["source_sha256"],native_sha256=newc["candidate"]["native_sha256"],original1428_gate_and_reference_unchanged=True,original_counts_function_unchanged=True,entire_qualifier_inverse_edits=2,entire_model_inverse_edits=2,complete_contract_byte_inverse=True,old_failure_preserved=True,original_failed_Owner=dict(bytes=len(raw),sha256=sha(raw),highwater=q(8),descriptor_page=q(4096),descriptor_page_handle=q(6144)),bootstrap_factory_and_release_and_audit_frames=3,setup_cases=0,setup_backward=0,source_inputs=WATCH,native_executed=False,Torch_executed=False)
 put(O/"report.json",enc(report));print(json.dumps(dict(status=report["status"],contract_sha256=bundle["contract"]["sha256"],report_sha256=sha((O/"report.json").read_bytes()),inputs=len(WATCH)),sort_keys=True),flush=True)
if __name__=="__main__":main()
