"""Bind the actual portable build producer without executing native tools."""
import hashlib,json,sys,types
from pathlib import Path
ROOT=Path("/data/heptatorch-int64-lowrank-a38-portable-h-r150-v1/paired/cold/builder")
ORIGINAL_BUILDER_SHA="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
ACTUAL_DERIVED_SHA="c77287ea13e98acc8b098697d5578a4df6e75b2d57b2e012aa0989ceaab7bd40"
PRODUCERS={
 "tools/current_runtime/linker_image16_v1/portable.py":(3844,"9531f783565af4429ca045a1816ba0c9ab88ee4afd9ea85413dfd5e5c7dd2efe"),
 "tools/current_runtime/linker_input32_v1/portable.py":(18771,"897156a42208e6de7c749c7153d2f363e0b7eab2747892b330be55d8aa734091"),
 "tools/current_runtime/linker_image16_v1/native-lock.json":(1029,"90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38")}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError("actual a38 cold producer: "+message)
def actual_builder(original,bind):
 need(__debug__ and not sys.flags.optimize,"all original build predicates enabled")
 need(sha(original)==ORIGINAL_BUILDER_SHA,"entire previous original build reader")
 before={}
 for rel,(size,digest) in PRODUCERS.items():
  path=ROOT/rel;raw=bind(path,digest)
  need(path.resolve()==path and path.stat().st_nlink==1 and len(raw)==size,"physical complete producer "+rel)
  before[str(path)]=raw
 wrapper_path=ROOT/"tools/current_runtime/linker_image16_v1/portable.py"
 wrapper=types.ModuleType("a38_actual_image16_portable_source");wrapper.__file__=str(wrapper_path)
 exec(compile(before[str(wrapper_path)],str(wrapper_path),"exec",dont_inherit=True,optimize=0),wrapper.__dict__)
 derived,proof,lock=wrapper.derive()
 need(sha(derived)==ACTUAL_DERIVED_SHA and proof["complete_original_source_inverse"] is True,
      "actual complete portable producer and its original inverse")
 edits=(
 ('ROOT = Path(__file__).resolve().parents[3]','ROOT = Path(__file__).resolve().parents[2]'),
 ('"owners": "deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67"',
  '"owners": "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"'),
 ('        bind(_IMAGE16_WRAPPER, _IMAGE16_WRAPPER_SHA)\n        bind(_IMAGE16_LOCK, _IMAGE16_LOCK_SHA)\n',''),
 ('    report["linker_image16_derivation"] = _IMAGE16_DERIVATION\n',''))
 restored=derived;records=[]
 for after,before_edit in edits:
  a,b=after.encode(),before_edit.encode()
  need(restored.count(a)==1,"one complete declared portable producer inverse")
  restored=restored.replace(a,b,1);records.append(dict(actual=after,original=before_edit,count=1))
 need(restored==original,"every old builder byte and predicate restored")
 module=types.ModuleType("a38_actual_whole_portable_builder")
 module.__file__=str(ROOT/"tools/current_runtime/linker_input32_v1/portable.py")
 module.__dict__.update(_IMAGE16_WRAPPER=wrapper_path,_IMAGE16_WRAPPER_SHA=sha(before[str(wrapper_path)]),
  _IMAGE16_LOCK=ROOT/"tools/current_runtime/linker_image16_v1/native-lock.json",
  _IMAGE16_LOCK_SHA=sha(lock),_IMAGE16_DERIVATION=proof)
 exec(compile(derived,module.__file__+":fixed-image16","exec",dont_inherit=True,optimize=0),module.__dict__)
 need(all(bind(Path(path),sha(raw))==raw for path,raw in before.items()),"all actual producer bytes unchanged")
 return module,dict(actual_portable_derivation=proof,
  complete_original_builder_inverse=True,actual_derived_sha256=sha(derived),
  original_builder_sha256=sha(original),explicit_inverse_edits=records,
  producer_inputs={p:dict(bytes=len(raw),sha256=sha(raw)) for p,raw in before.items()},
  support_owner_source_identity_changed_explicitly=True,
  historical_owner_runtime_qualification_transferred=False,native_tools_executed=False)
def bind_receipt(built,proof):
 need(built["linker_image16_derivation"]==proof["actual_portable_derivation"],
      "actual receipt names the complete proved producer derivation")
 need(all(built["inputs"].get(path)==pin for path,pin in proof["producer_inputs"].items()),
      "complete actual cold producer inputs, sizes and hashes")
 return True
