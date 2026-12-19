#!/usr/bin/env python3
"""Read the real3700 source/cold/resource evidence; never create replacement receipts."""
import argparse,contextlib,hashlib,importlib.util,io,json,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
NATIVE={"bytes":13471744,"sha256":"020fe49aa06cf8374357cb3d828c7577bcdafe72866171805f3ac4c45a857ba6"}
PAIR={"bytes":149695,"sha256":"4ffa9c51d8b58508313eb4b758daa7ca88553c6a164afad196ffade40d97c2f1"}
PROOF={"bytes":1229792,"sha256":"9b30f13655ca869bf4db856da4503ae91a2cde6d4bcf6140d204d9de1b1f560b"}
def need(v,m):
 if not v:raise ValueError("complete3700 reader: "+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(s):return tuple(getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
class Inputs:
 def __init__(self,parent=None):self.parent=parent;self.records={};self.identities={}
 def read(self,path,want=None):
  path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete physical input")
  before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"ordinary single-link file")
  raw=path.read_bytes();after=path.lstat();actual=pin(raw)
  need(identity(before)==identity(after) and len(raw)==after.st_size,"stable full physical file")
  if want is not None:
   need(actual==(want if isinstance(want,dict) else dict(bytes=len(raw),sha256=want)),"whole expected source/receipt")
  if self.parent is not None:need(self.parent(path,actual["sha256"])==raw,"caller and independent reader full bytes agree")
  name=str(path);row=dict(actual,mode=stat.S_IMODE(after.st_mode))
  if name in self.records:need(self.records[name]==row and self.identities[name]==identity(after),"all original bytes modes and identities unchanged")
  self.records[name]=row;self.identities[name]=identity(after);return raw
 def recheck(self):
  for name,row in list(self.records.items()):self.read(Path(name),{k:row[k] for k in ("bytes","sha256")})
def module(path,name,I,want=None):
 raw=I.read(path,want);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def source(I,expected_policy,expected_lock):
 lock_raw=I.read(HERE/"source-lock.json",expected_lock);lock=json.loads(lock_raw)
 need(lock["schema"]=="heptatorch.original35.common3700.current-receipt-reader.source-lock.v1","explicit reader source lock")
 for name,want in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"ordinary reader source member")
  I.read(HERE/rel,want)
 policy_raw=I.read(HERE/"current-policy.json",expected_policy);P=json.loads(policy_raw)
 need(P["source"]==SOURCE and P["native"]==NATIVE and P["functions"]==3700 and P["actual_units"]==32 and P["actual_products_per_build"]==103,"actual target-specific source and observed partition")
 need(P["original_records"]["build/report.json"]==PAIR and P["original_records"]["build/source/source-admission.json"]==PROOF,"entire original paired and source proofs")
 need(P["original_interpreter"]=="/usr/bin/python3" and P["original_native_request"]["timeout_seconds"]==3600,"actual original interpreter and resource budget")
 D=module(HERE/"derive_current.py","original35_current3700_whole_derivations",I)
 for kind,name in (("build","build.py"),("resource","resource_build.py")):
  basis=I.read(HERE/("basis-"+name));derived,inverse=D.derive(basis,kind,P["package"])
  need(I.read(HERE/("read-"+name))==derived and json.loads(I.read(HERE/(kind+"-reader-inverse.json")))==inverse,"entire original producer-to-reader inverse")
  need(D.inverse(derived,inverse)==basis,"whole original producer file restored")
 return P,D
def run_reader(name,args,I,P,D):
 path=HERE/("read-"+name);raw=I.read(path)
 m=types.ModuleType("original35_complete_readonly_"+name.replace(".","_"));m.__file__=str(path)
 m._ORIGINAL_INTERPRETER=P["original_interpreter"]
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 original_read=m.read
 def complete_read(path):
  raw=original_read(path);need(I.read(Path(path),pin(raw))==raw,"entire original reader and physical capture agree");return raw
 m.read=complete_read
 old_argv=sys.argv;stdout=io.StringIO()
 try:
  sys.argv=[str(path),*args]
  with contextlib.redirect_stdout(stdout):code=m.main()
 finally:sys.argv=old_argv
 need(code==0,"all complete original source/process/product/resource predicates")
 return dict(derived=pin(raw),verified_original_output=stdout.getvalue(),exit_code=code)
