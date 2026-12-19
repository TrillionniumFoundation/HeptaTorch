"""Closed whole sources; original22 and25 source gates execute only in this CLI."""
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(before,after,d):
 need(pin(before)==d["original"]and pin(after)==d["derived"],"whole source inverse pins");b=before
 for e in d["changes"]:
  x=e["before"].encode();y=e["after"].encode();need(b.count(x)==e["count"],"whole counted forward");b=b.replace(x,y)
 need(b==after,"entire forward source equality")
 for e in reversed(d["changes"]):
  x=e["before"].encode();y=e["after"].encode();need(b.count(y)==e["count"],"whole counted reverse");b=b.replace(y,x)
 need(b==before,"entire prior source recovered")
 return len(d["changes"])
def check(root,expected_sha):
 root=Path(root).resolve(strict=True);inputs={};identities={}
 def read(p,want=None):
  s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"regular single-link0644 source")
  b=p.read_bytes();need(identity(s)==identity(p.lstat())and len(b)==s.st_size,"whole stable source");q=pin(b)
  if want is not None:need(q=={k:want[k]for k in("bytes","sha256")},"whole frozen source pin")
  key=p.relative_to(root).as_posix()
  if key in inputs:need(inputs[key]==q and identities[key]==identity(s),"same source throughout")
  inputs[key]=q;identities[key]=identity(s);return b
 raw=read(root/"source-lock.json");need(pin(raw)["sha256"]==expected_sha,"explicit immutable complete source index")
 lock=json.loads(raw);rows=lock["files"]
 need(len({r["path"]for r in rows})==len(rows),"unique complete source members")
 need(not any(p.is_symlink()for p in root.rglob("*"))and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}=={r["path"]for r in rows}|{"source-lock.json"},"closed whole source population")
 for row in rows:
  b=read(root/row["path"],row)
  if row["path"].endswith(".py"):ast.parse(b)
 contract=json.loads(read(root/"frozen-contract.json"))
 for prefix,wants in contract["closed_packages"].items():
  folder=root/prefix
  need({p.relative_to(folder).as_posix()for p in folder.rglob("*")if p.is_file()}==set(wants),"entire fixed subpackage")
  for name,want in wants.items():read(folder/name,want)
 need(len(contract["closed_packages"]["original-native"])==22 and len(contract["closed_packages"]["original-pure"])==25 and len(contract["closed_packages"]["admission"])==9,"original22/25 and actual9 admission closure")
 for name in contract["closed_packages"]["original-native"]:
  other="basis-native-source-lock.json"if name=="source-lock.json"else name
  need(read(root/"original-native"/name)==read(root/"original-pure"/other),"all22 original native source copies whole-equal")
 controller=inverse(read(root/"original-native/run_native.py"),read(root/"run_native.py"),json.loads(read(root/"native-controller-inverse.json")))
 guards={name:inverse(read(root/("original-"+name+"-guard.py")),read(root/(name+"_guard.py")),json.loads(read(root/(name+"-guard-inverse.json"))))for name in("native","pure")}
 admission_all=inverse(read(root/"admission/basis-admission-v2.py"),read(root/"admission/admission.py"),json.loads(read(root/"admission/admission-v2-to-retain800-inverse.json")))
 admission_fix=inverse(read(root/"admission/previous-admission-v3.py"),read(root/"admission/admission.py"),json.loads(read(root/"admission/admission-v3-to-v4-inverse.json")))
 source=read(root/"original-native/native.py").decode();tree=ast.parse(source);observe=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="observe")
 need(not any(isinstance(n,ast.Name)and n.id in("SOURCE","NATIVE")for n in ast.walk(observe)),"whole original observer has no stale image/source predicate")
 plan=json.loads(read(root/"original-native/cases.json"))
 need(plan["expected_case_count"]==len(plan["cases"])==16 and plan["expected_cycle_count"]==128 and plan["expected_snapshot_count"]==3168 and len(plan["native_tensor_fields"])==12,"original exact mathematical and snapshot plan")
 for name,want in list(inputs.items()):read(root/name,want)
 return dict(schema="heptatorch.f64-step16-joint3836.consumer-source.v1",status="PASS_UNCHANGED_F64_STEP16_JOINT3836_CONSUMER_SOURCE_ONLY",files=len(inputs),source_index=pin(raw),source_inputs=inputs,cases=16,cycles=128,planned_snapshots=3168,planned_frames=12744,fields=38016,original_native_files=22,original_pure_files=25,original_observer_function=pin(ast.get_source_segment(source,observe).encode()),whole_controller_inverse_changes=controller,whole_original_supervisor_guard_inverses=guards,whole_admission_inverse_changes=admission_all,whole_admission_fix_inverse_changes=admission_fix,reference=contract["reference"],source=contract["source"],native=contract["native"],native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--package",type=Path,required=True);p.add_argument("--source-lock-sha256",required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source-only execution")
 a.output.mkdir(parents=True,exist_ok=False);report=check(a.package,a.source_lock_sha256);root=a.package.resolve();contract=json.loads((root/"frozen-contract.json").read_bytes())
 audit=dict(process_attempts=0,Torch_import_attempts=0)
 def hook(event,args):
  if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):audit["process_attempts"]+=1;raise RuntimeError("source-only no processes")
  if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):audit["Torch_import_attempts"]+=1;raise RuntimeError("source-only no Torch")
 sys.addaudithook(hook);old=sys.argv[:]
 try:
  N=load(root/"original-native-check.py","unchanged_step16_native_source_gate")
  sys.argv=[str(root/"original-native-check.py"),"--package",str(root/"original-native"),"--output",str(a.output/"original-native.json")];N.main()
  original_native=(a.output/"original-native.json").read_bytes();need(pin(original_native)==contract["original_native_gate"],"original native gate report byte-for-byte equal")
  C=load(root/"original-pure-check.py","unchanged_step16_pure_source_gate")
  sys.argv=[str(root/"original-pure-check.py"),"--package",str(root/"original-pure"),"--native_gate",str(a.output/"original-native.json"),"--output",str(a.output/"original-pure.json")];C.main()
 finally:sys.argv=old
 original_pure=(a.output/"original-pure.json").read_bytes();n=json.loads(original_native);c=json.loads(original_pure)
 need(c["status"]=="PASS_COMPLETE_PURE_CONSUMER_SOURCE_ONLY"and c["original_negative_controls"]==5 and n["audit"]==audit==dict(process_attempts=0,Torch_import_attempts=0),"whole unchanged original gates")
 need(check(root,a.source_lock_sha256)==report,"all closed sources unchanged")
 report.update(original_native_gate=pin(original_native),original_pure_gate=pin(original_pure),complete_original_native_gate=n,complete_original_pure_gate=c,audit=audit,all_original_source_checks_actually_executed=True)
 with(a.output/"report.json").open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k]for k in("status","files","cases","cycles","planned_snapshots","planned_frames","audit")},sort_keys=True))
if __name__=="__main__":main()
