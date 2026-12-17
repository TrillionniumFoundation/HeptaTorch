#!/usr/bin/env python3
"""Verify whole predecessor source and three exact2748 normal-family source derivations."""
import ast,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASIS_MANIFEST="455c16f68ffd7c7e21b5dc236b0b38e20d6e2e54eb41e1e668ce08242fba0f7a"
COMMON_SHA="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"
BASIS_VERIFY={"bytes":12249,"sha256":"2613a7ba370e41d2bf5381bcacf23b2adba53391523a13df209460a446019f10"}
PAIRS=(
 ("basis/native48-template.py","native48-template.py","native48-image-inverse.json"),
 ("basis/native96-template.py","native96-template.py","native96-image-inverse.json"),
 ("basis/basis-v2-native96-template.py","basis-native160-before-mapping.py","native160-derivation-inverse.json"),
 ("basis-native160-before-mapping.py","native160-template.py","native160-mapping-inverse.json"),
 ("basis/reference-admission.py","reference-admission.py","reference-admission-inverse.json"),
 ("basis/matrix-direct96.py","matrix-retained160.py","matrix-retained160-inverse.json"),
 ("basis/prepare.py","prepare.py","prepare-inverse.json"),
 ("basis/run-native.py","run-native.py","run-native-inverse.json"),
 ("basis/run.py","run.py","run-inverse.json"),
 ("basis-bootstrap-normal4-v3.py","basis-bootstrap-normal4-v4-data.py","bootstrap-desktop-path-inverse.json"),
 ("basis-bootstrap-normal4-v4-data.py","bootstrap-pure-template.py","bootstrap-pure-inverse.json"),
 ("basis-complete-pure-controller.py","pure48-template.py","pure48-controller-inverse.json"),
 ("basis-complete-pure-controller.py","pure96-template.py","pure96-controller-inverse.json"),
 ("basis-complete-pure-controller.py","pure160-template.py","pure160-controller-inverse.json"),
)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
  blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest())
def functions(raw):
 text=raw.decode();return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body
  if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def check(directory=HERE):
 directory=Path(directory).resolve(strict=True)
 common_raw=(directory/"common.py").read_bytes();need(hashlib.sha256(common_raw).hexdigest()==COMMON_SHA,"whole fixed common")
 spec=importlib.util.spec_from_file_location("exact2748_source_common",directory/"common.py")
 C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 own_manifest=(directory/"source-manifest.json").read_bytes()
 own_inputs=C.source_manifest(directory,hashlib.sha256(own_manifest).hexdigest())
 basis=directory.parent/"typed_clone_view2743_native_v3"
 basis_inputs=C.source_manifest(basis,BASIS_MANIFEST)
 old=C.module(basis/"verify-source.py","complete_original2743_mapping_verifier",BASIS_VERIFY)
 old_report=old.check(basis)
 need(old_report["status"]=="PASS_COMPLETE_NATIVE2743_TRANSACTION_MAPPING_SOURCE_INVERSES_AND_ORIGINAL_TENSOR_OWNER_LOOPS",
  "complete original67 source verifier and old47 byte-identical preservation")
 def read(name):
  return (basis/name[6:] if name.startswith("basis/") else directory/name).read_bytes()
 pairs=[]
 for before,after,proof_name in PAIRS:
  original,derived=read(before),read(after);proof=json.loads(read(proof_name))
  need(pin(original)==proof["original"] and pin(derived)==proof["derived"],"complete source inverse endpoints "+proof_name)
  value=original.decode()
  for edit in proof["edits"]:
   need(type(edit["count"]) is int and edit["count"]>0 and value.count(edit["before"])==edit["count"]
    and edit["after"] not in value,"entire counted forward substitution "+proof_name)
   value=value.replace(edit["before"],edit["after"])
  need(value.encode()==derived,"whole forward source "+proof_name)
  for edit in reversed(proof["edits"]):
   need(value.count(edit["after"])==edit["count"],"entire inverse cardinality "+proof_name)
   value=value.replace(edit["after"],edit["before"])
  need(value.encode()==original,"complete original source recovered "+proof_name)
  pairs.append(dict(original=before,derived=after,proof=pin(read(proof_name)),whole_original_forward_and_inverse=True))
 for path in directory.glob("*.py"):ast.parse(path.read_bytes())
 native=[functions(read("native%d-template.py"%n)) for n in (48,96,160)]
 original_native=functions(read("basis/native48-template.py"))
 for name in ("acquire_bound","public_gradient_roundtrip"):
  need(all(value[name]==original_native[name] for value in native),"all exact source-proven publication/Tensor/whole-Owner functions preserved: "+name)
 need(native[0]["full_build"]==native[1]["full_build"]==native[2]["full_build"],
  "one entire exact2748 dual-cold contract for all three new families")
 for count in (48,96):
  before=read("basis/native%d-template.py"%count).decode();after=read("native%d-template.py"%count).decode()
  start="            for event in reference_row['retentions']:"
  end="            for i in range(len(clones)-1,-1,-1):"
  need(before[before.index(start):before.index(end)]==after[after.index(start):after.index(end)],
   "entire original normal retain/backward/hold/clear/release loop unchanged")
 for count in (48,96,160):
  producer=read("native%d-template.py"%count).decode()
  pure=ast.parse(read("pure%d-template.py"%count))
  assignments=[n for n in pure.body if isinstance(n,ast.Assign)
   and any(isinstance(t,ast.Name) and t.id=="edits" for t in n.targets)]
  need(len(assignments)==1,"one complete pure transformation table")
  edits=ast.literal_eval(assignments[0].value);value=producer
  for before,after in edits:
   need(value.count(before)==1 and after not in value,"entire actual current native matches pure substitution")
   value=value.replace(before,after)
  ast.parse(value)
  for before,after in reversed(edits):
   need(value.count(after)==1,"whole current pure reverse cardinality")
   value=value.replace(after,before)
  need(value==producer,"every byte of actual current native recovered from pure source")
 current=read("native160-template.py").decode()
 need("(217,1,1,view,seeds[event['seed_index']],0,0,0)" in current,
  "standalone retained view uses the exact public217 backward action and reserved-zero contract")
 need("retained_view160_qualified" not in current,"source does not transfer a prior160 result")
 need(all("new_memory_tampering_tests=False" in read("native%d-template.py"%n).decode() for n in (48,96,160)),
  "only the declared normal APIs are executed")
 C.unchanged(own_inputs);C.unchanged(basis_inputs)
 return dict(status="PASS_COMPLETE2748_THREE_NORMAL_FAMILY_SOURCE_INVERSES_ONLY",pairs=pairs,
  complete_original_v3_source_manifest=BASIS_MANIFEST,basis_source_inputs=basis_inputs,
  own_source_inputs=own_inputs,complete_original67_and47_checked=True,
  source="012feec6f14295ed7e05c9e41daf28423413f58096433230cb989a16f14d0d27",native="1b371bf337195af2ac57256ead6e575e9bacb737518c7e8fc9b28be5a582369b",new_image_numerical_qualification=False,
  original48_96_results_transferred=False,retained160_executed=False,native_executed=False,Torch_executed=False)
if __name__=="__main__":
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B source verification")
 print(json.dumps(check(),sort_keys=True),flush=True)