def admit(resource_root,*,expected_policy_sha256,expected_source_lock_sha256,bind=None):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete read-only admission")
 I=Inputs(bind);P,D=source(I,expected_policy_sha256,expected_source_lock_sha256);root=Path(resource_root)
 need(root.is_absolute() and str(root)==P["resource_root"] and root.resolve(strict=True)==root,"this actual observed3700 resource root")
 for relative,want in P["original_records"].items():I.read(root/relative,want)
 package=Path(P["package"]);manifest_raw=I.read(package/"native-source-manifest.json",P["producer_manifest"]);manifest=json.loads(manifest_raw)
 need(manifest["functions"]==3700 and manifest["source"]==SOURCE,"whole actual producer manifest")
 for name,want in manifest["files"].items():I.read(package/name,want)
 for name in ("build.py","resource_build.py"):
  need(I.read(package/name)==I.read(HERE/("basis-"+name)),"complete actual and frozen original producers equal")
 native_request=json.loads(I.read(root/"native-request.json"))
 need(native_request==P["original_native_request"] and native_request["argv"]==[P["original_interpreter"],"-I","-S","-B",str(package/"build.py"),*P["build_arguments"]],"entire actual workload request")
 build_replay=run_reader("build.py",P["build_arguments"],I,P,D)
 resource_replay=run_reader("resource_build.py",P["resource_reader_arguments"],I,P,D)
 outer_raw=I.read(root/"report.json",P["original_records"]["report.json"]);outer=json.loads(outer_raw)
 paired_raw=I.read(root/"build/report.json",PAIR);paired=json.loads(paired_raw)
 proof_raw=I.read(root/"build/source/source-admission.json",PROOF)
 need(outer["source"]==paired["source"]==SOURCE and outer["native"]==paired["native"]==NATIVE,"same whole actual source and ELF")
 need(outer["paired_report"]==PAIR and outer["units"]==paired["units"]==32 and outer["sample_count"]==167,"actual observed units and samples; no predecessor constant")
 need(outer["complete_input_count"]==P["complete_resource_input_population"]==386,"whole actual resource producer input population")
 maps=[json.loads(I.read(root/("build/"+name+"-products.json"))) for name in ("native-first","native-second")]
 need(maps[0]==maps[1] and len(maps[0])==3*paired["units"]+7==103,"complete dynamic product population and original modes")
 comparison={}
 for relative,want in maps[0].items():
  rel=Path(relative);need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==relative,"ordinary native product path")
  a=root/"build/native-first"/rel;b=root/"build/native-second"/rel
  left=I.read(a,{k:want[k] for k in ("bytes","sha256")});right=I.read(b,{k:want[k] for k in ("bytes","sha256")})
  need(left==right and stat.S_IMODE(a.stat().st_mode)==stat.S_IMODE(b.stat().st_mode)==want["mode"],"every original product byte and mode")
  need(identity(a.stat())[:2]!=identity(b.stat())[:2],"two physically independent original products")
  comparison[relative]=dict(want,whole_bytes_equal=True,independent_original_files=True)
 need(I.read(root/"build/native-first/runtime.hepta",SOURCE)==I.read(root/"build/native-second/runtime.hepta",SOURCE),"entire actual source in both builds")
 need(I.read(root/"build/native-first/heptatorch",NATIVE)==I.read(root/"build/native-second/heptatorch",NATIVE),"entire actual image in both builds")
 I.recheck()
 return dict(schema="heptatorch.original35.actual3700.complete-original-pair-reader.v1",
  status="PASS_COMPLETE_ACTUAL3700_SOURCE_PAIR_RESOURCE_READBACK_ONLY",
  source=SOURCE,native=NATIVE,pair=PAIR,source_proof=pin(proof_raw),units_per_build=paired["units"],
  products_per_build=len(comparison),comparison=comparison,whole_original_build_reader=build_replay,
  whole_original_resource_reader=resource_replay,original_actual_resource_samples=outer["sample_count"],
  original_resource_observations_are_recorded_not_resampled=True,raw_per_sample_jsonl_not_claimed=True,
  every_real_build_receipt_returned_unchanged=True,inputs=I.records,all_inputs_unchanged=True,
  source_native_compiler_linker_or_Torch_processes_started=0,process_memory_accessed=False,
  numerical_qualification_transferred=False,original35_numerically_qualified=False,
  original_fourteen_field_qualification=False,same_image_f64_view_prerequisite_still_required=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--paired-root",required=True,type=Path)
 p.add_argument("--expected-policy-sha256",required=True);p.add_argument("--expected-source-lock-sha256",required=True)
 p.add_argument("--output",required=True,type=Path);a=p.parse_args()
 d=admit(a.paired_root,expected_policy_sha256=a.expected_policy_sha256,expected_source_lock_sha256=a.expected_source_lock_sha256)
 need(not a.output.exists(),"new source-admission output");a.output.mkdir(parents=True)
 (a.output/"report.json").write_bytes(encode(d));print(json.dumps({k:d[k] for k in ("status","source","native","pair","units_per_build","products_per_build","original35_numerically_qualified")},sort_keys=True))
if __name__=="__main__":main()
