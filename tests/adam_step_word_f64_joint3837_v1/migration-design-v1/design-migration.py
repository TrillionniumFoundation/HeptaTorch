"""Freeze an explicit F64-step16 consumer migration design; execute no workloads."""
import argparse,ast,hashlib,json,stat
from pathlib import Path
PARENT_INDEX={"bytes":12145,"sha256":"fb0639e26cd2d3f9ea294dcc9b2536ef57822f2430835631f65112ca5d4e98a2"}
REFERENCE={"bytes":2431594,"sha256":"58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--basis",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args();need(__debug__,"assertions enabled")
 root=a.basis.resolve(strict=True);raw=(root/"source-lock.json").read_bytes();need(pin(raw)==PARENT_INDEX,"fixed complete parent source index");lock=json.loads(raw)
 actual={x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()};need(not any(x.is_symlink()for x in root.rglob("*"))and actual=={r["path"]for r in lock["files"]}|{"source-lock.json"}and len(actual)==72,"exact parent 72-file closure")
 inputs={}
 for name in sorted(actual):
  q=root/name;s=q.lstat();b=q.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,"complete original source mode");inputs[name]=pin(b)
 for row in lock["files"]:need(inputs[row["path"]]=={k:row[k]for k in("bytes","sha256")},"entire original source member")
 contract=json.loads((root/"frozen-contract.json").read_bytes());need(contract["reference"]==REFERENCE and len(contract["closed_packages"]["original-native"])==22 and len(contract["closed_packages"]["original-pure"])==25,"unchanged original mathematics")
 obs=(root/"original-native/native.py").read_text();node=next(n for n in ast.parse(obs).body if isinstance(n,ast.FunctionDef)and n.name=="observe");need(not any(isinstance(n,ast.Name)and n.id in("SOURCE","NATIVE")for n in ast.walk(node)),"original observer has no stale image gate")
 out=a.output;out.mkdir(parents=True,exist_ok=False);write(out/"parent-source-lock.json",raw);write(out/"parent-frozen-contract.json",(root/"frozen-contract.json").read_bytes())
 before={}
 for name in("run_native.py","run_pure.py","native_guard.py","pure_guard.py","source_gate.py"):
  b=(root/name).read_bytes();write(out/"whole-before"/name,b);before[name]=pin(b)
 plan={"schema":"heptatorch.f64-step16-joint3837.consumer-migration-design.v1","status":"DESIGN_ONLY_AWAITING_COMPLETE_TARGET_ADMISSION_AND_PAIRED_IMAGE","parent_ref":"c5c48e4c8da3ef5c7d342698da0a34b8d51f2bae","parent_prefix":"tests/adam_step_word_f64_joint3836_v1/prepared-v2/source-package","parent_index":PARENT_INDEX,"all72_parent_inputs":inputs,"whole_before_controllers":before,"preserved_original_native":contract["closed_packages"]["original-native"],"preserved_original_pure":contract["closed_packages"]["original-pure"],"reference":REFERENCE,"plan":inputs["original-native/cases.json"],"original_observer_function":pin(ast.get_source_segment(obs,node).encode()),"cases":16,"cycles":128,"snapshots":3168,"fields":38016,"frames":12744,"F64_words":6928,"negative_controls":5,"outer_timeout_seconds":1800,"child_timeout_seconds":1200,"supervisor":inputs["basis-process.py"],"target_source_observed_by_owner":{"bytes":12572609,"sha256":"e8565547c6ae0882adf74c865305c7ab6d21f9072569f7046d54ce0ede906323"},"target_native":None,"target_complete_admission_manifest":None,"target_physical_roots":None,"target_complete_capacity_and_product_record":None,"new_observation_authorized_but_not_started":True,"execution_ready":False,"reference_resampled":False,"numerical_qualification_granted":False,"configuration_changes":["Bind the complete new admission closure, full source/projection/image commitments, exact actual unit/product/process counts and all original limits.","Keep the outer J.admit(source_root,build_root,basis,read,source_package=source_package) interface.","Retain all72 parent sources as a closed immutable basis; execute the original22 and25 source gates once in the source-only CLI.","Use counted whole-file forward and reverse edits for the five outer controllers; preserve original public_wire/native.observe/reader/compare_component bodies byte-for-byte.","Call new full J.admit before and after live observation and before and after pure comparison; require complete equality within each run.","New source_gate.check must install no process-denying global audit hook in the observer interpreter.","No source, object, native image SHA or POSIX mode may be normalized.","Use a fresh output root and unique source/native/pure identities; retain every actual failed or unknown old identity."],"mandatory_target_inputs":["immutable complete admission source manifest and all dependency bytes","actual complete source and paired build reports","same31-unit/66-products-per-side/64-process bounds or an explicitly reviewed tighter valid configuration under the original limits","complete original14 resource-limit dictionary","new exact source/projection/image SHA256 and all actual POSIX modes","owner supplied actual source_root/build_root/basis/source_package roots"]}
 write(out/"migration-design.json",(json.dumps(plan,sort_keys=True,indent=2)+"\n").encode());print(json.dumps({k:plan[k]for k in("status","parent_index","cases","cycles","snapshots","fields","frames","negative_controls","execution_ready")},sort_keys=True))
if __name__=="__main__":main()
