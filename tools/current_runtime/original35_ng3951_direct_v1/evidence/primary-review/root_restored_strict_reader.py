from pathlib import Path
import hashlib,json,types,stat,time
base=Path("/run/heptatorch-root-ng-direct-verification-v1/restored-originals")
actual=base/"artifact-0"
assert (actual/"report.json").is_file()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
registered={}
def bind(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1
 b=p.read_bytes()
 if isinstance(want,str):assert hashlib.sha256(b).hexdigest()==want,str(p)
 elif want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
 registered[str(p)]=pin(b);return b
def mod(p):
 m=types.ModuleType("restored_"+p.stem);m.__file__=str(p);exec(compile(bind(p),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
r=json.loads(bind(actual/"report.json","67f596d41896e758b8333857472e91ca92e06abb973123eeae45615b075ce578"))
assert r["status"]=="PASS_COMPLETE_CANONICAL800_AND_NEW_DIRECT_COLD_PAIR"
assert r["native"]==dict(bytes=13795328,sha256="866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac")
qpath=actual/"candidate/tools/current_runtime/qualification.py"
q=mod(qpath);admitted=[]
for name,want in zip(("native-first","native-second"),r["build_reports"]):
 bind(actual/name/"build.json",want)
 got=q.admit_build(actual/name,bind)
 assert got["status"]=="PASS_NATIVE_BUILD_ONLY" and len(got["units"])==31 and len(got["processes"])==32
 assert got["native_sha256"]==r["native"]["sha256"] and got["source_sha256"]==r["source"]["sha256"]
 admitted.append(dict(name=name,build=pin(bind(actual/name/"build.json")),units=len(got["units"]),processes=len(got["processes"])))
pairs=json.loads(bind(actual/"pair-products.json"))
assert pairs["actual_compiler_linker_processes"]==64 and len(pairs["products"])==66 and not pairs["object_reuse"]
for row in pairs["products"]:
 left=actual/"native-first"/row["path"];right=actual/"native-second"/row["path"]
 assert bind(left,row)==bind(right,row)
 assert stat.S_IMODE(left.stat().st_mode)==stat.S_IMODE(right.stat().st_mode)==row["mode"]
transition=mod(actual/"transition.py")
canonical=bind(actual/"canonical800.hepta")
restored,proof=transition.restore(bind(actual/"prepared-NG/runtime.hepta"),canonical,bind(actual/"delta.hepta"),json.loads(bind(actual/"source-transition.json")))
assert restored==canonical and proof==json.loads(bind(actual/"canonical800-inverse.json",r["canonical_inverse"]))
assert proof["canonical_functions"]==800 and proof["functions"]==3747 and len(proof["changed_functions"])==133 and len(proof["added_functions"])==2947
assert not r["numerical_qualification"] and not r["prior_numerical_qualification_transferred"]
for path,want in list(registered.items()):assert pin(Path(path).read_bytes())==want
out=dict(status="PASS_RESTORED_ORIGINAL_STRICT_BUILD_READERS_AND_CANONICAL800_INVERSE",actual_report=pin(bind(actual/"report.json")),native=r["native"],source=r["source"],full_source=r["full_source"],builds=admitted,paired_products=66,canonical_functions=800,changed_canonical_functions=133,added_functions=2947,restored_files_read=len(registered),native_executed_by_this_reader=False,physical_identities_transferred=False,numerical_qualification_granted=False,original_reader_source_unchanged=True,archive_raw_tar=dict(bytes=291307520,sha256="5150271913e91f7ac9f9300fa91373f69798cf38f9f8e1bb658c4b5da5fd3b8d"))
p=Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1/original35-ng-port-v1/root-restored-strict-readers-v1.json");p.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print(json.dumps(out,sort_keys=True))
